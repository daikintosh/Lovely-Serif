"""Exercise Japanese contextual spacing in both the desktop and web fonts."""
from io import BytesIO
from itertools import product
import unittest

from fontTools.ttLib import TTFont
import uharfbuzz as hb

from lovelyserif.checks import FILES, ROOT


def load_font(name):
    path = ROOT / "fonts" / name
    if path.suffix != ".woff2":
        return hb.Font(hb.Face(path.read_bytes()))
    with TTFont(path, recalcTimestamp=False) as font:
        data = BytesIO()
        font.flavor = None
        font.save(data)
        return hb.Font(hb.Face(data.getvalue()))


def shape(font, text, vertical, enabled):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = "ja"
    buf.direction = "ttb" if vertical else "ltr"
    tag = "vchw" if vertical else "chws"
    hb.shape(font, buf, {tag: enabled})
    return [(info.codepoint, -pos.y_advance if vertical else pos.x_advance,
             -pos.y_offset if vertical else pos.x_offset)
            for info, pos in zip(buf.glyph_infos, buf.glyph_positions)]


class ContextualSpacing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fonts = {name: load_font(name) for name in FILES}

    def test_punctuation_sequences(self):
        for name, font in self.fonts.items():
            for vertical in (False, True):
                for text, advances in (("「『「", [1000, 500, 500]), ("。」』", [500, 500, 1000]),
                                       ("」「", [1000, 500]), ("）、", [500, 1000]),
                                       ("語。」『次", [1000, 500, 1000, 500, 1000]),
                                       ("」・「", [500, 1000, 500]), ("」　「", [500, 1000, 500])):
                    with self.subTest(name=name, vertical=vertical, text=text):
                        default = shape(font, text, vertical, False)
                        trimmed = shape(font, text, vertical, True)
                        self.assertEqual([x[1] for x in default], [1000] * len(text))
                        self.assertEqual([x[1] for x in trimmed], advances)
                        self.assertEqual([x[0] for x in trimmed], [x[0] for x in default])
                for text in ("「日本語」", "「」", "語。次", "（かな）", "AV office", "fW ffV"):
                    self.assertEqual(shape(font, text, vertical, False), shape(font, text, vertical, True),
                                     (name, vertical, text))

    def test_synthesized_marks_stay_inside_half_width_cells(self):
        for file, font in self.fonts.items():
            for tag in ("palt", "halt"):
                for char in "（）［］｛｝，．":
                    with self.subTest(file=file, tag=tag, char=char):
                        buf = hb.Buffer()
                        buf.add_str(char)
                        buf.guess_segment_properties()
                        hb.shape(font, buf, {tag: True})
                        box = font.get_glyph_extents(buf.glyph_infos[0].codepoint)
                        pos = buf.glyph_positions[0]
                        left = pos.x_offset + box.x_bearing
                        self.assertEqual(pos.x_advance, 500)
                        self.assertGreater(left, 0)
                        self.assertLess(left + box.width, 500)

    def test_trimmed_pairs_keep_clearance(self):
        opening = "（［｛｟〈《「『【〔〖〘〚〝"
        closing = "）］｝｠〉》」』】〕〗〙〛〟、。"
        for name, font in self.fonts.items():
            for vertical in (False, True):
                end = closing + ("，．" if vertical else "")
                mid = "・：；" + ("" if vertical else "，．")
                pairs = [*product(opening + end + mid, opening), *product(end, end + mid)]
                for a, b in pairs:
                    pair = a + b
                    left, right = shape(font, pair, vertical, True)
                    where = (name, vertical, pair)
                    self.assertEqual(left[1] + right[1], 1500, where)
                    self.assertNotIn(0, (left[0], right[0]), where)
                    x, y = font.get_glyph_extents(left[0]), font.get_glyph_extents(right[0])
                    last = -(x.y_bearing + x.height) if vertical else x.x_bearing + x.width
                    first = -y.y_bearing if vertical else y.x_bearing
                    gap = left[1] + right[2] + first - left[2] - last
                    self.assertGreater(gap, 0, where)
