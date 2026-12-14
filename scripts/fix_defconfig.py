#!/usr/bin/env python3
"""Conservative SUSFS set: keep core hiding, drop features that alter boot paths.

Build #2 (all SUSFS features on) bootlooped. Disabled here:
  TRY_UMOUNT / AUTO_ADD_*  - unmount or auto-mount during boot
  SPOOF_CMDLINE            - rewrites /proc/cmdline read by Android init
  OPEN_REDIRECT            - experimental open() hook
Keep core path/mount/kstat hiding, uname spoof, magic-mount awareness.
"""
import pathlib
import sys

path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "arch/arm64/configs/chopin_user_defconfig")
lines = path.read_text(encoding="utf-8", errors="surrogateescape").splitlines()

KEEP = {
    "KSU_SUSFS_HAS_MAGIC_MOUNT",
    "KSU_SUSFS_SUS_PATH",
    "KSU_SUSFS_SUS_MOUNT",
    "KSU_SUSFS_SUS_KSTAT",
    "KSU_SUSFS_SPOOF_UNAME",
    "KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS",
}
DROP = [
    "KSU_SUSFS_AUTO_ADD_SUS_KSU_DEFAULT_MOUNT",
    "KSU_SUSFS_AUTO_ADD_SUS_BIND_MOUNT",
    "KSU_SUSFS_SUS_OVERLAYFS",
    "KSU_SUSFS_TRY_UMOUNT",
    "KSU_SUSFS_AUTO_ADD_TRY_UMOUNT_FOR_BIND_MOUNT",
    "KSU_SUSFS_ENABLE_LOG",
    "KSU_SUSFS_SPOOF_CMDLINE_OR_BOOTCONFIG",
    "KSU_SUSFS_OPEN_REDIRECT",
]

out = []
done_lv = done_auto = False
for line in lines:
    if line.startswith("CONFIG_LOCALVERSION="):
        out.append('CONFIG_LOCALVERSION="-B站by吴风数码"')
        done_lv = True
    elif line.startswith("CONFIG_LOCALVERSION_AUTO="):
        out.append("CONFIG_LOCALVERSION_AUTO=n")
        done_auto = True
    elif line.startswith("CONFIG_KSU_SUSFS="):
        out.append("CONFIG_KSU_SUSFS=y")
    elif line.startswith("KSU_SUSFS_"):
        pass  # malformed option without CONFIG_ prefix
    else:
        out.append(line)
if not done_lv:
    out.append('CONFIG_LOCALVERSION="-B站by吴风数码"')
if not done_auto:
    out.append("CONFIG_LOCALVERSION_AUTO=n")
for opt in KEEP:
    out.append(f"CONFIG_{opt}=y")
for opt in DROP:
    out.append(f"# CONFIG_{opt} is not set")

path.write_text("\n".join(out) + "\n", encoding="utf-8", errors="surrogateescape")
print(f"patched {path}")
print("kept:", sorted(KEEP))
print("dropped:", DROP)
