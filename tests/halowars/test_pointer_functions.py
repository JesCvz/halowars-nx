import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "halowars"))
from pointer_functions import missed_functions, size_of, swallowed

BASE = 0x82000000
CODE = (0x82001000, 0x82001100)
DATA = [(0x82000800, 0x82000820)]
BLR, NOP = 0x4E800020, 0x38600000


def image(words):
    img = bytearray(0x1100)
    for address, value in words.items():
        struct.pack_into(">I", img, address - BASE, value)
    return bytes(img)


def run(words, starts=(), listed=()):
    return missed_functions(image(words), BASE, [CODE], DATA, set(starts), list(listed))


def test_a_table_entry_after_a_return_is_a_missed_function():
    assert run({0x82000800: 0x82001010, 0x8200100C: BLR, 0x82001010: NOP}) == [0x82001010]


def test_a_function_the_translator_knows_is_not_reported():
    assert run({0x82000800: 0x82001010, 0x82001010: NOP}, starts=[0x82001010]) == []


def test_a_jump_target_inside_a_listed_function_is_not_reported():
    assert run({0x82000800: 0x82001010, 0x82001010: NOP}, listed=[(0x82001000, 0x82001020)]) == []


def test_the_first_address_after_a_listed_function_is_reported():
    assert run({0x82000800: 0x82001020, 0x82001020: NOP}, listed=[(0x82001000, 0x82001020)]) == [0x82001020]


def test_a_pointer_to_padding_or_an_odd_address_is_not_reported():
    assert run({0x82000800: 0x82001010, 0x82000804: 0x82001022}) == []


def test_two_pointers_to_one_function_report_it_once():
    assert run({0x82000800: 0x82001010, 0x82000804: 0x82001010, 0x82001010: NOP}) == [0x82001010]


def size(words, limit=0x82001100):
    return size_of(image(words), BASE, 0x82001010, limit)


def test_size_of_a_shortcut_that_jumps_on():
    assert size({0x82001010: 0x3863FFF0, 0x82001014: 0x4BFFFF00}) == 8


def test_size_goes_past_a_return_that_a_branch_skips():
    # cmpwi; bne +0xC; li r3,0; blr; li r3,1; blr
    words = [0x2B0B0000, 0x409A000C, 0x38600000, BLR, 0x38600001, BLR]
    assert size({0x82001010 + 4 * i: w for i, w in enumerate(words)}) == 0x18


def test_size_is_unknown_when_no_end_comes_before_the_next_function():
    assert size({0x82001010: NOP, 0x82001014: NOP, 0x82001018: BLR}, limit=0x82001018) is None


def test_an_entry_that_takes_in_the_next_function_is_reported():
    words = {0x82001010: NOP, 0x82001014: BLR, 0x82001018: NOP, 0x8200101C: BLR}
    assert swallowed(image(words), BASE, [(0x82001010, 0x82001020)]) == [(0x82001010, 0x82001018)]
    assert swallowed(image(words), BASE, [(0x82001010, 0x82001018)]) == []


if __name__ == "__main__":
    tests = [f for n, f in list(globals().items()) if n.startswith("test_")]
    for t in tests:
        t()
    print(f"{len(tests)}/{len(tests)} passed")
