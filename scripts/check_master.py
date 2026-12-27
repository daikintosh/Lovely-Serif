#!/usr/bin/env python3
"""Compare the actual files inside the UFO across ZIP implementations."""
import argparse
import hashlib
from pathlib import Path
import plistlib
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lovelyserif import config as C
from lovelyserif.checks import validate_names

ARCHIVE = ROOT / "sources" / (C.PS_NAME + ".ufo.zip")
CHECKSUM = ARCHIVE.with_name("master.sha256")


def fingerprint(path=ARCHIVE):
    """Hash each member name and uncompressed content, ignoring ZIP byte encoding."""
    digest = hashlib.sha256()
    prefix = C.PS_NAME + ".ufo/"
    with ZipFile(path) as archive:
        entries = archive.infolist()
        if (len(entries) > 20000 or sum(f.file_size for f in entries) > 256 << 20 or
                any(f.file_size > 8 << 20 or not f.filename.startswith(prefix) or
                    (f.external_attr >> 16) & 0o170000 != 0o100000 for f in entries)):
            raise ValueError("Unexpected master archive structure")
        validate_names(archive.namelist())
        for entry in sorted(entries, key=lambda f: f.filename):
            digest.update(entry.filename.encode("utf-8") + b"\0")
            digest.update(hashlib.sha256(archive.read(entry)).digest())
        info = plistlib.loads(archive.read(prefix + "fontinfo.plist"))
        if (info["versionMajor"], info["versionMinor"], info["postscriptFontName"]) != (
                C.MAJOR, C.MINOR * 100 + C.PATCH, C.PS_NAME):
            raise ValueError("Wrong master version or name")
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="Record a reviewed master")
    args = parser.parse_args()
    data = fingerprint() + "\n"
    if args.write:
        CHECKSUM.write_text(data, encoding="ascii")
    if CHECKSUM.read_text(encoding="ascii") != data:
        raise SystemExit(f"UFO content differs from the reviewed master. Found {data.strip()}")
    print("UFO member digests match", data.strip())


if __name__ == "__main__":
    main()
