"""Preserve Japanese font coverage while checking two FontBakery advisories."""
import hashlib
import unittest

from fontTools.ttLib import TTFont
import numpy as np

from lovelyserif.checks import FILES, ROOT, sha256
from lovelyserif.outline import Glyph
from lovelyserif.qa import raster
from lovelyserif.sources import SOURCES


# Contour count and SHA-256 of each pinned Noto Serif JP raster. Keep these
# references available in a fresh checkout before CI downloads upstream data.
SYMBOLS = {
    "ℊ": (3, "3e595f60f1d1ede10faa6a4718203e68a35e0a3c55d60357897b89a3bb6c1fb5"),
    "↹": (2, "5612bef87620cca002c49e0e8449727daad134af7d02abe3ea6089f1106e8d14"),
    "◌": (19, "6fd1a3e32ffc3ce3a2fb8cef421c9232fbf9485720976b7ca6874ec5c002b2db"),
}


class JapaneseFontScope(unittest.TestCase):
    def test_symbol_outlines(self):
        # Std omits these symbols. Compare all three full builds with the
        # reviewed cubic contours, allowing for quadratic conversion in glyf.
        upstream = ROOT / "sources/upstream/NotoSerifJP-Regular.otf"
        paths = [ROOT / "fonts" / name for name in FILES[:3]]
        if upstream.is_file():
            self.assertEqual(sha256(upstream), SOURCES[upstream.name]["sha256"])
            paths.insert(0, upstream)

        reference = {}
        for path in paths:
            with TTFont(path, lazy=True) as font:
                self.assertEqual(font["head"].unitsPerEm, 1000)
                glyphs = font.getGlyphSet()
                cmap = font.getBestCmap()
                for char, (contours, digest) in SYMBOLS.items():
                    with self.subTest(font=path.name, char=char):
                        name = cmap[ord(char)]
                        self.assertEqual(font["hmtx"][name][0], 1000)
                        glyph = Glyph.from_font_glyph(glyphs, name)
                        self.assertEqual(len(glyph.contours), contours)
                        # Include the descender of ℊ at -250 and top of ◌ at 841.
                        ink = raster(glyph, 256, upm=1100, ymin=-275)
                        if "CFF " in font:
                            reference[char] = ink
                            self.assertEqual(hashlib.sha256(np.packbits(ink)).hexdigest(), digest)
                        else:
                            original = reference[char]
                            self.assertLess((ink ^ original).sum() / original.sum(), 0.02)

    def test_font_size_budgets(self):
        # Decimal MB, as in the download table. Allow layout improvements
        # without silently increasing the cost of embedding the web fonts.
        budgets = (7_200_000, 8_000_000, 2_500_000, 1_000_000)  # OTF, TTF, Full WOFF2, Std WOFF2
        for name, limit in zip(FILES, budgets, strict=True):
            with self.subTest(font=name):
                self.assertLessEqual((ROOT / "fonts" / name).stat().st_size, limit)
