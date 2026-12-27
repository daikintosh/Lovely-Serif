"""ff fi fl ffi ffl rebuilt from the font's own Latin letters.

Noto Serif JP's ligatures do not match the Nanum Myeongjo Latin around them: their stems are
about 83 units against 60, the crossbar sits some 60 units higher, and the i and the feet are
drawn differently.  ``compose_ligatures`` replaces their outlines with the Nanum f, i and l set
at their normal distance, so a word looks the same with and without the ``liga`` feature.
Only f + l needs more than that: see ``FL_GAP`` here and ``edit_ligature`` in edits.py.

Call it once on the assembled master, before the design pass (the outlines must still be the raw
Nanum letters, so that softening, weight offset and hand edits are applied exactly once)::

    compose_ligatures(m)
"""
from __future__ import annotations

from typing import TYPE_CHECKING

from . import config as C

if TYPE_CHECKING:
    from .build import Master

LIGATURES = {0xFB00: "ff", 0xFB01: "fi", 0xFB02: "fl", 0xFB03: "ffi", 0xFB04: "ffl"}
FL_GAP = 10.0   # extra distance between f and l, whose tops would otherwise almost touch


def compose_ligatures(m: "Master") -> int:
    """Replace the ligature outlines in ``m``; returns how many were rebuilt."""
    count = 0
    for cp, letters in LIGATURES.items():
        name = m.cmap.get(cp)
        parts = [m.glyphs.get(ch) for ch in letters]
        if name is None or any(p is None or p.source != "nanum" for p in parts):
            continue
        out = m.glyphs[name].copy()
        out.contours = []
        x = 0.0
        for i, (ch, part) in enumerate(zip(letters, parts)):
            if i:
                # the design pass widens every Latin glyph by 2 * LATIN_OFFSET; a ligature gets that
                # only once, so the inner joints carry their own share
                x += 2 * C.LATIN_OFFSET + (FL_GAP if ch == "l" else 0.0)
            p = part.copy()
            p.transform(1.0, 1.0, x, 0.0)
            out.contours += p.contours
            x += part.width
        out.width = x
        out.source = "nanum"
        out.notes = ["composed: nanum " + "+".join(letters)]
        m.glyphs[name] = out
        m.category[name] = "latin"
        count += 1
    return count
