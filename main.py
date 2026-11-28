"""news-27-b10-numbers — entrypoint (stdlib only).

Copies the pre-rendered front page (entry.png, drawn at build time by
gen.py with Pillow) into the grader's output directory.

Rules this file obeys (proven by earlier news-image runs):
  * stdlib only: os + shutil. No PIL / numpy — the grader runs with
    the standard library only and any third-party import exits 1.
  * The destination is MAKEFUN_OUTPUT_DIR/entry.png, never a path
    next to this file (the repo is mounted read-only at grade time).
  * Copy with shutil.copyfile straight onto the destination path.
    Never tempfile.mkstemp + os.replace: mkstemp makes mode 0600
    and the scorer (another user) cannot read the output.
  * Never chmod the output directory or any parent: the grader
    runs as user `nobody` and that raises PermissionError.
    Only the destination FILE gets mode 0644, which is readable
    by every user.
  * Deterministic: the same bytes every run, no network, no clock,
    no randomness, no environment value read as code. The PNG is
    rendered at build time, so grading never needs Pillow installed.
"""

import os
import shutil


# The image lives next to this file in the repository snapshot.
# __file__ is the only path we trust; the grader mounts the repo
# read-only at /bot and gives us a writable /output (or, locally,
# whatever MAKEFUN_OUTPUT_DIR points at).
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")

# The grader sets MAKEFUN_OUTPUT_DIR; default "out" keeps local
# runs (`MAKEFUN_OUTPUT_DIR=out python3 main.py`) working the same.
DST = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"), "entry.png")


def main():
    """Copy entry.png to the output directory, mode 0644."""
    out_dir = os.path.dirname(DST)
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    # shutil.copyfile does NOT copy permissions, so we set the file
    # mode explicitly afterwards (file only — never the directory).
    # copyfile overwrites an existing destination atomically enough
    # for the grader, which reads the file after both runs finish.
    shutil.copyfile(SRC, DST)
    os.chmod(DST, 0o644)
    return DST


if __name__ == "__main__":
    written = main()
    print("wrote", written)
