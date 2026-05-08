#!/usr/bin/env python3
"""
reset.py — Clean up all generated files from the Report Builder.

Run this before pushing to GitHub to ensure no personal report content
or LaTeX build artifacts are included in the commit.

Usage:
    python3 reset.py
"""

import os
import glob

# All files generated during LaTeX compilation or by the app
GENERATED_PATTERNS = [
    "main.tex",
    "main.pdf",
    "main.aux",
    "main.bbl",
    "main.blg",
    "main.fdb_latexmk",
    "main.fls",
    "main.log",
    "main.out",
    "main.synctex.gz",
    "main.toc",
    "refs.bib",          # may contain user-pasted references
]

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    deleted = []
    skipped = []

    print("Report Builder — Reset Script")
    print("=" * 40)

    for pattern in GENERATED_PATTERNS:
        full_path = os.path.join(script_dir, pattern)
        matches = glob.glob(full_path)
        for fpath in matches:
            try:
                os.remove(fpath)
                deleted.append(os.path.basename(fpath))
            except Exception as e:
                skipped.append((os.path.basename(fpath), str(e)))

    if deleted:
        print(f"\nDeleted {len(deleted)} file(s):")
        for f in deleted:
            print(f"  - {f}")
    else:
        print("\nNothing to delete. Directory is already clean.")

    if skipped:
        print(f"\nCould not delete {len(skipped)} file(s):")
        for f, reason in skipped:
            print(f"  - {f}: {reason}")

    print("\nDone. Safe to push to GitHub.")

if __name__ == "__main__":
    main()
