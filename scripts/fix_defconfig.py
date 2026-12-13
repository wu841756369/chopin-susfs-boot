#!/usr/bin/env python3
"""Enable full SUSFS feature set and set the wanted kernel release string."""
import pathlib
import sys

path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "arch/arm64/configs/chopin_user_defconfig")
lines = path.read_text(encoding="utf-8", errors="surrogateescape").splitlines()

prefixes = (
    "CONFIG_LOCALVERSION=",
    "CONFIG_LOCALVERSION_AUTO=",
    "CONFIG_KSU=",
    "CONFIG_KSU_MANUAL_HOOK=",
    "CONFIG_KSU_SUSFS",
    "KSU_SUSFS_HAS_MAGIC_MOUNT=",
)
kept = [line for line in lines if not line.startswith(prefixes)]

block = """
CONFIG_LOCALVERSION="-B站by吴风数码"
CONFIG_LOCALVERSION_AUTO=n
CONFIG_KSU=y
CONFIG_KSU_MANUAL_HOOK=y
CONFIG_KSU_SUSFS=y
CONFIG_KSU_SUSFS_HAS_MAGIC_MOUNT=y
CONFIG_KSU_SUSFS_SUS_PATH=y
CONFIG_KSU_SUSFS_SUS_MOUNT=y
CONFIG_KSU_SUSFS_AUTO_ADD_SUS_KSU_DEFAULT_MOUNT=y
CONFIG_KSU_SUSFS_AUTO_ADD_SUS_BIND_MOUNT=y
CONFIG_KSU_SUSFS_SUS_KSTAT=y
# CONFIG_KSU_SUSFS_SUS_OVERLAYFS is not set
CONFIG_KSU_SUSFS_TRY_UMOUNT=y
CONFIG_KSU_SUSFS_AUTO_ADD_TRY_UMOUNT_FOR_BIND_MOUNT=y
CONFIG_KSU_SUSFS_SPOOF_UNAME=y
CONFIG_KSU_SUSFS_ENABLE_LOG=y
CONFIG_KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS=y
CONFIG_KSU_SUSFS_SPOOF_CMDLINE_OR_BOOTCONFIG=y
CONFIG_KSU_SUSFS_OPEN_REDIRECT=y
""".strip()

path.write_text("\n".join(kept) + "\n\n# SukiSU + SUSFS (auto configured)\n" + block + "\n",
                encoding="utf-8", errors="surrogateescape")
print(f"patched {path}")
