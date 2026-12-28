#!/usr/bin/env python3
"""Build deterministic, allowlisted downloads. Write new digests only with --record."""
from __future__ import annotations

import argparse
from io import BytesIO
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile
import time
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lovelyserif import config as C
from lovelyserif.checks import FILES, sha256, validate_names
from scripts import check_master, make_preview

RELEASE = ROOT / "release"
STEM = "LovelySerif-"
SETS = ("Desktop", "Web", "Source")
OFFLINE = STEM + "Specimen.html"
ASSETS = tuple(STEM + kind + ".zip" for kind in SETS) + (OFFLINE,)
DIGESTS = "SHA256SUMS.txt"
NOTICES = ("LICENSE", "licenses/OFL-NanumMyeongjo.txt", "licenses/OFL-NotoSerifCJK.txt")
EXAMPLES = ("examples/html/index.html", "examples/next/app/layout.js", "examples/next/app/page.js",
            "examples/next/package.json", "examples/next/package-lock.json", "examples/next/prepare.mjs")


def read(path: str) -> bytes:
    item = ROOT / path
    if not item.resolve().is_relative_to(ROOT) or item.is_symlink() or not item.is_file():
        raise ValueError("Missing or unsafe input " + path)
    return item.read_bytes()


def validate_fonts():
    """Reject mixed builds before recording new checksums."""
    counts = []
    for name in FILES:
        with TTFont(BytesIO(read("fonts/" + name)), lazy=True) as font:
            flavor = "woff2" if name.endswith(".woff2") else None
            outlines = "CFF " if name.endswith(".otf") else "glyf"
            if font.flavor != flavor or outlines not in font:
                raise ValueError("Wrong font format for " + name)
            if (font["name"].getDebugName(6) != C.PS_NAME or
                    font["name"].getDebugName(5) != f"Version {C.VERSION_FIXED:.3f}" or
                    abs(font["head"].fontRevision - C.VERSION_FIXED) > 1 / 65536):
                raise ValueError("Wrong font version or name for " + name)
            counts.append(font["maxp"].numGlyphs)
    if not (counts[0] == counts[1] == counts[2] > counts[3] > 0):
        raise ValueError("Inconsistent full and subset glyph counts")


def member(archive, name, data):
    info = ZipInfo(name, time.gmtime(C.BUILD_EPOCH)[:6])
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)


def make_zip(folder: Path, kind: str):
    name = STEM + kind + ".zip"
    destination = folder / name
    contents = {key: read(key) for key in NOTICES}
    contents["README.txt"] = read("release/" + kind + ".txt").replace(b"{{VERSION}}", C.VERSION.encode())
    if kind == "Desktop":
        for font in FILES[:2]:
            contents[font] = read("fonts/" + font)
    elif kind == "Web":
        contents["index.html"] = make_preview.render(web_zip=True).encode()
        for path in (*EXAMPLES, "fonts/lovely-serif.css", *("fonts/" + file for file in FILES[2:])):
            contents[path] = read(path)
        for glyph in make_preview.ARTWORK:
            path = "reports/compare/" + glyph + ".svg"
            contents[path] = read(path)
    elif kind == "Source":
        # Preserve each reviewed GLIF byte for byte. Add the notices outside
        # the .ufo directory so editors can open the extracted package directly.
        if check_master.ARCHIVE.is_symlink():
            raise ValueError("Unsafe master path")
        shutil.copyfile(check_master.ARCHIVE, destination)
        contents["BUILD.md"] = read("docs/BUILD.md")
    else:
        raise ValueError("Unknown package " + kind)
    with ZipFile(destination, "a" if kind == "Source" else "x") as archive:
        for path in sorted(contents):
            member(archive, path, contents[path])
    with ZipFile(destination) as archive:
        validate_names(archive.namelist())
        if any(not stat.S_ISREG(info.external_attr >> 16) for info in archive.infolist()):
            raise ValueError("Only regular files may be distributed")
        bad = archive.testzip()
        if bad is not None:
            raise ValueError(f"{bad} in {name} failed CRC")
        for key, expected in contents.items():
            if archive.read(key) != expected:
                raise ValueError("Unexpected package content " + key)


def sums(folder, names):
    return "".join(f"{sha256(folder / name)}  {name}\n" for name in sorted(names))


def package(out: Path, record=False):
    if out.is_symlink() or out.resolve() in (ROOT, RELEASE, ROOT / "fonts"):
        raise ValueError("Choose a separate output directory")
    out.mkdir(parents=True, exist_ok=True)
    existing = list(out.iterdir())
    if existing and ({p.name for p in existing} != set(ASSETS) | {DIGESTS} or
                     any(p.is_symlink() or not p.is_file() for p in existing)):
        raise ValueError("The output directory must be empty or contain a complete release")
    validate_fonts()
    if check_master.fingerprint() != check_master.CHECKSUM.read_text("ascii").strip():
        raise ValueError("Master does not match the reviewed sources")
    if make_preview.render().encode() != read("preview/index.html"):
        raise ValueError("Regenerate the specimen first")
    with tempfile.TemporaryDirectory(dir=out.parent) as staging:
        folder = Path(staging)
        for kind in SETS:
            make_zip(folder, kind)
        (folder / OFFLINE).write_bytes(make_preview.render(standalone=True).encode())
        digests = sums(folder, ASSETS)
        font_digests = sums(ROOT / "fonts", FILES + ("lovely-serif.css",))
        if record:
            (RELEASE / DIGESTS).write_text(digests, encoding="ascii")
            (ROOT / "fonts" / DIGESTS).write_text(font_digests, encoding="ascii")
        if digests != (RELEASE / DIGESTS).read_text("ascii") or font_digests != (ROOT / "fonts" / DIGESTS).read_text("ascii"):
            raise ValueError("Release checksums differ from the reviewed manifest")
        (folder / DIGESTS).write_text(digests, encoding="ascii")
        for filename in ASSETS + (DIGESTS,):
            os.replace(folder / filename, out / filename)
    return digests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist" / ("v" + C.VERSION))
    parser.add_argument("--record", action="store_true", help="Record the reviewed release digests")
    args = parser.parse_args()
    print(package(args.out, args.record), end="")


if __name__ == "__main__":
    main()
