"""The device layout the renderer uses is the one Halo Wars' own Direct3D code uses.

Each row: the constant, its offset, and a function of the game whose code must use that offset. Facts only, no game
code. Without generated code (a fresh checkout) only the values are checked."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GPU = ROOT / "app" / "src" / "renut_engine" / "gpu"
D3D, NATIVE, STATE = GPU / "d3d" / "d3d.h", GPU / "d3d" / "d3d_native.h", GPU / "d3d" / "d3d_native_state.cpp"
DEVICE, DRAW = GPU / "d3d" / "hooks" / "device.cpp", GPU / "d3d" / "hooks" / "draw.cpp"
RESOURCE, RENDER = GPU / "d3d" / "hooks" / "resource.cpp", GPU / "render" / "draw.cpp"

LAYOUT = [
    (D3D, "kDeviceAllocSize", 0x5E00, 0x8220A098),
    (D3D, "kDeviceOffsetBehaviorFlags", 23980, 0x8220A098),
    (D3D, "kDeviceOffsetVertexDeclaration", 0x2E2C, 0x82207180),
    (D3D, "kDeviceOffsetIndexBuffer", 0x3094, 0x822002B8),
    (D3D, "kDeviceOffsetRenderTargets", 0x3098, 0x82200690),
    (D3D, "kDeviceOffsetDepthStencil", 0x30A8, 0x82200690),
    (D3D, "kDeviceOffsetStreamSources", 0x30AC, 0x82200198),
    (D3D, "kDeviceOffsetTextures", 0x3100, 0x82202D70),
    (D3D, "kDeviceOffsetPixelShader", 0x3194, 0x82206B90),
    (D3D, "kDeviceOffsetVertexShader", 0x3198, 0x82206F78),
    (D3D, "kDeviceOffsetViewport", 0x3168, 0x82200020),
    (D3D, "kDeviceOffsetPredication", 0x31A4, 0x822123C0),
    (D3D, "kDeviceSnapshotSize", 0x31A8, 0x822123C0),
    (D3D, "kDeviceOffsetVerticesRingEnd", 0x3484, 0x82204160),
    (D3D, "kDeviceOffsetSwapCount", 0x40B0, 0x82214078),
    (D3D, "kDeviceOffsetCommandBuffer", 13516, 0x8220EA88),
    (NATIVE, "ScissorRect", 0x3184, 0x82200020),
    (NATIVE, "PredicationSet", 0x31AC, 0x82215F18),
    (NATIVE, "TilingSurfaces", 0x31B8, 0x82215F18),
    (NATIVE, "AutoFrontBuffer", 0x39EC, 0x82212630),
    (NATIVE, "AutoBackBuffer", 0x39F0, 0x82212630),
    (NATIVE, "AutoDepthStencil", 0x39E8, 0x82212630),
    (STATE, "kScissorTestEnable", 0x2E50, 0x82200020),
    (STATE, "kPresentInterval", 0x351C, 0x822123C0),
    (STATE, "kStreamDeclStrides", 0x2E38, 0x82204160),
    (STATE, "kExportCount", 0x34C0, 0x82203CB0),
    (DEVICE, "kDeviceOffsetSideBuffer", 16728, 0x8220A098),
    (DEVICE, "kDeviceOffsetGammaUpdateFlags", 0x4144, 0x82212630),
    (RENDER, "kDeviceDeclarationOffset", 0x2FA0, 0x822123C0),
]
# The game's own data the renderer reads.
DATA = [
    (STATE, "kRenderStateTable", 0x82BF4880),
    (STATE, "kSamplerStateTable", 0x82BF4D40),
    (STATE, "kFormatTable", 0x820BDDF8),
    (RESOURCE, "kFormatTable", 0x820BDDF8),
    (DRAW, "kFullViewport", 0x820BDE78),
    (DEVICE, "kDeviceCapsVa", 0x820BDF98),
    (DEVICE, "kGlobalQwordVa", 0x82BFE9B8),
    (DEVICE, "kVdGlobalDeviceImportSlot", 0x82000800),
    (RESOURCE, "kGameNoLargePagesVa", 0x82C0106C),
    (RESOURCE, "kHiZOwnerVa", 0x82C0F344),
]


def constant(path, name):
    found = re.findall(rf"constexpr u32 {name} = (0x[0-9A-Fa-f]+|\d+);", path.read_text(encoding="utf-8"))
    assert len(found) == 1, f"{path.name} {name}: {found}"
    return int(found[0], 0)


def test_layout_constants():
    wrong = [f"{p.name} {n}: {constant(p, n):#x}, not {v:#x}" for p, n, v, _ in LAYOUT if constant(p, n) != v]
    assert not wrong, wrong


def test_data_addresses():
    wrong = [f"{p.name} {n}: {constant(p, n):#x}, not {v:#x}" for p, n, v in DATA if constant(p, n) != v]
    assert not wrong, wrong


def test_the_game_uses_these_offsets():
    files = sorted((ROOT / "app" / "generated").glob("renut_recomp.*.cpp"))
    if not files:
        print("  (no generated code here: offsets not checked against the game)")
        return
    wanted = {f for *_, f in LAYOUT}
    numbers = {}
    current = None
    for path in files:
        for line in path.open(encoding="utf-8", errors="replace"):
            start = re.match(r"^\S.*\((?:__imp__)?sub_([0-9A-F]{8})\)", line)
            if start:
                current = int(start[1], 16)
            elif current in wanted and line.lstrip().startswith("// "):
                numbers.setdefault(current, set()).update(int(n) for n in re.findall(r",(\d+)\b", line))
    missing = []
    for _, name, value, function in LAYOUT:
        seen = numbers.get(function, set())
        # An indexed field is reached as (offset / 4 + index) * 4; the snapshot's end is the word after its last one.
        if value not in seen and value // 4 not in seen and value - 4 not in seen:
            missing.append(f"{name} {value:#x} not in {function:08X}")
    assert not missing, missing


def test_nothing_left_at_katamaris_offsets():
    left = []
    for path in GPU.rglob("*"):
        if path.suffix not in (".cpp", ".h"):
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            code, _, comment = line.partition("//")
            if "katamari-nx" not in comment or "halowars-nx" in comment:
                continue
            for moved in re.findall(r"(?:0x[0-9A-F]+|\d{4,5})->(0x[0-9A-F]+|\d{4,5})", comment):
                if re.search(rf"\b{moved}u?\b", code):
                    left.append(f"{path.name}:{number} {moved}")
    assert not left, f"{len(left)}: {left[:12]}"


if __name__ == "__main__":
    tests = [f for n, f in list(globals().items()) if n.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
        except AssertionError as e:
            failed += 1
            print("FAIL", t.__name__, str(e)[:1500])
    print(f"{len(tests) - failed}/{len(tests)} passed")
    sys.exit(bool(failed))
