#!/usr/bin/env python3
"""Set only LOCALVERSION; leave all KSU/SUSFS config untouched.

The stock defconfig already has CONFIG_KSU_SUSFS=y and the pinned KernelSU
submodule (81386f8) carries the SUSFS implementation. Forcing extra SUSFS
sub-options previously produced a bootloop on chopin, so keep the rest exact.
"""
import pathlib
import sys

path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "arch/arm64/configs/chopin_user_defconfig")
lines = path.read_text(encoding="utf-8", errors="surrogateescape").splitlines()

out = []
done_lv = done_auto = False
for line in lines:
    if line.startswith("CONFIG_LOCALVERSION="):
        out.append('CONFIG_LOCALVERSION="-B站by吴风数码"')
        done_lv = True
    elif line.startswith("CONFIG_LOCALVERSION_AUTO="):
        out.append("CONFIG_LOCALVERSION_AUTO=n")
        done_auto = True
    else:
        out.append(line)
if not done_lv:
    out.append('CONFIG_LOCALVERSION="-B站by吴风数码"')
if not done_auto:
    out.append("CONFIG_LOCALVERSION_AUTO=n")

path.write_text("\n".join(out) + "\n", encoding="utf-8", errors="surrogateescape")
print(f"patched {path}: LOCALVERSION set, KSU/SUSFS untouched")
print("KSU lines:", [l for l in out if "KSU" in l])
