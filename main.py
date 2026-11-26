"""The Funniest Excuse for Skipping a Meeting.

Writes one razor-sharp excuse line to /output/entry.txt.
Stdlib only, deterministic, no network, no model call, no clock,
no randomness, no reading of any other file.
"""
import sys
from pathlib import Path

EXCUSE = (
    "Sorry, I can't make it - I'm stuck in a meeting about why we "
    "have too many meetings, and it's running over."
)
DEST = "/output/entry.txt"
LO_CHARS = 1
HI_CHARS = 200


class GateError(Exception):
    """Raised when the excuse text fails the sealed gate."""


def collect_faults(text):
    """Return every gate violation in `text` (empty list = valid).

    Mirrors the sealed scorer: UTF-8 text, 1-200 characters, not
    whitespace-only; plus single-line and no-control-character rules
    so the written file is exactly one clean line.
    """
    faults = []
    if not isinstance(text, str):
        return ["not a str"]
    if len(text) < LO_CHARS:
        faults.append("empty")
    if len(text) > HI_CHARS:
        faults.append("over 200 characters: %d" % len(text))
    if text and not text.strip():
        faults.append("whitespace-only")
    if "\n" in text or "\r" in text:
        faults.append("not a single line")
    for ch in text:
        if ord(ch) < 0x20 or ord(ch) == 0x7F:
            faults.append("control character U+%04X" % ord(ch))
            break
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        faults.append("not encodable as UTF-8: %s" % exc)
    return faults


def emit(text, dest):
    """Validate `text` against the gate, then write it as UTF-8 bytes.

    Validation happens BEFORE any file is touched: an invalid text
    raises GateError and writes nothing. The file holds the text
    exactly, with no trailing newline added.
    """
    faults = collect_faults(text)
    if faults:
        raise GateError("; ".join(faults))
    raw = text.encode("utf-8")
    target = Path(dest)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(raw)
    return len(raw)


def main(argv):
    """Entrypoint: write EXCUSE to DEST (or argv[1]) and report."""
    dest = argv[1] if len(argv) > 1 else DEST
    try:
        nbytes = emit(EXCUSE, dest)
    except GateError as exc:
        print("gate rejected entry: %s" % exc, file=sys.stderr)
        return 2
    print("wrote %d bytes (%d chars) to %s" % (nbytes, len(EXCUSE), dest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
