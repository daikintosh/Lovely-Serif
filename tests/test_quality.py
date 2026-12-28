"""Contract tests for fonts, source data and the offline release checks."""
import base64
import hashlib
import io
import json
from pathlib import Path
import plistlib
import re
import tempfile
import unittest
from unittest.mock import patch
import unicodedata
from zipfile import ZipFile

import freetype
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
import uharfbuzz as hb

from lovelyserif import config as C, coverage, sources
from lovelyserif.checks import FILES, ROOT, bakery_counts, check_bakery_warnings, checklist, sha256, validate_names
from lovelyserif.ligatures import LIGATURES
from scripts import check_master, make_preview, qa


CONTACT_LETTERS = "NÑŃŇUÙÚÛÜŨŪŬVĨWÎìＷŊ]\\"


def ink_mask(face, gid):
    """Unhinted ink at a shared baseline. Return the top, left and half-coverage mask."""
    face.load_glyph(gid, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
    slot = face.glyph
    bitmap = slot.bitmap
    mask = np.array(bitmap.buffer, dtype=np.uint8).reshape(bitmap.rows, bitmap.pitch)
    return -slot.bitmap_top, slot.bitmap_left, mask[:, :bitmap.width] > 127


def touches(first, second, advance):
    y, x, a = first
    v, u, b = second
    u += advance
    top, left = max(y, v), max(x, u)
    bottom, right = min(y + a.shape[0], v + b.shape[0]), min(x + a.shape[1], u + b.shape[1])
    if top >= bottom or left >= right:
        return False
    return np.any(a[top-y:bottom-y, left-x:right-x] & b[top-v:bottom-v, left-u:right-u])


class ReleaseFonts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fonts = {}
        for name in FILES:
            font = TTFont(ROOT / "fonts" / name, recalcTimestamp=False)
            cls.addClassCleanup(font.close)
            cls.fonts[name] = font

    def test_metadata(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                names = font["name"]
                for nid, value in {0: C.COPYRIGHT, 1: C.FAMILY, 2: "Regular",
                                   4: "Lovely Serif Regular", 5: f"Version {C.VERSION_FIXED:.3f}",
                                   6: C.PS_NAME, 11: C.PROJECT_URL, 12: C.PROJECT_URL,
                                   13: C.LICENSE_TEXT, 14: C.LICENSE_URL}.items():
                    self.assertEqual(names.getDebugName(nid), value)
                self.assertEqual(names.getName(1, 3, 1, 0x411).toUnicode(), C.FAMILY_JA)
                self.assertEqual(font["head"].modified, C.BUILD_EPOCH + 2082844800)
                self.assertAlmostEqual(font["head"].fontRevision, C.VERSION_FIXED, places=4)
                self.assertEqual((font["OS/2"].fsType, font["OS/2"].usWeightClass), (0, 400))
        top = self.fonts[FILES[0]]["CFF "].cff.topDictIndex[0]
        self.assertEqual(top.Notice, C.COPYRIGHT)
        self.assertEqual(self.fonts[FILES[1]]["post"].formatType, 2.0)

    def test_coverage(self):
        joyo, family = (checklist(n) for n in ("joyo", "jinmeiyo"))
        self.assertEqual((len(set(joyo)), len(set(family))), (2136, 863))
        latin = "TōkyōŌsakaĀāĪīŪūĒēŒœÀéüñç↗−©€→“”"
        for file, f in self.fonts.items():
            with self.subTest(font=file):
                codes = set(f.getBestCmap())
                self.assertEqual(len(codes), 3751 if "-std" in file else 10134)
                self.assertEqual(len(f.getGlyphOrder()), 4169 if "-std" in file else 10374)
                self.assertFalse(C.EXCLUDE_CODEPOINTS & codes)
                self.assertTrue(set(range(32, 127)) | set(LIGATURES) | set(map(ord, latin + joyo + "叱剥頬填")) <= codes)
                self.assertFalse(any(t.format == 14 for t in f["cmap"].tables))
                if "-std" not in file:
                    self.assertTrue(set(map(ord, family)) | coverage.jis_kanji() | coverage.jis_x0208_kanji() <= codes)
                    self.assertEqual(set(self.fonts[FILES[0]].getBestCmap()), codes)
                else:
                    self.assertTrue(codes < set(self.fonts[FILES[0]].getBestCmap()))
                    self.assertEqual(len(codes & set(map(ord, family))), 566)

    def test_layout_and_component_carets(self):
        for file, f in self.fonts.items():
            with self.subTest(font=file):
                gdef = f["GDEF"].table
                classes = gdef.GlyphClassDef.classDefs
                carets = gdef.LigCaretList
                cm = f.getBestCmap()
                for cp, name in cm.items():
                    if unicodedata.category(chr(cp)) == "Mn":
                        self.assertEqual(f["hmtx"][name][0], 0)
                        self.assertEqual(classes.get(name), 3)
                for cp, text in LIGATURES.items():
                    name = cm[cp]
                    self.assertEqual(classes[name], 2)
                    record = carets.LigGlyph[carets.Coverage.glyphs.index(name)]
                    stops = [v.Coordinate for v in record.CaretValue]
                    self.assertEqual(len(stops), len(text) - 1)
                    self.assertEqual(stops, sorted(set(stops)))
                    self.assertTrue(0 < stops[0] <= stops[-1] < f["hmtx"][name][0])
                self.assertEqual(len({f["hmtx"][cm[ord(ch)]][0] for ch in "0123456789"}), 1)

    def test_bilingual_shaping(self):
        for file, f in self.fonts.items():
            with self.subTest(font=file):
                data = io.BytesIO()
                original = f.flavor
                try:
                    f.flavor = None
                    f.save(data)
                finally:
                    f.flavor = original
                face = hb.Font(hb.Face(data.getvalue()))

                def shape(text, vertical=False, **features):
                    buf = hb.Buffer()
                    buf.add_str(text)
                    buf.guess_segment_properties()
                    if vertical:
                        buf.direction = "ttb"
                    hb.shape(face, buf, features)
                    return [(i.codepoint, p.x_advance, p.y_advance) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]

                for cp, text in LIGATURES.items():
                    joined = shape(text, liga=True)
                    split = shape(text, liga=False)
                    self.assertEqual(len(joined), 1)
                    self.assertEqual(len(split), len(text))
                    self.assertEqual(joined, shape(chr(cp)))
                    self.assertEqual(joined[0][1] - sum(pos[1] for pos in split), 10 if text.endswith("l") else 0)
                self.assertEqual(sum(p[1] for p in shape("office")), sum(p[1] for p in shape("office", liga=False)))
                ft = freetype.Face.from_bytes(data.getvalue())
                ft.set_pixel_sizes(0, 500)
                masks = {}

                def ink(gid):
                    if gid not in masks:
                        masks[gid] = ink_mask(ft, gid)
                    return masks[gid]

                for ch in CONTACT_LETTERS:
                    with self.subTest(letter=ch):
                        joined = shape("ff" + ch, liga=True)
                        split = shape("ff" + ch, liga=False)
                        self.assertEqual(len(joined), 2)
                        self.assertEqual(len(split), 3)
                        for pair in [joined, split[1:]]:
                            first, second = pair
                            advance = round(first[1] * 500 / ft.units_per_EM)
                            self.assertFalse(touches(ink(first[0]), ink(second[0]), advance))
                        self.assertGreater(joined[0][1], shape("ff", liga=True)[0][1])
                        self.assertGreater(split[1][1], shape("f")[0][1])
                        self.assertEqual(sum(p[1] for p in joined), sum(p[1] for p in split))
                        self.assertEqual(joined, shape("ff" + unicodedata.normalize("NFD", ch), liga=True))
                for ch in "あのりはかす「」、。ー":
                    v = shape(ch, vertical=True)
                    self.assertNotEqual(shape(ch)[0][0], v[0][0])
                    self.assertNotEqual(v[0][0], 0)
                    self.assertEqual(v[0][2], -1000)
                for ch in "がぱづパヴ":
                    for vert in [True, False]:
                        self.assertEqual(shape(ch, vert), shape(unicodedata.normalize("NFD", ch), vert))
                for ch in "きゃっぷパーティーシツソン鬱響識𠮟剝頰塡TōkyōŌsaka":
                    self.assertNotEqual(shape(ch)[0][0], 0, ch)
                self.assertNotIn(0x00AD, f.getBestCmap())
                self.assertEqual(shape("-"), shape("‑"))  # U+002D and U+2011
                self.assertNotEqual(shape("‐")[0][0], 0)  # U+2010
                self.assertEqual(sum(p[1] for p in shape("type\u00adsetting")),
                                 sum(p[1] for p in shape("typesetting")))
                operators = "+¬=<>−"
                self.assertEqual([p[1] for p in shape(operators + "±×÷")], [1000] * 9)
                self.assertEqual([p[1] for p in shape(operators, palt=True)], [645, 645, 645, 554, 554, 580])
                glyphs = f.getGlyphSet()
                for char in operators:
                    pen = BoundsPen(glyphs)
                    glyphs[f.getBestCmap()[ord(char)]].draw(pen)
                    self.assertAlmostEqual((pen.bounds[0] + pen.bounds[2]) / 2, 500, delta=1.5)
                self.assertLess(shape("AV")[0][1], shape("AV", kern=False)[0][1])
                self.assertLess(shape("「", palt=True)[0][1], 1000)
                self.assertLess(abs(shape("「", True, vpal=True)[0][2]), 1000)

    def test_editable_master(self):
        self.assertEqual(check_master.fingerprint(), check_master.CHECKSUM.read_text().strip())
        prefix = C.PS_NAME + ".ufo/"
        with ZipFile(check_master.ARCHIVE) as z:
            order = plistlib.loads(z.read(prefix + "lib.plist"))["public.glyphOrder"]
            contents = plistlib.loads(z.read(prefix + "glyphs/contents.plist"))
            self.assertEqual(order, self.fonts[FILES[0]].getGlyphOrder())
            self.assertEqual(set(contents), set(order))
            self.assertEqual({prefix + "glyphs/" + filename for filename in contents.values()},
                             {f for f in z.namelist() if f.endswith(".glif")})
            self.assertEqual(len(contents), len(set(contents.values())))

    def test_release_evidence(self):
        reports = ROOT / "reports"
        status = json.loads((reports / "summary.json").read_text())
        self.assertEqual(status["total"], 10374)
        for ch in "あのりはかす":
            self.assertIn(f"uni{ord(ch):04X}", status["hand_edited"])
            self.assertIn(f"uni{ord(ch):04X}.vert", status["hand_edited"])
        flagged = json.loads((reports / "qa.json").read_text())
        self.assertFalse(qa.has_defects(flagged))
        report = (reports / "verification.md").read_text()
        self.assertIn("all checks passed", report)
        self.assertNotIn("❌", report)
        for filename in FILES:
            self.assertIn(sha256(ROOT / "fonts" / filename), report)
        output = (reports / "fontbakery-universal.txt").read_text()
        counts = bakery_counts(output, 0)
        check_bakery_warnings(output, counts)
        self.assertLessEqual(counts["WARN"], 3)
        self.assertGreaterEqual(counts["PASS"], 82)


class Safeguards(unittest.TestCase):
    def test_unknown_warnings_block_even_if_the_total_stays_constant(self):
        output = " >> file_size\n    Result: WARN\n"
        check_bakery_warnings(output, {"WARN": 1})
        for changed in ("", output * 2, output.replace("file_size", "soft_hyphen")):
            with self.assertRaises(ValueError):
                check_bakery_warnings(changed, {"WARN": 1})

    def test_missing_or_failed_checks_block(self):
        log = "ERROR: 0\nFAIL: 0\nWARN: 6\nINFO: 3\nSKIP: 38\nPASS: 79\n"
        self.assertEqual(bakery_counts(log, 0)["PASS"], 79)
        for data, code in [(log, 1), ("FATAL: 1\n" + log, 0), ("", 0), (log + "PASS: 80\n", 0), (log[:-4], 0),
                           (log.replace("79", "0"), 0), (log.replace("ERROR: 0", "ERROR: 1"), 0),
                           (log.replace("FAIL: 0", "FAIL: 2"), 0)]:
            with self.assertRaises(ValueError):
                bakery_counts(data, code)
        for defect in qa.STRUCTURAL:
            self.assertTrue(qa.has_defects({"a": {defect: True}}))
        self.assertFalse(qa.has_defects({"a": {"xor": .13}}))

    def test_detect_unsafe_archives(self):
        for files in [["a", "A"], ["é", "e\u0301"], ["../dir"], ["a/./b"], ["a/../x"], ["a//x"],
                      ["/a"], ["\\a"], ["C:/x"], ["x. "], ["x."]]:
            with self.assertRaises(ValueError):
                validate_names(files)

    def test_only_download_directly_from_pinned_urls(self):
        url = sources.SOURCES[sources.REGULAR[0]]["url"]
        with patch.object(sources.urllib.request, "build_opener") as factory:
            for invalid in [url.replace("https:", "http:"), url.replace(".com/", ".com.invalid/"),
                            "https://raw.githubusercontent.com/google/fonts/main/file.ttf"]:
                with self.assertRaises(ValueError):
                    sources._download(invalid)
            factory.assert_not_called()
            sources._download(url)
            factory.return_value.open.assert_called_once_with(url, timeout=60)
            handler, = factory.call_args.args
            self.assertIsInstance(handler, sources.urllib.request.HTTPRedirectHandler)
            stream = io.BytesIO()
            with self.assertRaisesRegex(ValueError, "redirect"):
                handler.redirect_request(None, stream, 302, "Found", {}, url + ".other")
            self.assertTrue(stream.closed)

    def test_untrusted_download_does_not_replace_cache(self):
        class Reply(io.BytesIO):
            status = 200

            def geturl(self):
                return self.origin
        with tempfile.TemporaryDirectory() as tmp:
            name = sources.REGULAR[0]
            path = Path(tmp) / name
            path.write_bytes(b"old")
            for url in ("https://raw.githubusercontent.com.invalid/asset", sources.SOURCES[name]["url"]):
                reply = Reply(b"incomplete font")
                reply.origin = url
                with patch.object(sources, "_download", return_value=reply), self.assertRaises(ValueError):
                    sources.fetch(tmp, [name])
                self.assertEqual(path.read_bytes(), b"old")
                self.assertEqual(list(path.parent.iterdir()), [path])
        for meta in sources.SOURCES.values():
            self.assertRegex(meta["url"], r"^https://raw\.githubusercontent\.com/[^/]+/[^/]+/[a-f0-9]{40}/")
            self.assertRegex(meta["sha256"], r"^[a-f0-9]{64}$")

    def test_preview_is_current_and_offline(self):
        self.assertEqual((ROOT / "preview/index.html").read_text(), make_preview.render())
        text = make_preview.render(standalone=True)
        self.assertEqual(text.count("data:font/woff2;base64,"), 2)
        self.assertEqual(text.count("data:image/svg+xml;base64,"), 6)
        self.assertNotIn("fonts.googleapis.com", text)
        self.assertNotIn("innerHTML", text)
        self.assertIn("connect-src 'none'", text)
        self.assertNotIn("'unsafe-inline'", text)
        self.assertIn("font-src data:; img-src data:", text)
        style, = re.findall(r"<style>(.*?)</style>", text, re.S)
        digest = base64.b64encode(hashlib.sha256(style.encode()).digest()).decode()
        self.assertIn(f"style-src 'sha256-{digest}'", text)
        script, = re.findall(r"<script>(.*?)</script>", text, re.S)
        digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
        self.assertIn(f"script-src 'sha256-{digest}'", text)
        self.assertNotRegex(text, r"\{\{[A-Za-z0-9_]+\}\}")
