#!/usr/bin/env python3
"""Outline QA over the whole font → reports/qa.md (+ reports/qa/*.svg for flagged glyphs).

    python scripts/qa.py            # full font (~2 min)
    python scripts/qa.py --text 永あm   # only these characters
"""
import argparse, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from pathlib import Path
from fontTools.ttLib import TTFont
from lovelyserif import build as B, coverage as COV, sources
from lovelyserif.qa import analyze
from lovelyserif.render import compare_svg


STRUCTURAL = ("pathops_fail", "emptied", "self_intersect", "direction", "degenerate")


def has_defects(flagged):
    return any(set(checks).intersection(STRUCTURAL) for checks in flagged.values())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", default=None)
    ap.add_argument("--upstream", default=os.path.join(ROOT, "sources", "upstream"))
    ap.add_argument("--out", help="Defaults to reports, or tmp/qa-sample for --text")
    ap.add_argument("--max-svg", type=int, default=70)
    a = ap.parse_args()
    if a.max_svg < 0:
        ap.error("--max-svg must be non-negative")
    if not a.out:
        a.out = os.path.join(ROOT, "tmp/qa-sample" if a.text else "reports")
    if not sources.verify(a.upstream, ["NanumMyeongjo-Regular.ttf", "NotoSerifJP-Regular.otf"]):
        raise SystemExit("Missing or unverified upstream fonts")
    cps = {ord(c) for c in a.text} | set(range(0x20, 0x7F)) | set(range(0xFB00, 0xFB05)) if a.text else COV.target_set()
    noto = B.subset_noto(os.path.join(a.upstream, "NotoSerifJP-Regular.otf"), cps)
    nanum = TTFont(os.path.join(a.upstream, "NanumMyeongjo-Regular.ttf"))
    ng = B.extract_nanum(nanum, COV.latin_set())
    m = B.assemble(noto, nanum, ng)
    status = B.design_pass(m)
    flagged = {}
    for name in m.order:
        before = m.originals.get(name); after = m.glyphs[name]
        if before is None:
            continue
        iss = analyze(name, before, after, bool(status.get(name, {}).get("hand_edit")))
        if iss:
            flagged[name] = iss
    kinds = {}
    for n, iss in flagged.items():
        for k in iss:
            kinds.setdefault(k, []).append(n)
    qa_dir = Path(a.out) / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)
    if qa_dir.is_symlink():
        raise SystemExit("Unexpected symlink for QA output")
    glyph_ids = {name: i for i, name in enumerate(m.order)}
    manifest = {}
    lines = ["# Outline QA", "", f"Glyphs checked: {len(m.order)} · flagged: {len(flagged)}", "",
             "| check | glyphs |", "|---|---|"]
    for k in ["pathops_fail", "emptied", "self_intersect", "direction", "degenerate", "xor", "area", "bbox"]:
        lines.append(f"| {k} | {len(kinds.get(k, []))} |")
    lines.append("")
    structural = STRUCTURAL
    order = sorted(flagged, key=lambda n: (not any(k in flagged[n] for k in structural), -float(flagged[n].get("xor", 0))))
    (Path(a.out) / "qa.json").write_text(json.dumps(flagged, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    for i, n in enumerate(order[:max(400, a.max_svg)]):
        g = m.glyphs[n]
        label = f"`{n}` {''.join(chr(c) for c in g.unicodes)}"
        if i < a.max_svg:
            filename = f"gid{glyph_ids[n]:05d}.svg"
            manifest[filename] = n
            label = f"[{label}](qa/{filename})"
            svg = compare_svg(m.originals[n], g, size=220, title=f"{n} {json.dumps(flagged[n])}")
            (qa_dir / filename).write_text(svg, encoding="utf-8")
        lines.append(f"- {label} — {json.dumps(flagged[n])}")
    for image in qa_dir.glob("gid[0-9][0-9][0-9][0-9][0-9].svg"):
        if image.name not in manifest:
            image.unlink()
    (qa_dir / "index.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (Path(a.out) / "qa.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:12]))
    print(f"top: {order[:30]}")
    if has_defects(flagged):
        raise SystemExit("Structural errors in outline QA")


if __name__ == "__main__":
    main()
