"""Lists the guest functions the app hooks or replaces, and those that are not a function of this game.

    python tools/halowars/hook_addresses.py [--src app/src] [--gen app/generated] [--build app/out/pc]

A hook at another game's address either does not link or replaces an unrelated function. Exit 1 if there is any.
Of the #if lines only `#if 0` and the switches in OFF, which no build of this port sets, are evaluated. With --build,
.cpp files that build does not compile are left out.
"""
import argparse
import collections
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
HOOK = re.compile(r'^\s*(?:extern\s+"C"\s+)?(?:REX_HOOK(?:_RAW)?|BANJO_RENUT_HOOK(?:_RAW)?(?:_SHARED)?|REX_FUNC)'
                  r'\(\s*sub_([0-9A-Fa-f]{8})\b[^)]*\)\s*(;?)')
OFF = {"0", "KATAMARI_BANJO_ADDRESS_HOOKS"}
SUFFIXES = {".cpp", ".h", ".inc"}


def without_comments(text):
    """The text with comments blanked and every line kept."""
    return re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"',
                  lambda m: m[0] if m[0][0] == '"' else "\n" * m[0].count("\n"), text, flags=re.S)


def active_hooks(src, built=None):
    """{address: ["file:line", ...]} of every hook under the folder src; built: the .cpp files to read, None for all."""
    found = collections.defaultdict(list)
    for path in sorted(src.rglob("*")):
        if path.suffix not in SUFFIXES:
            continue
        name = path.relative_to(src).as_posix()
        if built is not None and path.suffix == ".cpp" and name not in built:
            continue
        off = []  # one entry per open #if: True where its lines are left out
        for number, line in enumerate(without_comments(path.read_text(encoding="utf-8", errors="replace")).split("\n"), 1):
            directive = re.match(r"\s*#\s*(ifdef|ifndef|if|elif|else|endif)\b\s*(.*)", line)
            if directive:
                word, condition = directive[1], directive[2].strip()
                if word.startswith("if"):
                    off.append(word == "if" and condition in OFF)
                elif word == "endif" and off:
                    off.pop()
                elif off:
                    off[-1] = False
                continue
            hook = None if any(off) else HOOK.match(line)
            if hook and not ("REX_FUNC" in hook[0] and hook[2]):
                found[int(hook[1], 16)].append(f"{name}:{number}")
    return dict(found)


def misplaced(hooks, starts):
    return [f"{address:08X} is not a function of this game: {', '.join(places)}"
            for address, places in sorted(hooks.items()) if address not in starts]


def function_starts(gen):
    text = (gen / "renut_funcs.h").read_text(encoding="utf-8")
    return {int(a, 16) for a in re.findall(r"sub_([0-9A-F]{8})", text)}


def built_files(build):
    """The app's .cpp files, as paths under src, that the ninja build in this folder compiles."""
    text = (build / "build.ninja").read_text(encoding="utf-8", errors="replace")
    return {m.replace("\\", "/") for m in re.findall(r"^build \S*?\.dir/src/(\S+?\.cpp)\.obj?:", text, re.M)}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--src", type=pathlib.Path, default=ROOT / "app" / "src")
    parser.add_argument("--gen", type=pathlib.Path, default=ROOT / "app" / "generated")
    parser.add_argument("--build", type=pathlib.Path)
    args = parser.parse_args()
    hooks = active_hooks(args.src, built_files(args.build) if args.build else None)
    problems = misplaced(hooks, function_starts(args.gen))
    for message in problems:
        print(message)
    print(f"{len(hooks)} hooked addresses, {len(problems)} misplaced")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
