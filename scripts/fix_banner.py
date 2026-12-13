#!/usr/bin/env python3
"""Shorten LINUX_COMPILER so MIUI can display the kernel version in Settings."""
import pathlib
import sys

path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "scripts/mkcompile_h")
lines = path.read_text(encoding="utf-8", errors="surrogateescape").splitlines(True)
out = []
done_cc = done_ld = False
i = 0
while i < len(lines):
    line = lines[i]
    if line.lstrip().startswith("CC_VERSION="):
        out.append('CC_VERSION="clang-13"\n')
        done_cc = True
        i += 1
        continue
    if line.lstrip().startswith("LD_VERSION="):
        out.append('LD_VERSION="lld"\n')
        done_ld = True
        i += 1
        while i < len(lines) and lines[i].lstrip().startswith("|"):
            i += 1
        continue
    out.append(line)
    i += 1

if not (done_cc and done_ld):
    raise SystemExit("mkcompile_h layout changed; could not shorten compiler banner")
path.write_text("".join(out), encoding="utf-8", errors="surrogateescape")
print(f"patched {path}: LINUX_COMPILER=clang-13, lld")
