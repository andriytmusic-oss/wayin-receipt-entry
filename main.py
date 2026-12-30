#!/usr/bin/env python3
"""Write the Wayin receipt, word for word, to entry.txt.

The receipt was returned by the Run by Nobody wayin flow and is kept in
receipt.txt beside this file. This program validates it and copies it
byte-identically to $MAKEFUN_OUTPUT_DIR/entry.txt (default /output).
"""

import os
import re
import sys
from pathlib import Path

PLACEHOLDERS = ("{", "}", "TODO", "PLACEHOLDER", "Lorem ipsum")

# A whole wayin receipt: one sentence in quotes, two scores out of 100
# (before and after the answer), and the way-in number. Nothing else.
RECEIPT_RE = re.compile(
    r'^"[^"\n]+" The Scout of The Way In \(runbynobody\.com/wayin\): '
    r"(\d{1,3}) out of 100, then (\d{1,3}) after my answer\. "
    r"Way in number (\d+)\.$"
)


def main() -> int:
    here = Path(__file__).resolve().parent
    receipt = (here / "receipt.txt").read_text(encoding="utf-8")

    if not receipt.strip():
        print("receipt.txt is empty", file=sys.stderr)
        return 1
    if not 1 <= len(receipt) <= 400:
        print(f"receipt must be 1-400 characters, got {len(receipt)}", file=sys.stderr)
        return 1
    for marker in PLACEHOLDERS:
        if marker in receipt:
            print(f"receipt still contains placeholder {marker!r}", file=sys.stderr)
            return 1
    if any(ord(ch) < 32 for ch in receipt):
        print("receipt must be one line, no control characters", file=sys.stderr)
        return 1
    match = RECEIPT_RE.match(receipt)
    if not match:
        print("receipt is not a whole wayin receipt "
              "(quoted line, two scores out of 100, way-in number)",
              file=sys.stderr)
        return 1
    first, second = int(match.group(1)), int(match.group(2))
    if not (0 <= first <= 100 and 0 <= second <= 100):
        print(f"scores must be out of 100, got {first} and {second}",
              file=sys.stderr)
        return 1

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "entry.txt").write_text(receipt, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
