"""Refuses to commit anything that comes from the game. Whoever uses this port supplies their own ISO.

    python tools/halowars/repo_guard.py --staged    check what is staged (the pre-commit hook runs this)
    python tools/halowars/repo_guard.py --all       check every tracked file

Files are refused by folder, by type, by their first bytes (so a renamed game file is caught) and by size.
"""
import argparse
import subprocess
import sys

SIZE_LIMIT = 5 << 20
PRIVATE_FOLDERS = ("assets/", "app/assets/", "app/generated/", "app/out/", "out/", "game/")
ALLOWED_IN_PRIVATE = {"app/generated/rexglue.cmake"}
GAME_TYPES = (
    ".iso", ".xex", ".xexp", ".era", ".bik", ".pck", ".bnk", ".xma",              # from the disc
    ".nro", ".nso", ".nacp", ".elf",                                             # built from translated code
    ".dksh", ".ucode", ".mesp", ".mesp.idx", ".xsh", ".xpso", ".lz4b", ".hevc",  # made from game data
)
IMAGE_TYPES = (".png", ".jpg", ".jpeg", ".ico", ".bmp", ".webp", ".gif", ".tga", ".dds")
ALLOWED_IMAGES = {"app/icon/app.ico", "tools/switch/icon/halowars_icon.jpg"}  # our own artwork, listed one by one
SIGNATURES = (
    (b"XEX", "an Xbox 360 executable"),
    (b"BIK", "a Bink movie"),
    (b"KB2", "a Bink 2 movie"),
    (b"AKPK", "a Wwise sound package"),
    (b"BKHD", "a Wwise sound bank"),
    (b"\x10\x2a\x11", "an Xbox 360 shader"),
    (b"DKSH", "a compiled Switch shader"),
    (b"MZ", "a Windows program or a memory image of the game"),
    (b"\x7fELF", "a built program"),
)


def _reason(path, read_head):
    name = path.replace("\\", "/").lower()
    if name.startswith(PRIVATE_FOLDERS) and name not in ALLOWED_IN_PRIVATE:
        return "this folder holds files made from the game"
    if name.endswith(GAME_TYPES):
        return "this file type is game data or made from it"
    if "/thirdparty/" in name:
        return None
    if name.endswith(IMAGE_TYPES) and name not in ALLOWED_IMAGES:
        return "images can hold game art; list our own in ALLOWED_IMAGES"
    data = read_head(path)
    for magic, what in SIGNATURES:
        if data.startswith(magic):
            return "its contents are " + what
    if len(data) > SIZE_LIMIT:
        return "it is larger than %d MB" % (SIZE_LIMIT >> 20)
    return None


def violations(paths, read_head):
    """One message for each path that must not be committed. read_head(path) returns at least SIZE_LIMIT + 1 bytes
    of a file, or all of a smaller one."""
    found = []
    for path in paths:
        reason = _reason(path, read_head)
        if reason:
            found.append("%s: %s" % (path, reason))
    return found


class _Index:
    """Reads files as git has them staged, through one git process."""

    def __enter__(self):
        self.git = subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        return self

    def __exit__(self, *_):
        self.git.stdin.close()
        self.git.wait()

    def read(self, path):
        self.git.stdin.write(b":" + path.encode("utf-8", "surrogateescape") + b"\n")
        self.git.stdin.flush()
        header = self.git.stdout.readline().split()
        if len(header) != 3 or header[1] != b"blob":
            if len(header) == 3 and header[1] == b"commit":
                self.git.stdout.read(int(header[2]) + 1)
            raise RuntimeError("cannot read the staged file " + path)
        return self.git.stdout.read(int(header[2]) + 1)[:-1]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--staged", action="store_true")
    which.add_argument("--all", action="store_true")
    args = parser.parse_args()
    command = ["git", "ls-files", "-z"] if args.all else \
        ["git", "diff", "--cached", "--name-only", "--no-renames", "--diff-filter=ACMT", "-z"]
    listed = subprocess.run(command, check=True, stdout=subprocess.PIPE).stdout
    paths = [p.decode("utf-8", "surrogateescape") for p in listed.split(b"\0") if p]
    with _Index() as index:
        found = violations(paths, index.read)
    for message in found:
        print("refused:", message, file=sys.stderr)
    if found:
        print("%d file(s) refused. Nothing from the game goes in this repo." % len(found), file=sys.stderr)
        return 1
    print("repo guard: %d file(s) checked, none from the game" % len(paths))
    return 0


if __name__ == "__main__":
    sys.exit(main())
