#!/usr/bin/env python3
"""Build the local specimen; --standalone embeds all art, fonts and notices."""
import argparse
import base64
import hashlib
from html import escape
import json
from pathlib import Path
import re
import sys
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lovelyserif import config as C

ARTWORK = ("uni6C38", "uni7F8E", "uni304B", "uni3059", "m", "a")


def inline(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def csp_hash(text):
    return base64.b64encode(hashlib.sha256(text.encode()).digest()).decode()


def render(standalone=False, web_zip=False):
    source = ROOT / "fonts" / f"{C.PS_NAME}.woff2"
    std = ROOT / "fonts" / f"{C.PS_NAME}-std.woff2"
    with TTFont(source) as full, TTFont(std) as small:
        cmap, slim = sorted(full.getBestCmap()), sorted(small.getBestCmap())
        n = len(full.getGlyphOrder())
    text = (ROOT / "preview/template.html").read_text(encoding="utf-8")
    prefix = "" if web_zip else "../"
    url = C.PROJECT_URL + "/releases/download/v" + C.VERSION
    data = dict(
        VERSION=C.VERSION, PROJECT=C.PROJECT_URL, RELEASE=url,
        N_GLYPHS=f"{n:,}", N_CODEPOINTS=f"{len(cmap):,}", N_STD=f"{len(slim):,}",
        FULL_SIZE=f"{source.stat().st_size/1e6:.2f}", STD_SIZE=f"{std.stat().st_size/1e6:.2f}",
        HIRAGANA="".join(chr(c) for c in cmap if 0x3041 <= c <= 0x3096),
        KATAKANA="".join(chr(c) for c in cmap if 0x30A1 <= c <= 0x30FA),
        KANJI_WALL="".join(chr(c) for c in cmap if 0x4E00 <= c <= 0x9FFF)[::23],
        FONT_SRC="data:" if standalone else "'self'",
        IMG_SRC="data:" if standalone else "'self' data:",  # Transparent favicon uses data:.
        SELECT_HASH=csp_hash("text-overflow:inherit"),  # Native WebKit <select> shadow style.
        FONT_URL=inline(source, "font/woff2") if standalone else prefix+"fonts/"+source.name,
        STD_URL=inline(std, "font/woff2") if standalone else prefix+"fonts/"+std.name,
        CMAP=json.dumps([cmap, slim], separators=(",", ":")),
        LICENSE=escape("\n\n".join("\n".join(line.rstrip() for line in f.read_text(encoding="utf-8").splitlines()) for f in (
            ROOT / "LICENSE", *sorted((ROOT / "licenses").glob("OFL-*.txt"))))),
    )
    for name in ARTWORK:
        art = ROOT / "reports" / "compare" / (name + ".svg")
        data["ART_"+name] = inline(art, "image/svg+xml") if standalone else prefix+"reports/compare/"+art.name
    for key, value in data.items():
        text = text.replace("{{"+key+"}}", str(value))
    # Hash the final blocks, including the font URLs specific to this edition.
    for tag in ("style", "script"):
        block, = re.findall(rf"<{tag}>(.*?)</{tag}>", text, re.S)
        text = text.replace("{{" + tag.upper() + "_HASH}}", csp_hash(block))
    if re.search(r"\{\{[A-Za-z0-9_]+\}\}", text):
        raise ValueError("Unexpanded template placeholder")
    return text


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--standalone", action="store_true")
    opts = ap.parse_args()
    dest = opts.out or ROOT / ("tmp/LovelySerif-Specimen.html" if opts.standalone else "preview/index.html")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(render(opts.standalone), encoding="utf-8")
    print("wrote", dest)
