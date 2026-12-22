"""Tests for tools/halowars/hook_report.py. Run: python tests/halowars/test_hook_report.py"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools" / "halowars"))
from hook_report import classify  # noqa: E402


def test_one_address_is_found():
    assert classify({"D3DDevice_Swap": [0x82211000]}) == {"D3DDevice_Swap": "found"}


def test_two_addresses_are_ambiguous():
    assert classify({"D3DDevice_GetA": [0x82211000, 0x82211008]}) == {"D3DDevice_GetA": "ambiguous"}


def test_the_same_address_twice_is_found():
    assert classify({"D3DDevice_Swap": [0x82211000, 0x82211000]}) == {"D3DDevice_Swap": "found"}


def test_no_address_is_missing():
    assert classify({"D3DDevice_Clear": []}) == {"D3DDevice_Clear": "missing"}


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    failed = 0
    for name, test in tests:
        try:
            test()
            print("ok  ", name)
        except AssertionError as error:
            failed += 1
            print("FAIL", name, error)
    print(f"{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)
