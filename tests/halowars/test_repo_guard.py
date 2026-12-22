"""Tests for tools/halowars/repo_guard.py. Run: python tests/halowars/test_repo_guard.py"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools" / "halowars"))
from repo_guard import SIZE_LIMIT, violations  # noqa: E402


def head(data):
    return lambda path: data


def test_refuses_by_folder():
    assert violations(["app/generated/a.cpp"], head(b"int a;"))
    assert violations(["app/assets/x.txt"], head(b"x"))
    assert violations(["out/log.txt"], head(b"x"))


def test_allows_the_generated_cmake_stub():
    assert violations(["app/generated/rexglue.cmake"], head(b"set(")) == []


def test_refuses_by_type():
    for name in ["d.iso", "d.xex", "D.XEX", "m.era", "v.bik", "s.pck", "h.nro", "s.dksh", "s.ucode"]:
        assert violations([name], head(b"text")), name


def test_refuses_renamed_game_files():
    for magic in [b"XEX2", b"BIKi", b"AKPK", b"\x10\x2a\x11\x00", b"DKSH", b"MZ\x90\x00"]:
        assert violations(["notes.txt"], head(magic + b"\0" * 28)), magic


def test_refuses_images_that_are_not_listed():
    assert violations(["docs/title.png"], head(b"\x89PNG"))
    assert violations(["app/thirdparty/lib/logo.png"], head(b"\x89PNG")) == []


def test_refuses_large_files_outside_thirdparty():
    big = head(b"a" * (SIZE_LIMIT + 1))
    assert violations(["data.txt"], big)
    assert violations(["sdk/thirdparty/lib/big.c"], big) == []


def test_allows_source():
    assert violations(["tools/halowars/disc.py"], head(b"import os")) == []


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
