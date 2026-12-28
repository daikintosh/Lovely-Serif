"""Build reports: glyph status list, coverage check, before/after comparisons."""
from __future__ import annotations

import csv
from html import escape
from pathlib import Path
import json
import os
from collections import Counter
from typing import Dict

from . import coverage as COV
from .render import compare_svg

FEATURED = ["uni6C38", "uni7F8E", "uni6587", "uni5B57", "uni611B", "uni56FD",
            "uni3042", "uni306E", "uni308A", "uni306F", "uni304B", "uni3059",
            "uni30A2", "uni30CE", "uni30EA",
            "uniFB01", "uniFB02", "uniFB03", "uniFB04", "uni304B.vert", "uni3059.vert",
            "m", "n", "a", "e", "g", "B", "R", "k", "y", "ampersand", "two"]


def write_reports(m, status: Dict[str, dict], report_dir: str) -> None:
    os.makedirs(report_dir, exist_ok=True)
    cmp_dir = os.path.join(report_dir, "compare"); os.makedirs(cmp_dir, exist_ok=True)
    # --- glyph status table -------------------------------------------------
    rows = []
    for name in m.order:
        s = status.get(name, {})
        g = m.glyphs[name]
        rows.append(dict(
            glyph=name, unicodes=" ".join(f"U+{c:04X}" for c in g.unicodes), chars="".join(chr(c) for c in g.unicodes if c >= 0x20),
            category=s.get("category", m.category.get(name, "")), source=g.source,
            modified="yes" if s.get("modified") else "no", hand_edit="yes" if s.get("hand_edit") else "no",
            filters="; ".join(s.get("notes", [])), nodes_before=s.get("nodes_before", ""), nodes_after=s.get("nodes_after", "")))
    with open(os.path.join(report_dir, "glyph_status.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    by_cat = Counter(r["category"] for r in rows)
    mod_cat = Counter(r["category"] for r in rows if r["modified"] == "yes")
    hand = [r for r in rows if r["hand_edit"] == "yes"]
    unmod = [r for r in rows if r["modified"] == "no"]
    # --- coverage -------------------------------------------------------------
    cmap = m.cmap
    jis208 = COV.jis_x0208_kanji(); jis213 = COV.jis_kanji()
    cov_lines = [
        "# Coverage", "",
        f"| set | present | total |", "|---|---|---|",
        f"| ASCII (U+0020–007E) | {sum(1 for c in range(0x20,0x7F) if c in cmap)} | 95 |",
        f"| Latin-1 Supplement (U+00AD is a line-break control) | {sum(1 for c in range(0xA0,0x100) if c in cmap)} | 96 |",
        f"| Hiragana (U+3041–3096, 3099–309F) | {sum(1 for c in list(range(0x3041,0x3097))+list(range(0x3099,0x30A0)) if c in cmap)} | 93 (ゑ excluded on purpose) |",
        f"| Katakana (U+30A0–30FF) | {sum(1 for c in range(0x30A0,0x3100) if c in cmap)} | 96 (ヱ ヹ excluded on purpose) |",
        f"| JIS X 0208 kanji (levels 1+2) | {sum(1 for c in jis208 if c in cmap)} | {len(jis208)} |",
        f"| JIS X 0213 plane-1 kanji | {sum(1 for c in jis213 if c in cmap)} | {len(jis213)} |",
        f"| Fullwidth forms (U+FF01–FF5E) | {sum(1 for c in range(0xFF01,0xFF5F) if c in cmap)} | 94 |",
        f"| Halfwidth katakana (U+FF61–FF9F) | {sum(1 for c in range(0xFF61,0xFFA0) if c in cmap)} | 63 |",
        f"| CJK symbols & punctuation (U+3000–303F) | {sum(1 for c in range(0x3000,0x3040) if c in cmap)} | 64 |",
        "", f"Total glyphs: {len(m.order)} · code points mapped: {len(cmap)} · variation sequences: {sum(len(v) for v in m.uvs.values())}",
    ]
    from .config import EXCLUDE_CODEPOINTS
    cov_lines.append("\nDeliberately excluded (fall back to the next font): " + " ".join(f"{chr(c)} U+{c:04X}" for c in sorted(EXCLUDE_CODEPOINTS))
                     + " — present: " + (" ".join(chr(c) for c in EXCLUDE_CODEPOINTS if c in cmap) or "none"))
    for filename, label in (("joyo", "Jōyō"), ("jinmeiyo", "Jinmeiyō")):
        data = Path(__file__).resolve().parents[1] / "data" / (filename + ".txt")
        joyo = data.read_text(encoding="utf-8").strip()
        missing = [ch for ch in joyo if ord(ch) not in cmap]
        cov_lines.append(f"\n{label} kanji list ({len(joyo)}): {len(joyo)-len(missing)} present, missing: {''.join(missing) or 'none'}")
    (Path(report_dir) / "coverage.md").write_text("\n".join(cov_lines) + "\n", encoding="utf-8")
    # --- summary ---------------------------------------------------------------
    lines = ["# Glyph status summary", "",
             f"Total glyphs: {len(rows)}", "",
             "| category | glyphs | outline-modified | unmodified |", "|---|---|---|---|"]
    for cat, n in sorted(by_cat.items()):
        lines.append(f"| {cat} | {n} | {mod_cat.get(cat,0)} | {n-mod_cat.get(cat,0)} |")
    lines += ["", f"Hand-edited glyphs ({len(hand)}): " + ", ".join(f"{r['glyph']}({r['chars']})" for r in hand), "",
              f"Unmodified glyphs ({len(unmod)}): kept exactly as in the upstream font (empty glyphs, box drawing, geometric symbols, "
              "arrows, math, enclosed symbols, etc.). Full list in glyph_status.csv (column `modified`).", "",
              "Filters legend: soften_corners(n) = n corners filleted · smooth_joins(n) = n tangent breaks smoothed · "
              "remove_overlaps = contours unioned (Nanum TrueType sources) · hand_edit = per-glyph edit from lovelyserif/edits.py"]
    (Path(report_dir) / "glyph_status.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    summary = {"by_category": by_cat, "modified_by_category": mod_cat,
               "hand_edited": [r["glyph"] for r in hand], "total": len(rows)}
    (Path(report_dir) / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # --- before/after SVGs --------------------------------------------------------
    index = ["<!doctype html><meta charset='utf-8'><title>Lovely Serif — before / after</title>",
             "<meta name='viewport' content='width=device-width, initial-scale=1'>",
             "<style>body{font:16px/1.6 system-ui;background:#f8f5ee;color:#26241f;max-width:980px;margin:4vw auto;padding:0 16px}"
             "h1{font-weight:400}figure{margin:40px 0}img{width:100%}figcaption{color:#555;font-size:13px;overflow-wrap:anywhere}</style>",
             "<h1>Lovely Serif · 輪郭比較</h1>",
             "<p>左から、組み立て直後の輪郭、仕上がり、重ね合わせ。</p>"
             "<p>Assembled outlines before shaping, final forms and overlays. Ligatures already use the new Latin components in the first column.</p>"]
    for name in FEATURED:
        if name not in m.glyphs or name not in m.originals:
            continue
        b = m.originals[name]; a = m.glyphs[name]
        svg = compare_svg(b, a, size=300, title=f"{name} {''.join(chr(c) for c in a.unicodes)} · {' '.join(a.notes)}")
        (Path(cmp_dir) / f"{name}.svg").write_text(svg, encoding="utf-8")
        title = escape(f"{name} {''.join(chr(c) for c in a.unicodes)} — {' · '.join(a.notes)}")
        index.append(f"<figure><img src='compare/{name}.svg' alt='{name}'><figcaption>{title}</figcaption></figure>")
    (Path(report_dir) / "compare.html").write_text("\n".join(index) + "\n", encoding="utf-8")
