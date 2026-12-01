"""Task 1: merge member files into raw_comments.csv, without identifiers."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd

from src.anonymize import comment_id, possible_names, scrub
from src.config import RAW_COLUMNS, TARGET_COMMENTS, NotReady, read_csv, run_step, write_csv


def load_member(path):
    try:
        df = read_csv(path)
    except UnicodeDecodeError:
        raise NotReady(f"{path.name} is not UTF-8. In Excel: Save As > 'CSV UTF-8'.") from None
    except (pd.errors.ParserError, pd.errors.EmptyDataError) as error:
        raise NotReady(f"{path.name} is not a valid CSV ({error}). "
                       "Comments containing commas must be inside double quotes.") from None
    df.columns = [c.strip().lower() for c in df.columns]
    # Excel sometimes saves blank extra columns
    df = df.drop(columns=[c for c in df if c.startswith("unnamed") and (df[c].str.strip() == "").all()])
    extra = sorted(set(df.columns) - set(RAW_COLUMNS))
    if extra:
        raise NotReady(f"{path.name} has columns that are not allowed: {extra}. Delete them. "
                       f"Only {RAW_COLUMNS} may be stored (no usernames, names or profile links).")
    if "comment_text" not in df:
        raise NotReady(f"{path.name} has no comment_text column.")
    if not isinstance(df.index, pd.RangeIndex):
        raise NotReady(f"{path.name}: rows have more values than headers. "
                       "Comments containing commas must be inside double quotes.")
    return df.reindex(columns=RAW_COLUMNS, fill_value="")


def step(paths, args):
    print("Task 1: merging member files")
    frames = {p.stem: load_member(p) for p in sorted(paths.members.glob("member_*.csv"))}
    if not any(len(f) for f in frames.values()):
        raise NotReady(f"No comments yet. Fill in the files in {paths.members} "
                       "(run scripts/00_setup.py if they are missing), then run this again.")
    df = pd.concat([f.assign(member=name) for name, f in frames.items()], ignore_index=True)
    collected = df.member.value_counts()
    df["comment_text"] = df.comment_text.map(scrub)
    df = df[df.comment_text != ""]
    df["comment_id"] = df.comment_text.map(comment_id)
    before = len(df)
    df = df.drop_duplicates("comment_id")
    kept = df.member.value_counts()
    for name in frames:
        print(f"  {name}: {collected.get(name, 0)} rows, {kept.get(name, 0)} kept")
    print(f"  {before - len(df)} duplicates removed")

    for column in ["timestamp", "reaction"]:
        df[column] = df[column].map(scrub)
    write_csv(df[["comment_id", "comment_text", "timestamp", "reaction"]], paths.raw)

    review = df[["member", "comment_text"]].assign(possible_names=df.comment_text.map(possible_names))
    review = review[review.possible_names.str.len() > 0]
    review["possible_names"] = review.possible_names.str.join("; ")
    write_csv(review, paths.name_review)
    if len(review):
        print("  CHECK possible_names.csv: remove private people's names from your member file, then rerun.")
    if len(df) < TARGET_COMMENTS:
        print(f"  WARNING: {len(df)} unique comments; the brief asks for {TARGET_COMMENTS}+.")

    used = set(df.source_id.str.strip()) - {""}
    known = set(read_csv(paths.sources).source_id) if paths.sources.exists() else set()
    if used - known:
        print(f"  WARNING: source_id missing from sources.csv: {sorted(used - known)}")


if __name__ == "__main__":
    run_step(step, __doc__)
