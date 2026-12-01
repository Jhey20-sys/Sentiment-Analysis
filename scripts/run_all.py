"""Run every step in order. Stops when the group needs to collect or label."""
import subprocess
import sys
from pathlib import Path

# Lexicons run before labeling because they need no labels.
STEPS = ["01_merge_raw", "02_preprocess", "05_lexicon", "03_make_label_sheets",
         "04_merge_labels", "06_ml", "07_compare"]

if __name__ == "__main__":
    for name in STEPS:
        script = Path(__file__).with_name(f"{name}.py")
        code = subprocess.run([sys.executable, str(script), *sys.argv[1:]]).returncode
        if code:
            sys.exit(code)
    print("\nAll steps finished. See the outputs folder.")
