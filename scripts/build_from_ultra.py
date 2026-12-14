#!/usr/bin/env python3
"""Build final 128MB chopin boot.img from the Doubao-built ultra kernel.

Uses the SukiSU-Nova + SUSFS kernel from wu841756369/chopin-sukisu-ultra-kernel
release, patches the version banner to the requested string, recompresses with
GNU gzip -9 -n, and keeps the exact ramdisk / MTK DTB / AVB footer from the
known-bootable baseline boot.img.
"""
import argparse
import hashlib
import pathlib
import struct
import subprocess
import tempfile
import zlib

PS = 2048
TARGET = 128 * 1024 * 1024
DTB_LEN = 204360
AVB_LEN = 64

NEW_BANNER = (
    "Linux version 4.14.186-B站by吴风数码 (builder@chopin) (clang-13, lld) "
    "#1 SMP PREEMPT Thu Dec 10 10:52:37 EST 2026\n"
).encode("utf-8")
NEW_PROC = b"%s version %s (builder@chopin) (clang-13, lld) %s\n"


def patch_banner(image: bytearray):
    s = image.find(b"Linux version")
    e = image.find(b"\0", s)
    assert s >= 0 and e > s, "linux_banner not found"
    old = bytes(image[s:e])
    assert len(NEW_BANNER) <= len(old), f"banner too long: {len(NEW_BANNER)}>{len(old)}"
    image[s:e] = NEW_BANNER + b" " * (len(old) - len(NEW_BANNER))
    t = image.find(b"%s version %s")
    if t >= 0:
        te = image.find(b"\0", t)
        oldt = bytes(image[t:te])
        assert len(NEW_PROC) <= len(oldt), "proc banner too long"
        image[t:te] = NEW_PROC + b" " * (len(oldt) - len(NEW_PROC))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kernel", required=True, help="Image.gz or raw Image from ultra release")
    ap.add_argument("--base", required=True, help="known-bootable 128MB boot.img")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    # --- load kernel image ---
    kp = pathlib.Path(args.kernel).read_bytes()
    if kp[:2] == b"\x1f\x8b":
        obj = zlib.decompressobj(16 + zlib.MAX_WBITS)
        image = bytearray(obj.decompress(kp))
        assert not obj.unused_data, "unexpected trailing data in kernel gzip"
    else:
        image = bytearray(kp)
    print(f"kernel image: {len(image)} bytes")

    # --- patch banner in-place (same total length, no layout shift) ---
    patch_banner(image)

    # --- GNU gzip -9 -n (byte-level compatible with Android boot) ---
    with tempfile.NamedTemporaryFile(suffix=".Image", delete=False) as f:
        f.write(image)
        raw_path = f.name
    gz_path = raw_path + ".gz"
    subprocess.run(["gzip", "-9", "-n", "-c", raw_path], stdout=open(gz_path, "wb"), check=True)
    kgz = pathlib.Path(gz_path).read_bytes()
    pathlib.Path(raw_path).unlink()
    pathlib.Path(gz_path).unlink()
    print(f"kernel gzip: {len(kgz)} bytes")

    # --- baseline parts ---
    b = pathlib.Path(args.base).read_bytes()
    assert b[:8] == b"ANDROID!"
    bks = int.from_bytes(b[8:12], "little")
    brs = int.from_bytes(b[16:20], "little")
    boff = ((PS + bks + PS - 1) // PS) * PS
    beoff = ((boff + brs + PS - 1) // PS) * PS
    ramdisk = b[boff:boff + brs]
    dtb = b[beoff:beoff + DTB_LEN]
    avb = b[TARGET - AVB_LEN:]

    # --- assemble ---
    hdr = bytearray(b[:PS])
    struct.pack_into("<I", hdr, 8, len(kgz))
    hdr[572:604] = b"\0" * 32
    out = bytearray(hdr) + bytearray(kgz)
    nroff = ((PS + len(kgz) + PS - 1) // PS) * PS
    out += b"\0" * (nroff - len(out))
    out += ramdisk
    aligned = ((len(out) + PS - 1) // PS) * PS
    out += b"\0" * (aligned - len(out))
    out += dtb
    out += b"\0" * (TARGET - AVB_LEN - len(out))
    out += avb
    assert len(out) == TARGET

    pathlib.Path(args.out).write_bytes(out)
    kimg = zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(kgz)
    banner = kimg[kimg.find(b"Linux version"):kimg.find(b"\0", kimg.find(b"Linux version"))]
    print(f"banner: {banner.decode('utf-8').rstrip()}")
    print(f"ramdisk sha256 {hashlib.sha256(ramdisk).hexdigest()}")
    print(f"dtb {len(dtb)} bytes, avb footer {avb[:4]!r}")
    print(f"out {args.out} size={len(out)} sha256={hashlib.sha256(out).hexdigest()}")


if __name__ == "__main__":
    main()
