#!/usr/bin/env python3
"""Minimal SUSFS config: master switch on, every optional SUSFS feature OFF.

Earlier builds left all CONFIG_KSU_SUSFS_* sub-options enabled (the repo
defconfig already contains them). On chopin that combination bootloops.
This script keeps the SUSFS core hooks but disables optional features so the
resulting kernel stays as close as possible to the known-bootable baseline.
"""
import pathlib
import sys

path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "arch/arm64/configs/chopin_user_defconfig")
lines = path.read_text(encoding="utf-8", errors="surrogateescape").splitlines()

out = []
done_lv = done_auto = False
seen_master = False
for line in lines:
    if line.startswith("CONFIG_LOCALVERSION="):
        out.append('CONFIG_LOCALVERSION="-B站by吴风数码"')
        done_lv = True
    elif line.startswith("CONFIG_LOCALVERSION_AUTO="):
        out.append("CONFIG_LOCALVERSION_AUTO=n")
        done_auto = True
    elif line.startswith("CONFIG_KSU_SUSFS="):
        out.append(line)          # keep master switch as-is (y)
        seen_master = True
    elif line.startswith("CONFIG_KSU_SUSFS_"):
        opt = line.split("=", 1)[0]
        if line.startswith("# "):
            out.append(line)      # already disabled
        else:
            out.append(f"# {opt} is not set")
    else:
        out.append(line)

if not done_lv:
    out.append('CONFIG_LOCALVERSION="-B站by吴风数码"')
if not done_auto:
    out.append("CONFIG_LOCALVERSION_AUTO=n")
if not seen_master:
    out.append("CONFIG_KSU_SUSFS=y")

path.write_text("\n".join(out) + "\n", encoding="utf-8", errors="surrogateescape")
enabled = [l for l in out if l.startswith("CONFIG_KSU_SUSFS") and "=" in l and not l.startswith("#")]
print(f"patched {path}")
print("enabled SUSFS options:", enabled)
