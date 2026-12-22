"""Tests for tools/halowars/hook_addresses.py. Run: python tests/halowars/test_hook_addresses.py"""
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools" / "halowars"))
from hook_addresses import active_hooks, misplaced  # noqa: E402


def hooks_in(text):
    with tempfile.TemporaryDirectory() as folder:
        pathlib.Path(folder, "a.cpp").write_text(text, encoding="utf-8")
        return active_hooks(pathlib.Path(folder))


def test_a_hook_on_a_function_start_is_fine():
    assert misplaced({0x82206B90: ["a.cpp:1"]}, {0x82206B90}) == []


def test_a_hook_elsewhere_is_reported_with_its_place():
    messages = misplaced({0x82206B94: ["a.cpp:1"]}, {0x82206B90})
    assert len(messages) == 1
    assert "82206B94" in messages[0] and "a.cpp:1" in messages[0]


def test_every_form_is_found():
    for form in ("REX_HOOK(sub_82206B90, f)", "REX_HOOK_RAW(sub_82206B90) {", "BANJO_RENUT_HOOK(sub_82206B90, f);",
                 "BANJO_RENUT_HOOK_RAW(sub_82206B90) {", "BANJO_RENUT_HOOK_SHARED(sub_82206B90, f);",
                 'extern "C" REX_FUNC(sub_82206B90) {', "  REX_HOOK(sub_82206B90, f)"):
        assert hooks_in("\n" + form + "\n") == {0x82206B90: ["a.cpp:2"]}, form


def test_left_out_hooks_are_not_active():
    assert hooks_in("BANJO_RENUT_UNHOOKED_HOOK(sub_82206B90, f);\n") == {}
    assert hooks_in("// REX_HOOK(sub_82206B90, f)\n") == {}
    assert hooks_in("/* REX_HOOK(sub_82206B90, f)\n*/\n") == {}


def test_if_0_is_ignored_but_its_else_is_not():
    text = "#if 0\n#if X\nREX_HOOK(sub_82206B90, f)\n#endif\n#else\nREX_HOOK(sub_82206F78, f)\n#endif\n"
    assert hooks_in(text) == {0x82206F78: ["a.cpp:6"]}


def test_a_switch_the_port_leaves_off_is_ignored():
    text = "#if KATAMARI_BANJO_ADDRESS_HOOKS\nREX_HOOK(sub_82206B90, f)\n#endif\nREX_HOOK(sub_82206F78, f)\n"
    assert hooks_in(text) == {0x82206F78: ["a.cpp:4"]}


def test_only_built_files_are_read_when_the_build_is_given():
    with tempfile.TemporaryDirectory() as folder:
        for name in ("a.cpp", "b.cpp", "c.h"):
            pathlib.Path(folder, name).write_text("REX_HOOK(sub_82206B90, f)\n", encoding="utf-8")
        found = active_hooks(pathlib.Path(folder), built={"a.cpp"})
        assert found == {0x82206B90: ["a.cpp:1", "c.h:1"]}


def test_a_declaration_is_not_a_hook():
    assert hooks_in('extern "C" REX_FUNC(sub_82206B90);\n') == {}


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
