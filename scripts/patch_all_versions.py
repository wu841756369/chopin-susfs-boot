#!/usr/bin/env python3
"""Patch the kernel UTS release / vermagic string to match the bootable baseline.

The Doubao SUSFS kernel carries UTS_RELEASE = 4.14.186-gaa24d707761c while the
known-bootable baseline uses 4.14.186-B站by吴风数码. A vermagic mismatch makes
vendor kernel modules (.ko) fail to load -> bootloop. This patches the
standalone UTS release slot (the one surrounded by NUL padding, used for
module vermagic and /proc/sys/kernel/osrelease), leaving firmware-path strings
and linux_banner (handled separately by build_from_ultra.py) untouched.
"""
import argparse
import pathlib

OLD = b"4.14.186-gaa24d707761c"
NEW = "4.14.186-B站by吴风数码".encode("utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True, help="raw kernel Image")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    image = bytearray(pathlib.Path(args.inp).read_bytes())
    patched = 0
    pos = 0
    while True:
        i = image.find(OLD, pos)
        if i < 0:
            break
        # Only patch the slot with >=5 NUL bytes after it (the UTS/vermagic one).
        j = i + len(OLD)
        n = 0
        while j + n < len(image) and image[j + n] == 0:
            n += 1
        if n >= (len(NEW) - len(OLD)):
            image[i:j] = NEW + b"\0" * n
            patched += 1
            pos = i + len(NEW) + n
        else:
            pos = j
    print(f"patched {patched} UTS/vermagic slot(s): {OLD.decode()} -> {NEW.decode('utf-8')}")
    assert patched >= 1, "no patchable UTS release slot found"
    pathlib.Path(args.out).write_bytes(image)


if __name__ == "__main__":
    main()
