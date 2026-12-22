"""Tests for tools/halowars/shaders.py, with made-up containers. Run: python tests/halowars/test_shaders.py"""
import pathlib
import struct
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "halowars"))
import shaders  # noqa: E402


def container(fill, vertex=True, physical=0x20):
    """A container as the program image stores them: header, a constant table offset, a shader block, then the code."""
    head = struct.pack(">9I", 0x102A1100 | vertex, 0x40, physical, 0, 0x24, 0x24, 0x28, 0, 0)
    return head + bytes(4) + struct.pack(">2I", 0, physical) + bytes(0x40 - 0x30) + bytes([fill]) * physical


def collected(image=b"", captured=()):
    with tempfile.TemporaryDirectory() as folder:
        source, out = pathlib.Path(folder, "in"), pathlib.Path(folder, "out")
        source.mkdir()
        for name, data in captured:
            (source / name).write_bytes(data)
        count = shaders.collect(image, [source], out)
        return count, {p.name: p.read_bytes() for p in out.iterdir()}


def fails(call, *words):
    try:
        call()
    except shaders.ShaderError as error:
        assert all(w in str(error) for w in words), error
        return
    assert False, "no error"


def test_a_shader_is_kept_once():
    a, b = container(1), container(2, vertex=False)
    count, files = collected(a + bytes(12) + a + b, [("vs_1.bin", a), ("ps_2.bin", b)])
    assert count == 2 and sorted(files.values()) == sorted([a, b])
    assert sorted(n[:3] for n in files) == ["ps_", "vs_"]


def test_a_captured_shader_is_added_under_its_own_name():
    data = container(7)
    count, files = collected(captured=[("vs_wrongname.bin", data)])
    assert count == 1 and list(files) == [shaders.file_name(data)]


def test_a_cut_off_container_is_refused_by_name():
    fails(lambda: collected(captured=[("vs_cut.bin", container(3)[:-1])]), "vs_cut.bin")


def test_a_file_that_is_no_shader_is_refused_by_name():
    fails(lambda: collected(captured=[("vs_text.bin", b"hello")]), "vs_text.bin")


def test_the_output_may_not_be_a_tracked_folder():
    fails(lambda: shaders.collect(b"", [], ROOT / "docs" / "shaders"), "out")
    shaders.check_output(ROOT / "out" / "renut_shader_dump")


def test_a_missing_captured_folder_is_empty():
    with tempfile.TemporaryDirectory() as folder:
        assert shaders.collect(b"", [pathlib.Path(folder, "none")], pathlib.Path(folder, "out")) == 0


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    failed = 0
    for name, test in tests:
        try:
            test()
        except AssertionError as error:
            failed += 1
            print("FAIL", name, error)
    print(f"{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)
