#!/usr/bin/env python3
"""Replace the kernel inside an Android boot image, keep the original ramdisk."""
import argparse
import pathlib
import struct

MAGIC = b"ANDROID!"


def parse(path):
    data = pathlib.Path(path).read_bytes()
    if data[:8] != MAGIC:
        raise SystemExit(f"{path}: not an Android boot image")
    ks, ka, rs, ra, ss, sa, ta, ps = struct.unpack_from("<8I", data, 8)
    if ps == 0:
        raise SystemExit("invalid page size")
    roff = ((ps + ks + ps - 1) // ps) * ps
    return {
        "data": data,
        "header": data[:ps],
        "ks": ks,
        "rs": rs,
        "ps": ps,
        "kernel": data[ps:ps + ks],
        "ramdisk": data[roff:roff + rs],
        "roff": roff,
    }


def align(size, ps):
    return ((size + ps - 1) // ps) * ps


def strip_appended_dtb(kernel):
    """Drop bytes after the gzip stream. chopin expects a bare Image.gz."""
    if kernel[:2] != b"\x1f\x8b":
        return kernel
    import zlib
    d = zlib.decompressobj(16 + zlib.MAX_WBITS)
    d.decompress(kernel)
    trimmed = kernel[:len(kernel) - len(d.unused_data)]
    if len(trimmed) != len(kernel):
        print(f"stripped {len(kernel) - len(trimmed)} trailing bytes (DTB)")
    return trimmed


def pack(base, kernel_path, output, strip_dtb=False):
    boot = parse(base)
    kernel = pathlib.Path(kernel_path).read_bytes()
    if strip_dtb:
        kernel = strip_appended_dtb(kernel)
    ps = boot["ps"]
    header = bytearray(boot["header"])
    struct.pack_into("<I", header, 8, len(kernel))
    out = bytearray()
    out += header
    out += kernel
    out += b"\x00" * (align(len(kernel), ps) - len(kernel))
    out += boot["ramdisk"]
    out += b"\x00" * (align(len(boot["ramdisk"]), ps) - len(boot["ramdisk"]))
    pathlib.Path(output).write_bytes(out)
    print(f"packed {output}: {len(out)} bytes, kernel={len(kernel)}, ramdisk={boot['rs']}")


def verify(path):
    boot = parse(path)
    print(
        f"verified {path}: page={boot['ps']} kernel={boot['ks']} "
        f"ramdisk={boot['rs']} kernel_magic={boot['kernel'][:3].hex()}"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot")
    ap.add_argument("--kernel")
    ap.add_argument("--output")
    ap.add_argument("--verify")
    ap.add_argument("--strip-dtb", action="store_true")
    args = ap.parse_args()
    if args.verify:
        verify(args.verify)
    elif args.boot and args.kernel and args.output:
        pack(args.boot, args.kernel, args.output, args.strip_dtb)
        verify(args.output)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
