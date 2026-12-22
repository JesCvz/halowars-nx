import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "halowars"))
import place_hooks  # noqa: E402

MAP = json.loads((ROOT / "tools" / "halowars" / "d3d_map.json").read_text(encoding="ascii"))
LIBRARY = range(0x821F8000, 0x8221E000)


def test_no_two_names_share_an_address():
    addresses = [v["address"] for v in MAP.values() if v["address"]]
    assert len(addresses) == len(set(addresses))


def test_every_address_is_inside_the_library():
    assert [n for n, v in MAP.items() if v["address"] and int(v["address"], 16) not in LIBRARY] == ["D3DDevice_SetTexture_Inline"]


def test_every_entry_says_why_and_unsure_ones_say_how_to_confirm():
    for name, v in MAP.items():
        assert v["confidence"] in ("high", "medium") and v["evidence"], name
        assert ("confirm" in v) == (v["confidence"] == "medium"), name


def test_every_address_is_a_function_of_the_game():
    init = ROOT / "app" / "generated" / "renut_init.cpp"
    if not init.exists():
        print("  (no generated code here: function starts not checked)")
        return
    starts = set(re.findall(r"\{\s*0x(8[0-9A-Fa-f]{7}),", init.read_text(encoding="utf-8", errors="replace")))
    assert [n for n, v in MAP.items() if v["address"] and v["address"][2:] not in starts] == []


def test_every_hook_line_is_where_the_map_says():
    wrong = place_hooks.disagreements(ROOT, MAP)
    assert wrong == [], f"{len(wrong)}: {wrong[:5]}"


def test_a_placed_hook_line_and_an_absent_one():
    line = "BANJO_RENUT_UNHOOKED_HOOK(sub_82000001, F_hook);  // D3DDevice_F  // katamari-nx: not hooked"
    placed = place_hooks.place(line, {"D3DDevice_F": {"address": "0x82200020", "evidence": "why"}})
    assert placed == "BANJO_RENUT_HOOK(sub_82200020, F_hook);  // D3DDevice_F  // halowars-nx: why"
    absent = place_hooks.place(placed, {"D3DDevice_F": {"address": None, "evidence": "not linked"}})
    assert absent == "BANJO_RENUT_UNHOOKED_HOOK(sub_82200020, F_hook);  // D3DDevice_F  // halowars-nx: not linked"
    kept = place_hooks.place(placed, {"D3DDevice_F": {"address": "0x82200020", "evidence": "why", "original": "fine"}})
    assert kept == "BANJO_RENUT_UNHOOKED_HOOK(sub_82200020, F_hook);  // D3DDevice_F  // halowars-nx: fine"


def test_set_fvf_runs_as_the_game_has_it():
    """SetFVF was once taken for SetVertexDeclaration: the renderer got a format code (0x102) for a declaration."""
    entries = json.loads((ROOT / "tools" / "halowars" / "d3d_map.json").read_text(encoding="utf-8"))
    assert entries["D3DDevice_SetVertexDeclaration"]["address"] is None
    assert entries["D3DDevice_SetFVF"]["address"] == "0x82207180" and entries["D3DDevice_SetFVF"]["original"]


def test_no_hook_waits_for_another_file_to_call_it():
    """The _SHARED form only defines a function that the kit's first game called from files this port does not build."""
    line = "BANJO_RENUT_HOOK_SHARED(sub_82000000, F_hook);  // D3DDevice_F"
    placed = place_hooks.place(line, {"D3DDevice_F": {"address": "0x82200020", "evidence": "why"}})
    assert placed.startswith("BANJO_RENUT_HOOK(sub_82200020, F_hook);"), placed
    bound = re.compile(r"^BANJO_RENUT_HOOK\w*_SHARED\(", re.M)
    assert not [p.name for p in (ROOT / place_hooks.HOOKS).glob("*.cpp") if bound.search(p.read_text(encoding="utf-8"))]


if __name__ == "__main__":
    tests = [f for n, f in list(globals().items()) if n.startswith("test_")]
    for t in tests:
        t()
    print(f"{len(tests)}/{len(tests)} passed")
