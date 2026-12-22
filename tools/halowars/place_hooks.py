"""Puts the renderer's Direct3D hooks at this game's addresses.

    python tools/halowars/place_hooks.py [--check]

Every hook line of app/src/renut_engine/gpu/d3d/hooks names its function in the first comment after it. d3d_map.json
says where that function is in Halo Wars, or that the game does not have it (address null), or that the game's original
stays in use ("original": why): both of these become the _UNHOOKED_ form, which compiles and binds nothing. The _SHARED form, which only
the kit's first game calls, becomes the plain one. Raw hooks, whose body follows the macro, are placed by hand;
--check compares those too when the line names its function. Running it twice changes nothing.
"""
import json
import pathlib
import re
import sys

HOOKS = "app/src/renut_engine/gpu/d3d/hooks"
LINE = re.compile(r"^BANJO_RENUT_(UNHOOKED_)?HOOK(_RAW)?(_SHARED)?\(sub_(\w+)(, [\w<>]+)?\)(;| \{)\s*// "
                  r"((?:D3D|Direct3D|XG)\w+)\b")


def place(line, where):
    """The hook line for this game; the line itself when it is not one, or names no function of the map."""
    m = LINE.match(line)
    if not m or m[7] not in where:
        return line
    entry = where[m[7]]
    address = entry["address"]
    bound = address and "original" not in entry
    return (f"BANJO_RENUT_{'' if bound else 'UNHOOKED_'}HOOK{m[2] or ''}"
            f"(sub_{address[2:] if address else m[4]}{m[5] or ''}){m[6]}  // {m[7]}  // halowars-nx: {entry.get('original') or entry['evidence']}")


def disagreements(root, where):
    """"file:line name" of every hook line that place() would change, and of every one the map does not know."""
    found = []
    for path in sorted((pathlib.Path(root) / HOOKS).glob("*.cpp")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            m = LINE.match(line)
            if m and (m[7] not in where or place(line, where) != line):
                found.append(f"{path.name}:{number} {m[7]}")
    return found


def main():
    root = pathlib.Path(__file__).resolve().parents[2]
    where = json.loads((root / "tools" / "halowars" / "d3d_map.json").read_text(encoding="ascii"))
    if "--check" not in sys.argv[1:]:
        for path in sorted((root / HOOKS).glob("*.cpp")):
            text = path.read_bytes().decode("utf-8")
            end = "\r\n" if "\r\n" in text else "\n"
            placed = end.join(place(line, where) for line in text.split(end))
            if placed != text:
                path.write_bytes(placed.encode("utf-8"))
    wrong = disagreements(root, where)
    print("\n".join(wrong + [f"{len(wrong)} hook lines disagree with d3d_map.json"]))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())