"""Tests for tools/halowars/disc.py. Run: python tests/halowars/test_disc.py"""
import collections
import pathlib
import struct
import sys
import tempfile
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools" / "halowars"))
import disc  # noqa: E402

Usage = collections.namedtuple("Usage", "total used free")


def fake_xex(version, title=0x4D530808):
    """An XEX2 header with only an execution info block, at 0x100."""
    data = bytearray(0x200)
    data[:4] = b"XEX2"
    struct.pack_into(">I", data, 0x14, 1)
    struct.pack_into(">II", data, 0x18, 0x00040006, 0x100)
    struct.pack_into(">IIII", data, 0x100, 0x2648B23F, version, version, title)
    return bytes(data)


def fake_iso(path, xex, base):
    """A disc image that holds one file, default.xex."""
    sector = 2048
    table = struct.pack("<HHIIBB", 0, 0, 40, len(xex), 0, 11) + b"default.xex"
    volume = bytearray(sector)
    volume[:20] = volume[0x7EC:0x7EC + 20] = b"MICROSOFT*XBOX*MEDIA"
    struct.pack_into("<II", volume, 0x14, 36, len(table))
    with open(path, "wb") as out:
        for number, data in ((32, bytes(volume)), (36, table), (40, xex)):
            out.seek(base + number * sector)
            out.write(data)


def refusal(call, kind):
    try:
        call()
    except kind as error:
        return str(error)
    raise AssertionError(f"no {kind.__name__}")


def test_refuses_something_that_is_not_an_xex():
    refusal(lambda: disc.check_xex(b"hello" * 100), disc.WrongDisc)


def test_names_the_version_it_needs():
    text = refusal(lambda: disc.check_xex(b"XEX2" + bytes(5000)), disc.WrongDisc)
    assert "0.0.0.10" in text


def test_names_both_versions_for_another_revision():
    text = refusal(lambda: disc.check_xex(fake_xex(11)), disc.WrongDisc)
    assert "0.0.0.11" in text and "0.0.0.10" in text


def test_names_another_game():
    text = refusal(lambda: disc.check_xex(fake_xex(10, 0x4D5307E8)), disc.WrongDisc)
    assert "4D5307E8" in text


def test_refuses_a_changed_executable_of_the_right_version():
    refusal(lambda: disc.check_xex(fake_xex(10)), disc.WrongDisc)


def test_finds_the_game_in_full_and_trimmed_images_and_writes_nothing_for_the_wrong_one():
    with tempfile.TemporaryDirectory() as folder:
        folder = pathlib.Path(folder)
        for base in (0, 0x02080000):
            iso, out = folder / "game.iso", folder / "out"
            fake_iso(iso, fake_xex(11), base)
            text = refusal(lambda: disc.extract(iso, out), disc.WrongDisc)
            assert "0.0.0.11" in text
            assert not out.exists()


def test_stops_when_the_disk_is_nearly_full():
    with tempfile.TemporaryDirectory() as folder:
        folder = pathlib.Path(folder)
        fake_iso(folder / "game.iso", fake_xex(10), 0)
        with mock.patch.object(disc, "check_xex"), \
                mock.patch.object(disc.shutil, "disk_usage", return_value=Usage(0, 0, 1 << 30)):
            text = refusal(lambda: disc.extract(folder / "game.iso", folder / "out"), OSError)
        assert "6 GB" in text and "free" in text


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    failed = 0
    for name, test in tests:
        try:
            test()
            print("ok  ", name)
        except Exception as error:
            failed += 1
            print("FAIL", name, type(error).__name__, error)
    print(f"{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)
