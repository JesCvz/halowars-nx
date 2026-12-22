"""Reports where the Direct3D functions the renderer hooks are in this game.

    python tools/halowars/hook_report.py --gen app/generated --image out/renut_image.bin --leads out/sig_*.txt

--leads: outputs of tools/xdk_sigmatch.py find. Those tables are for other XDK versions, so an address they give is a
lead: check it in the code before hooking it. The report also lists the library's entry points (functions that code
outside the library calls or points to) and which of them build draw packets.
"""
import argparse
import bisect
import collections
import glob
import pathlib
import re
import struct
import sys

BASE = 0x82000000
CODE = (0x82140000, 0x829A0000)
LIBRARY = (0x821F8000, 0x8221E000)  # where every PM4 draw header is built (docs/halowars-graphics-hooks.md)
DRAW_OPCODES = {0x2200: "DRAW_INDX", 0x3600: "DRAW_INDX_2"}


def classify(hits):
    """found: one address; ambiguous: several; missing: none."""
    kinds = {}
    for name, addresses in hits.items():
        count = len(set(addresses))
        kinds[name] = "missing" if count == 0 else "found" if count == 1 else "ambiguous"
    return kinds


def read_leads(paths):
    hits = collections.defaultdict(list)
    for path in paths:
        for line in pathlib.Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
            match = re.match(r"(\S+)\s+((?:[0-9A-F]{8}[ ,]*)+|not found|.*times.*)", line)
            if match and "D3D" in match[1] or match and match[1].startswith("XG"):
                hits[match[1]] += [int(a, 16) for a in re.findall(r"\b[0-9A-F]{8}\b", match[2])]
    return hits


class Image:
    def __init__(self, path, gen):
        data = pathlib.Path(path).read_bytes()
        self.words = struct.unpack(">%dI" % (len(data) // 4), data[:len(data) // 4 * 4])
        text = pathlib.Path(gen, "renut_funcs.h").read_text(encoding="utf-8")
        self.starts = sorted({int(a, 16) for a in re.findall(r"sub_([0-9A-F]{8})", text)})

    def word(self, address):
        return self.words[(address - BASE) >> 2]

    def function(self, address):
        return self.starts[bisect.bisect_right(self.starts, address) - 1]

    def calls(self):
        """(from, to) of every direct call or tail jump to a function start."""
        known = set(self.starts)
        for address in range(CODE[0], CODE[1], 4):
            word = self.word(address)
            if word >> 26 == 18:
                offset = word & 0x03FFFFFC
                target = address + (offset - 0x4000000 if offset & 0x2000000 else offset)
                if target in known:
                    yield address, target

    def draws(self):
        """{function: packet names} for each function that builds a draw packet header."""
        found = collections.defaultdict(set)
        for address in range(CODE[0], CODE[1], 4):
            word = self.word(address)
            if word >> 16 & 0xFC1F == 0x3C00 and word & 0xFF00 == 0xC000:
                for later in range(address + 4, address + 48, 4):
                    other = self.word(later)
                    if other >> 26 == 24 and other >> 21 & 31 == word >> 21 & 31 and other & 0xFF00 in DRAW_OPCODES:
                        found[self.function(address)].add(DRAW_OPCODES[other & 0xFF00])
                        break
        return found


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--gen", required=True)
    parser.add_argument("--image", required=True)
    parser.add_argument("--leads", nargs="+", required=True)
    args = parser.parse_args()
    leads = read_leads([p for pattern in args.leads for p in glob.glob(pattern)])
    image = Image(args.image, args.gen)
    names = collections.defaultdict(set)
    for name, addresses in leads.items():
        for address in addresses:
            names[address].add(name)
    outside = collections.Counter()
    inside = lambda a: LIBRARY[0] <= a < LIBRARY[1]
    for source, target in image.calls():
        if inside(target) and not inside(source):
            outside[target] += 1
    kinds = classify(leads)
    print("names:", dict(collections.Counter(kinds.values())))
    print("ambiguous:", ", ".join("%s %s" % (n, "/".join("%08X" % a for a in sorted(set(leads[n]))))
                                  for n, k in sorted(kinds.items()) if k == "ambiguous") or "none")
    draws = image.draws()
    print("\nfunctions that build draw packets (calls from outside the library)")
    for address in sorted(draws):
        print("  %08X %-24s %4d  %s%s" % (address, "+".join(sorted(draws[address])), outside[address],
                                         " ".join(sorted(names[address])) or "?",
                                         "" if inside(address) else "  OUTSIDE THE LIBRARY"))
    named = sum(1 for a in outside if names[a])
    print("\nlibrary entry points called from outside: %d, %d of them named" % (len(outside), named))
    for address, count in sorted(outside.items(), key=lambda item: -item[1]):
        print("  %08X %4d  %s" % (address, count, " ".join(sorted(names[address])) or "?"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
