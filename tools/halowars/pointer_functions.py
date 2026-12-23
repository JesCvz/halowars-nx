"""Functions the game reaches only through pointers in its data (virtual tables), and that the translator missed.

The generator finds functions from calls and from the executable's function list (.pdata). A small function with no
stack frame is not in that list, and one that is only named in a virtual table is never called directly: the game then
stops with "Call to invalid or unregistered function". This prints the missing ones as lines for app/overrides.toml.

  python tools/halowars/pointer_functions.py --image out/renut_image.bin --gen app/generated
"""
import argparse
import bisect
import pathlib
import re
import struct
import sys

BASE = 0x82000000
BLR, BCTR = 0x4E800020, 0x4E800420
IMAGE_SCN_CODE = 0x20
DATA_SECTIONS = (".rdata", ".data")


def _word(img, base, address):
    return struct.unpack_from(">I", img, address - base)[0]


def _signed(value, bits):
    return value - (1 << bits) if value >> (bits - 1) else value


def missed_functions(img, base, code, data, starts, listed):
    """Code addresses that a word of `data` holds, that are not in `starts` nor inside a (start, end) of `listed`."""
    listed = sorted(listed)
    first = [s for s, _ in listed]
    found = set()
    for a, b in data:
        for x in range(a, min(b, base + len(img) - 3), 4):
            v = _word(img, base, x)
            if v % 4 or v in starts or not any(s <= v < e for s, e in code) or _word(img, base, v) == 0:
                continue
            k = bisect.bisect_right(first, v) - 1
            if k >= 0 and v < listed[k][1]:
                continue
            found.add(v)
    return sorted(found)


def size_of(img, base, start, limit):
    """Bytes up to the first return or jump that no branch skips; None if `limit` (the next function) comes first."""
    furthest = start
    for x in range(start, limit, 4):
        w = _word(img, base, x)
        op = w >> 26
        if op == 16 and not w & 1:  # conditional branch
            target = x + _signed(w & 0xFFFC, 16)
            if x < target < limit:
                furthest = max(furthest, target)
        elif op == 18 and not w & 1:  # b
            target = x + _signed(w & 0x3FFFFFC, 26)
            if x < target < limit:
                furthest = max(furthest, target)
            if x >= furthest:
                return x + 4 - start
        elif w in (BLR, BCTR) and x >= furthest:
            return x + 4 - start
    return None


def swallowed(img, base, entries):
    """(entry, next start) for each (start, end) of `entries` that goes on past its first end: a second function in it."""
    ends = ((a, b, size_of(img, base, a, b)) for a, b in entries)
    return [(a, a + n) for a, b, n in ends if n is not None and a + n < b]


def sections(img, base):
    pe = struct.unpack_from("<I", img, 0x3C)[0]
    count, opt = struct.unpack_from("<H", img, pe + 6)[0], struct.unpack_from("<H", img, pe + 20)[0]
    for i in range(count):
        o = pe + 24 + opt + 40 * i
        size, va = struct.unpack_from("<II", img, o + 8)
        yield img[o:o + 8].rstrip(b"\0").decode("ascii"), base + va, base + va + size, struct.unpack_from("<I", img, o + 36)[0]


def listed_functions(img, base, a, b):
    for x in range(a, b - 7, 8):
        start, info = _word(img, base, x), _word(img, base, x + 4)
        if start:
            yield start, start + ((info >> 8) & 0x3FFFFF) * 4


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--image", required=True)
    ap.add_argument("--gen", required=True)
    ap.add_argument("--overrides", default=str(pathlib.Path(__file__).resolve().parents[2] / "app" / "overrides.toml"))
    args = ap.parse_args()
    img = pathlib.Path(args.image).read_bytes()
    init = (pathlib.Path(args.gen) / "renut_init.cpp").read_text(encoding="utf-8", errors="replace")
    starts = {int(m, 16) for m in re.findall(r"\{\s*0x(8[0-9A-Fa-f]{7}),", init)}
    if not starts:
        sys.exit("no functions found in renut_init.cpp")
    secs = list(sections(img, BASE))
    code = [(a, b) for _, a, b, flags in secs if flags & IMAGE_SCN_CODE]
    data = [(a, b) for name, a, b, _ in secs if name in DATA_SECTIONS]
    pdata = next((a, b) for name, a, b, _ in secs if name == ".pdata")
    listed = list(listed_functions(img, BASE, *pdata))
    missed = missed_functions(img, BASE, code, data, starts, listed)
    known = sorted(starts | {s for s, _ in listed} | set(missed))
    unknown = 0
    for v in missed:
        k = bisect.bisect_right(known, v)
        limit = known[k] if k < len(known) else next(b for a, b in code if a <= v < b)
        size = size_of(img, BASE, v, limit)
        before = _word(img, BASE, v - 4)
        ended = before in (0, BLR, BCTR) or before >> 26 == 18
        if size is None or not ended:
            unknown += 1
            print(f"# 0x{v:08X}: look at it by hand (size {size}, word before 0x{before:08X})")
        else:
            print(f'"0x{v:08X}" = {{ size = 0x{size:X} }}')
    entries = re.findall(r'^"0x([0-9A-F]{8})" = \{ size = 0x([0-9A-F]+)', pathlib.Path(args.overrides).read_text(encoding="utf-8"), re.M)
    double = swallowed(img, BASE, [(int(a, 16), int(a, 16) + int(n, 16)) for a, n in entries])
    for a, b in double:
        print(f"# 0x{a:08X}: its size takes in another function at 0x{b:08X}")
    print(f"# {len(missed)} missed, {unknown} to look at by hand", file=sys.stderr)
    return 1 if missed or double else 0


if __name__ == "__main__":
    sys.exit(main())
