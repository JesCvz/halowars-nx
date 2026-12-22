"""Collects the game's shader containers, from your own copy, for the renderer's shader translator.

    python tools/halowars/shaders.py [--image out/renut_image.bin] [--captured app/out/pc/shader_capture ...]
                                     [--out out/renut_shader_dump]

The program image holds some of them. The rest are in the game's packed archives; the renderer saves each of those to
its shader_capture folder the first time the game creates it, and this adds them. Each shader is kept once, named by its
content. They are the game's: the output may not be a folder that git tracks.
"""
import argparse
import pathlib
import struct
import sys

import xxhash

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from renut_shader_dump import find_shader_headers  # noqa: E402


class ShaderError(Exception):
    pass


def file_name(data):
    kind = "vs" if data[3] & 1 else "ps"
    return f"{kind}_{xxhash.xxh3_64_hexdigest(data)}.bin"


def check_output(out):
    out = out.resolve()
    if out.is_relative_to(ROOT) and not (out.is_relative_to(ROOT / "out") or out.is_relative_to(ROOT / "app" / "out")):
        raise ShaderError(f"{out} is inside the repo: the game's shaders may only go to its out folder or outside it")


def containers(image):
    for at in find_shader_headers(image):
        virtual, physical = struct.unpack_from(">II", image, at + 4)
        data = image[at:at + virtual + physical]
        if len(data) == virtual + physical:
            yield data


def captured_container(path):
    data = path.read_bytes()
    if len(data) < 0x24 or find_shader_headers(data)[:1] != [0]:
        raise ShaderError(f"{path.name} is not a shader container")
    if len(data) != sum(struct.unpack_from(">II", data, 4)):
        raise ShaderError(f"{path.name} is cut off or has something after its end")
    return data


def collect(image, captured, out):
    """Writes every distinct shader to out; returns how many files out then holds."""
    check_output(out)
    found = list(containers(image))
    for folder in captured:
        if folder.is_dir():
            found += [captured_container(p) for p in sorted(folder.glob("*.bin"))]
    out.mkdir(parents=True, exist_ok=True)
    for data in found:
        path = out / file_name(data)
        if not path.exists():
            path.write_bytes(data)
    return len(list(out.glob("*.bin")))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--image", type=pathlib.Path, default=ROOT / "out" / "renut_image.bin")
    parser.add_argument("--captured", type=pathlib.Path, nargs="*", default=[ROOT / "app" / "out" / "pc" / "shader_capture"])
    parser.add_argument("--out", type=pathlib.Path, default=ROOT / "out" / "renut_shader_dump")
    args = parser.parse_args()
    try:
        before = len(list(args.out.glob("*.bin"))) if args.out.is_dir() else 0
        count = collect(args.image.read_bytes(), args.captured, args.out)
    except (ShaderError, OSError) as error:
        print(f"shaders: {error}")
        return 1
    print(f"shaders: {count} in {args.out}, {count - before} of them new")
    return 0


if __name__ == "__main__":
    sys.exit(main())
