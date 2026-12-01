"""Create one labeling sheet per member. No lexicon scores are shown, to avoid bias."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd

from src.config import N_MEMBERS, OVERLAP, SEED, NotReady, read_csv, run_step, write_csv


def step(paths, args):
    print("Labeling sheets")
    df = read_csv(paths.raw, "Run scripts/01_merge_raw.py first.")[["comment_id", "comment_text"]]
    df = df.assign(label="").sample(frac=1, random_state=SEED)
    members = range(1, N_MEMBERS + 1)
    # Labels are plain ASCII, so latin-1 also reads sheets re-saved by Excel as ANSI.
    sheets = {m: read_csv(paths.sheet(m), encoding="latin-1") for m in members if paths.sheet(m).exists()}
    for sheet in sheets.values():
        sheet.columns = [c.replace("ï»¿", "").strip().strip('"') for c in sheet.columns]
    started = any((s.label.str.strip() != "").any() for s in sheets.values())

    if started:
        if len(sheets) < N_MEMBERS:
            raise NotReady("Labeling has started but a sheet is missing. Restore it before continuing.")
        assigned = set().union(*(s.comment_id for s in sheets.values()))
        new = df[~df.comment_id.isin(assigned)]
        if new.empty:
            print("  sheets already cover every comment; nothing changed")
            return
        if not args.append:
            raise NotReady(f"Labeling has started and {len(new)} comments are new. Sheets were not "
                           "overwritten. Run scripts/03_make_label_sheets.py --append to add them.")
        for i, m in enumerate(members):
            try:
                current = read_csv(paths.sheet(m))
            except UnicodeDecodeError:
                raise NotReady(f"{paths.sheet(m).name} is not UTF-8. Save as 'CSV UTF-8' in Excel.") from None
            write_csv(pd.concat([current, new.iloc[i::N_MEMBERS]]), paths.sheet(m))
        return

    n_shared = min(OVERLAP, len(df) // 4)
    shared, rest = df.iloc[:n_shared], df.iloc[n_shared:]
    for i, m in enumerate(members):
        sheet = pd.concat([shared, rest.iloc[i::N_MEMBERS]])
        # Reshuffle so members cannot tell which comments are shared
        write_csv(sheet.sample(frac=1, random_state=SEED + m), paths.sheet(m))
    print(f"  {n_shared} comments are shared by all {N_MEMBERS} members")


if __name__ == "__main__":
    run_step(step, __doc__, lambda p: p.add_argument(
        "--append", action="store_true", help="add new comments to sheets already in use"))
