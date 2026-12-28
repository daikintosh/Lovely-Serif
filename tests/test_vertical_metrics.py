"""Check the CJK em box, vertical placement and Latin ink in every format."""
import unittest

from fontTools import subset
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

from lovelyserif.checks import FILES, ROOT


class VerticalMetrics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fonts = {}
        for name in FILES:
            font = TTFont(ROOT / "fonts" / name, lazy=True)
            cls.addClassCleanup(font.close)
            cls.fonts[name] = font

    def test_ideographic_em_box(self):
        # OS/2.sTypoAscender/Descender describe the ideographic em box for
        # vertical CJK fonts. A Latin capital's accent can rise above it.
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                os2 = font["OS/2"]
                em = font["head"].unitsPerEm
                self.assertEqual(os2.sTypoAscender - os2.sTypoDescender, em)
                self.assertEqual((os2.sTypoAscender, os2.sTypoDescender), (880, -120))
                for axis, expected in [(font["BASE"].table.HorizAxis, (os2.sTypoDescender, 0)),
                                       (font["BASE"].table.VertAxis, (0, -os2.sTypoDescender))]:
                    tags = axis.BaseTagList.BaselineTag
                    scripts = {r.BaseScriptTag: r.BaseScript.BaseValues
                               for r in axis.BaseScriptList.BaseScriptRecord}
                    for script in ("hani", "kana"):
                        values = scripts[script]
                        self.assertEqual(tags[values.DefaultIndex], "ideo")
                        self.assertEqual(tuple(values.BaseCoord[tags.index(t)].Coordinate
                                               for t in ("ideo", "romn")), expected)
                vhea = font["vhea"]
                self.assertEqual((vhea.ascent, vhea.descent, vhea.lineGap), (500, -500, 0))

    def test_vertical_origins_and_advances(self):
        reference = self.fonts[FILES[0]]
        vorg = reference["VORG"]
        self.assertEqual(vorg.defaultVertOriginY, reference["OS/2"].sTypoAscender)
        master = reference.getGlyphOrder()
        expected = [(reference["vmtx"][g][0], vorg[g]) for g in master]
        for name in FILES[1:]:
            with self.subTest(font=name):
                font = self.fonts[name]
                gids = range(len(master))
                if name.endswith("-std.woff2"):
                    # Recreate the subset GID map, including unencoded alternates.
                    # WOFF2 glyph names need not match the source glyph names.
                    with TTFont(ROOT / "fonts" / FILES[1]) as source:
                        sub = subset.Subsetter(subset.Options(layout_features=["*"]))
                        sub.populate(unicodes=font.getBestCmap())
                        sub.subset(source)
                        gids = sorted(sub.glyph_index_map, key=sub.glyph_index_map.get)
                glyf, vmtx = font["glyf"], font["vmtx"]
                for glyph, gid in zip(font.getGlyphOrder(), gids, strict=True):
                    advance, bearing = vmtx[glyph]
                    origin = getattr(glyf[glyph], "yMax", 0) + bearing
                    self.assertEqual((advance, origin), expected[gid], master[gid])

    def test_accented_latin_ink_fits_line(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                os2, hhea = font["OS/2"], font["hhea"]
                glyphs = font.getGlyphSet()
                cmap = font.getBestCmap()
                self.assertTrue(set(map(ord, "ÀÅéTōkyō")) <= set(cmap))
                for cp, glyph in cmap.items():
                    if cp > 0x017F or not chr(cp).isalpha():
                        continue
                    pen = BoundsPen(glyphs)
                    glyphs[glyph].draw(pen)
                    self.assertIsNotNone(pen.bounds, glyph)
                    self.assertLessEqual(pen.bounds[3], min(hhea.ascent, os2.usWinAscent), glyph)
                    self.assertGreaterEqual(pen.bounds[1], max(hhea.descent, -os2.usWinDescent), glyph)
