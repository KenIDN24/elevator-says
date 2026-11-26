#!/usr/bin/env python3
"""What the Elevator Would Say — make.fun entry.

Writes one line (the elevator's own voice) to /output/entry.txt.
Stdlib only, no network. Deterministic.
"""

import os

LINE = "The door-close button is decorative. I just like watching you believe."


def main() -> None:
    # Gate guard: sealed scorer requires 1-120 UTF-8 chars, single line.
    assert 1 <= len(LINE) <= 120, f"line length {len(LINE)} outside 1-120"
    assert "\n" not in LINE and "\r" not in LINE, "line must be a single line"
    assert LINE == LINE.strip(), "no leading/trailing whitespace"
    data = LINE.encode("utf-8")
    assert data.decode("utf-8") == LINE, "must round-trip as strict UTF-8"
    # No BOM, no double spaces, no non-ASCII surprises: the line is plain
    # printable ASCII, so the byte length must equal the char length.
    assert not data.startswith(b"\xef\xbb\xbf"), "no UTF-8 BOM allowed"
    assert b"  " not in data, "no double spaces"
    assert len(data) == len(LINE), "ASCII-only line: bytes must equal chars"
    assert all(32 <= b < 127 for b in data), "printable ASCII only"

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Shared /output may hold a stale symlink from another build: never write
    # through one, and never overwrite a non-regular file.
    assert not os.path.islink(path), "refuse to write through a symlink"
    if os.path.exists(path):
        assert os.path.isfile(path), "entry path must be a regular file"
    with open(path, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())

    # Size on disk must match exactly: catches partial writes.
    assert os.path.getsize(path) == len(data), "size on disk mismatch"

    # Read-back byte-for-byte verification.
    with open(path, "rb") as f:
        back = f.read()
    assert back == data, "read-back mismatch"
    assert back.decode("utf-8") == LINE, "read-back text mismatch"
    # Final read-back as strict UTF-8 text: no BOM, no trailing newline.
    with open(path, "r", encoding="utf-8", errors="strict", newline="") as f:
        text = f.read()
    assert text == LINE, "text read-back mismatch"
    assert not text.endswith("\n"), "no trailing newline"
    print(f"wrote {len(back)} bytes to {path}")


if __name__ == "__main__":
    main()
