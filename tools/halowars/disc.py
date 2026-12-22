"""Checks that an ISO is the Halo Wars disc this port is made for, then extracts it.

    python tools/halowars/disc.py "path/to/Halo Wars.iso" path/to/output
"""
import argparse
import hashlib
import pathlib
import shutil
import struct
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import extract_iso  # noqa: E402

TITLE_ID = 0x4D530808
VERSION = "0.0.0.10"
XEX_SHA256 = "d52ad689ff81a19124a0cb9d7383d53dcad7a49225ee416e53dd8b666b362087"
SPACE_NEEDED = 6 << 30
EXECUTION_INFO = 0x00040006


class WrongDisc(Exception):
    pass


def _title_and_version(data):
    """(title id, version text) from an XEX2 header, or None where the header does not say."""
    try:
        for i in range(min(struct.unpack_from(">I", data, 0x14)[0], 64)):
            key, offset = struct.unpack_from(">II", data, 0x18 + 8 * i)
            if key == EXECUTION_INFO:
                _media, version, _base, title = struct.unpack_from(">IIII", data, offset)
                return title, "%d.%d.%d.%d" % (version >> 28, version >> 24 & 15, version >> 8 & 0xFFFF, version & 255)
    except struct.error:
        pass
    return None


def check_xex(data):
    """Raises WrongDisc unless data is the default.xex this port is made for."""
    needs = "This port needs Halo Wars version %s." % VERSION
    if data[:4] != b"XEX2":
        raise WrongDisc("default.xex is not an Xbox 360 executable. " + needs)
    if hashlib.sha256(data).hexdigest() == XEX_SHA256:
        return
    known = _title_and_version(data)
    if known is None:
        raise WrongDisc("default.xex does not say which game it is. " + needs)
    title, version = known
    if title != TITLE_ID:
        raise WrongDisc("This disc is another game (title ID %08X). %s" % (title, needs))
    if version != VERSION:
        raise WrongDisc("This is Halo Wars version %s. %s" % (version, needs))
    raise WrongDisc("This is Halo Wars %s, but default.xex has been changed or damaged. %s" % (version, needs))


def _read(image, base, entry):
    image.seek(base + entry["sector"] * extract_iso.SECTOR)
    return image.read(entry["size"])


def extract(iso, out):
    """Extracts the disc into out and returns the folder that holds default.xex. Checks the disc first."""
    iso, out = pathlib.Path(iso), pathlib.Path(out)
    with open(iso, "rb") as image:
        base, _ = extract_iso.find_partition(image)
        root = extract_iso.read_volume_descriptor(image, base)
        entries = list(extract_iso.walk(image, base, *root))
        xex = next((e for path, e in entries if path.lower() == "default.xex"), None)
        if xex is None:
            raise WrongDisc("There is no default.xex on this disc.")
        check_xex(_read(image, base, xex))
        existing = next(p for p in (out, *out.absolute().parents) if p.exists())
        free = shutil.disk_usage(existing).free
        if free < SPACE_NEEDED:
            raise OSError("Extracting needs 6 GB, but only %.1f GB is free on that drive." % (free / (1 << 30)))
        for path, entry in entries:
            target = extract_iso._safe_destination(str(out), path)
            if entry["is_dir"]:
                pathlib.Path(target).mkdir(parents=True, exist_ok=True)
            else:
                extract_iso.extract_file(image, base, entry, target)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("iso")
    parser.add_argument("out")
    args = parser.parse_args()
    try:
        folder = extract(args.iso, args.out)
    except (WrongDisc, OSError, extract_iso.ExtractError) as error:
        print("error:", error, file=sys.stderr)
        return 1
    files = [p for p in folder.rglob("*") if p.is_file()]
    print("extracted %d files, %d bytes, into %s" % (len(files), sum(p.stat().st_size for p in files), folder))
    return 0


if __name__ == "__main__":
    sys.exit(main())
