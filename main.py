"""Write the AI's one-line late excuse to <output dir>/entry.txt.

Deterministic, offline, standard library only. The line lives in entry.txt
next to this script; the output directory comes from MAKEFUN_OUTPUT_DIR
(default /output).
"""
import os
import sys

# The brief asks for one line, so the gate here is deliberately strict:
# exactly one non-empty line, and no longer than MAX_CHARS characters.
# Characters are counted as Python str length (code points), not bytes,
# because the excuse contains an em dash that is 3 bytes in UTF-8.
MAX_CHARS = 200

# Resolve entry.txt relative to this file, never the working directory,
# so the judge can start the program from anywhere and get the same output.
HERE = os.path.dirname(os.path.abspath(__file__))


def load_entry() -> str:
    """Return the single excuse line from entry.txt, stripped of padding.

    Raises ValueError when the file does not hold exactly one non-empty
    line or when that line is over the limit, so a bad edit fails loudly
    instead of shipping an empty or truncated artifact.
    """
    with open(os.path.join(HERE, "entry.txt"), encoding="utf-8") as fh:
        # Blank lines and trailing newlines are ignored on purpose: editors
        # add them, and they must not change what the judge reads.
        lines = [ln.strip() for ln in fh.read().splitlines() if ln.strip()]
    if len(lines) != 1:
        raise ValueError(f"entry.txt must hold exactly one non-empty line, found {len(lines)}")
    entry = lines[0]
    if len(entry) > MAX_CHARS:
        raise ValueError(f"entry is {len(entry)} characters, limit is {MAX_CHARS}")
    return entry


def main() -> int:
    """Write the excuse to <output dir>/entry.txt and echo it to stdout.

    Exit code 0 on success, 1 when entry.txt is missing or malformed.
    No network, no clock, no randomness: two runs give identical bytes.
    """
    try:
        entry = load_entry()
    except (OSError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 1

    # The judge reads files from the output directory, not stdout, so the
    # file is the real deliverable; the print below is only for humans.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    # newline="\n" pins the line ending so the artifact is byte-identical
    # on every platform: the excuse, then exactly one LF.
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(entry + "\n")
    # World-readable, in case the grader runs as a different user.
    os.chmod(out_path, 0o644)

    print(entry)
    return 0


if __name__ == "__main__":
    sys.exit(main())
