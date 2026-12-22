"""Finds the functions the translator must be told about, by their instructions, in the game's memory image.

    python tools/halowars/find_special.py out/renut_image.bin

setjmp ends its register save with `std r13,152(r3)`; longjmp reloads with `ld r13,152(rN)`. The fiber functions use
the thread's fiber pointer. Every hit is printed with its surroundings: a hit is a lead, read it before using it.
"""
import struct
import sys

BASE = 0x82000000


def words_of(path):
    data = open(path, "rb").read()
    return struct.unpack(">%dI" % (len(data) // 4), data[: len(data) // 4 * 4])


def function_start(words, i, limit=400):
    """The nearest place before i that follows a blr, an unconditional branch or padding."""
    for j in range(i, max(i - limit, 0), -1):
        previous = words[j - 1]
        if previous == 0x4E800020 or previous == 0 or (previous >> 26 == 18 and not previous & 1):
            return j
    return None


def report(name, words, test):
    hits = [i for i, w in enumerate(words) if test(w)]
    print("%s: %d hit(s)" % (name, len(hits)))
    for i in hits[:12]:
        start = function_start(words, i)
        first = "?" if start is None else "%08X" % (BASE + 4 * start)
        opening = "" if start is None else " ".join("%08X" % w for w in words[start:start + 5])
        print("  %08X in function near %s: %s" % (BASE + 4 * i, first, opening))


def main():
    words = words_of(sys.argv[1])
    report("setjmp   std r13,152(r3)", words, lambda w: w == 0xF9A30098)
    report("longjmp  ld r13,152(rN)", words, lambda w: w & 0xFFE0FFFF == 0xE9A00098 and w >> 16 & 31 not in (1, 13))
    # SwitchToFiber loads a whole new context: the stack pointer itself comes from memory through another register.
    report("fibers   lwz r1,N(rM) / ld r1,N(rM), M not r1", words,
           lambda w: (w >> 26 == 32 or (w >> 26 == 58 and w & 3 == 0)) and w >> 21 & 31 == 1 and w >> 16 & 31 != 1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
