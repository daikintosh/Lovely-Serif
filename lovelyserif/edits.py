"""Per-glyph hand edits for Lovely Serif.

Each edit is a small, documented function operating on the cubic outline
model.  They run *before* the generic corner-softening filter so the fillets
blend the edited geometry in.  The registry maps glyph names (post-rename,
e.g. ``uni6C38`` or ``m``) to a list of edit callables.
"""
from __future__ import annotations

import math
from typing import Callable, Dict, List, Optional, Tuple

from .geometry import add, dist, lerp, mul, norm, sub
from .outline import Glyph, Node

Point = Tuple[float, float]
Edit = Callable[[Glyph], Glyph]
REGISTRY: Dict[str, List[Edit]] = {}


def register(*names: str):
    def deco(fn: Edit) -> Edit:
        for n in names:
            REGISTRY.setdefault(n, []).append(fn)
        return fn
    return deco


# --- generic helpers ---------------------------------------------------------

def nearest_node(g: Glyph, pt: Point, max_d: float = 40.0) -> Optional[Tuple[int, int]]:
    best = None; bd = max_d
    for ci, c in enumerate(g.contours):
        for ni, n in enumerate(c):
            d = dist(n.pt, pt)
            if d < bd:
                bd = d; best = (ci, ni)
    return best


def move_node(g: Glyph, near: Point, dx: float, dy: float, handles: bool = True, max_d: float = 40.0) -> bool:
    hit = nearest_node(g, near, max_d)
    if hit is None:
        return False
    n = g.contours[hit[0]][hit[1]]
    n.x += dx; n.y += dy
    if handles:
        if n.hin is not None:
            n.hin = (n.hin[0] + dx, n.hin[1] + dy)
        if n.hout is not None:
            n.hout = (n.hout[0] + dx, n.hout[1] + dy)
    n.tag = "edit"
    return True


def nudge_region(g: Glyph, center: Point, radius: float, dx: float, dy: float, falloff: float = 1.0) -> int:
    """Move every node (and handle) within ``radius`` of ``center`` by a
    displacement that fades out smoothly toward the edge of the region."""
    moved = 0
    def w(p: Point) -> float:
        d = dist(p, center)
        if d >= radius:
            return 0.0
        t = d / radius
        return (1 - t * t) ** falloff
    for c in g.contours:
        for n in c:
            k = w(n.pt)
            if k > 0:
                n.x += dx * k; n.y += dy * k; n.tag = "edit"; moved += 1
            if n.hin is not None:
                kh = w(n.hin)
                if kh > 0:
                    n.hin = (n.hin[0] + dx * kh, n.hin[1] + dy * kh)
            if n.hout is not None:
                kh = w(n.hout)
                if kh > 0:
                    n.hout = (n.hout[0] + dx * kh, n.hout[1] + dy * kh)
    return moved


def scale_region(g: Glyph, center: Point, radius: float, sx: float, sy: float) -> int:
    """Scale nodes around ``center`` (fading out toward the edge of the region)."""
    moved = 0
    def f(p: Point) -> Point:
        d = dist(p, center)
        if d >= radius:
            return p
        k = (1 - (d / radius) ** 2)
        ex = 1 + (sx - 1) * k; ey = 1 + (sy - 1) * k
        return (center[0] + (p[0] - center[0]) * ex, center[1] + (p[1] - center[1]) * ey)
    for c in g.contours:
        for n in c:
            p = f(n.pt)
            if p != n.pt:
                n.x, n.y = p; n.tag = "edit"; moved += 1
            if n.hin is not None:
                n.hin = f(n.hin)
            if n.hout is not None:
                n.hout = f(n.hout)
    return moved


def curve_segment(g: Glyph, near_a: Point, near_b: Point, bulge: float, max_d: float = 30.0) -> bool:
    """Turn the straight segment between the nodes nearest ``near_a`` and
    ``near_b`` into a gentle curve bowing ``bulge`` units to the left of the
    direction of travel (negative = to the right)."""
    ha = nearest_node(g, near_a, max_d); hb = nearest_node(g, near_b, max_d)
    if ha is None or hb is None or ha[0] != hb[0]:
        return False
    c = g.contours[ha[0]]
    n = len(c)
    ia, ib = ha[1], hb[1]
    if (ia + 1) % n == ib:
        a, b = c[ia], c[ib]
    elif (ib + 1) % n == ia:
        a, b = c[ib], c[ia]
    else:
        return False
    d = norm(sub(b.pt, a.pt))
    left = (-d[1], d[0])
    L = dist(a.pt, b.pt)
    a.hout = add(lerp(a.pt, b.pt, 1 / 3), mul(left, bulge))
    b.hin = add(lerp(a.pt, b.pt, 2 / 3), mul(left, bulge))
    a.tag = b.tag = "edit"
    return True


def taper_tip(g: Glyph, tip: Point, extend: float, direction: Optional[Point] = None,
              radius: float = 90.0, bend: float = 0.0) -> bool:
    """Lengthen an acute stroke tip (harai) by ``extend`` units along the
    stroke direction, pulling nearby nodes with a smooth falloff, and
    optionally bending the very end sideways (``bend`` > 0 = to the left of
    the stroke direction)."""
    hit = nearest_node(g, tip, 30.0)
    if hit is None:
        return False
    c = g.contours[hit[0]]; n = c[hit[1]]
    if direction is None:
        prev = c[hit[1] - 1]; nxt = c[(hit[1] + 1) % len(c)]
        # stroke direction = from the mid-point of the neighbours toward the tip
        mid = lerp(prev.pt, nxt.pt, 0.5)
        direction = norm(sub(n.pt, mid))
    d = norm(direction)
    left = (-d[1], d[0])
    nudge_region(g, n.pt, radius, d[0] * extend + left[0] * bend, d[1] * extend + left[1] * bend, falloff=1.5)
    return True


def brush_exit(g: Glyph, a: Point, b: Point, extend: float, lift: float = 0.0,
               thin: float = 0.0, radius: float = 85.0) -> bool:
    """Let a blunt stroke end run out like a brush leaving the paper.

    ``a`` and ``b`` are the two corner nodes of the stroke end, in contour order.
    The end moves ``extend`` units along the stroke's own direction (the mean of
    the two edge tangents) plus ``lift`` units upward, fading out over ``radius``;
    ``thin`` units are then taken off its thickness.  Returns False, leaving the
    glyph untouched, unless both corners are found within 3 units and adjacent, so
    a mis-aimed edit can never pass for an applied one."""
    ha = nearest_node(g, a, 3.0); hb = nearest_node(g, b, 3.0)
    if ha is None or hb is None or ha[0] != hb[0]:
        return False
    c = g.contours[ha[0]]
    if (ha[1] + 1) % len(c) != hb[1]:
        return False
    na, nb = c[ha[1]], c[hb[1]]
    if na.hin is None or nb.hout is None:
        return False
    d = norm(add(norm(sub(na.pt, na.hin)), norm(sub(nb.pt, nb.hout))))
    nudge_region(g, lerp(na.pt, nb.pt, 0.5), radius, d[0] * extend, d[1] * extend + lift, falloff=1.3)
    if thin:
        across = mul(norm(sub(nb.pt, na.pt)), thin / 2.0)
        na.x, na.y = add(na.pt, across)
        nb.x, nb.y = sub(nb.pt, across)
    return True


# ---------------------------------------------------------------------------
# Per-glyph parameter overrides for the corner-softening pass
# ---------------------------------------------------------------------------
PARAM_SCALE: Dict[str, float] = {}   # glyph name -> multiplier on the fillet radii


# ---------------------------------------------------------------------------
# Japanese: 永 美 文 (kanji) — longer, softer harai, rounder uroko
# ---------------------------------------------------------------------------

@register("uni6C38")  # 永
def edit_ei(g: Glyph) -> Glyph:
    g = g.copy()
    # left harai (左払い): lengthen the tip and let it taper out like a brush
    taper_tip(g, tip=(38, 4), extend=11, direction=(-0.74, -0.67), radius=110)
    # right harai (右払い): push the flared blade a touch further right and down
    nudge_region(g, center=(950, 10), radius=80, dx=9, dy=-3, falloff=1.4)
    # bottom hook (はね): make the flick a little longer and softer
    nudge_region(g, center=(427, -76), radius=50, dx=-4, dy=-6, falloff=1.2)
    g.notes.append("edit: harai+11/+9, hane")
    PARAM_SCALE[g.name] = 1.25
    return g


@register("uni7F8E")  # 美
def edit_bi(g: Glyph) -> Glyph:
    g = g.copy()
    taper_tip(g, tip=(40, -69), extend=10, direction=(-0.62, -0.78), radius=110)
    nudge_region(g, center=(950, -20), radius=80, dx=9, dy=-3, falloff=1.4)
    g.notes.append("edit: harai+10/+9")
    PARAM_SCALE[g.name] = 1.25
    return g


@register("uni6587")  # 文
def edit_bun(g: Glyph) -> Glyph:
    g = g.copy()
    taper_tip(g, tip=(46, -70), extend=10, direction=(-0.64, -0.77), radius=110)
    nudge_region(g, center=(950, -15), radius=80, dx=9, dy=-3, falloff=1.4)
    # the top dot (点): widen its head slightly so it reads as a brush dot
    scale_region(g, center=(500, 815), radius=70, sx=1.10, sy=1.0)
    g.notes.append("edit: harai+10/+9, dot")
    PARAM_SCALE[g.name] = 1.3
    return g


@register("uni5B57")  # 字
def edit_ji(g: Glyph) -> Glyph:
    g = g.copy()
    PARAM_SCALE[g.name] = 1.25
    g.notes.append("edit: rounder uroko")
    return g


# ---------------------------------------------------------------------------
# Hiragana: あ の り は か す — soft brush exits
# ---------------------------------------------------------------------------

@register("uni3042")  # あ
def edit_a(g: Glyph) -> Glyph:
    g = g.copy()
    # final stroke exits to the left: lengthen and lift the tail very slightly
    nudge_region(g, center=(433, -31), radius=90, dx=-12, dy=2, falloff=1.3)
    g.notes.append("edit: tail-12")
    return g


@register("uni306E")  # の
def edit_no(g: Glyph) -> Glyph:
    g = g.copy()
    # the stroke ends with a blunt cut at the bottom: let it run out and thin
    nudge_region(g, center=(464, 8), radius=80, dx=-14, dy=-2, falloff=1.3)
    g.notes.append("edit: tail-14")
    return g


@register("uni308A")  # り
def edit_ri(g: Glyph) -> Glyph:
    g = g.copy()
    nudge_region(g, center=(368, -62), radius=85, dx=-9, dy=-8, falloff=1.3)
    g.notes.append("edit: tail-9/-8")
    return g


@register("uni306F")  # は
def edit_ha(g: Glyph) -> Glyph:
    g = g.copy()
    # final hook: a touch longer and lifted, like a brush leaving the paper
    nudge_region(g, center=(920, 45), radius=70, dx=8, dy=4, falloff=1.3)
    g.notes.append("edit: hook+8/+4")
    return g


@register("uni304B")  # か
def edit_ka(g: Glyph) -> Glyph:
    g = g.copy()
    # the dot is the final stroke: its flick back to the left runs out longer and finer.
    # Its right side stays put, so the sidebearing is unchanged.
    if brush_exit(g, a=(709, 259), b=(715, 235), extend=9, thin=2.5, radius=80):
        g.notes.append("edit: dot exit 9, thin 2.5")
    return g


@register("uni3059")  # す
def edit_su(g: Glyph) -> Glyph:
    g = g.copy()
    # the tail was the bluntest exit of the six (28 units): lengthen it and bring it in line with り
    if brush_exit(g, a=(299, -40), b=(312, -65), extend=11.25, thin=3):
        g.notes.append("edit: tail 11.25, thin 3")
    return g


# ---------------------------------------------------------------------------
# Vertical forms of the same six kana.  They are separate drawings (about 95 % of the
# horizontal body), so each exit follows its own stroke direction.
# ---------------------------------------------------------------------------

VERT_EXITS = {
    "uni3042.vert": dict(a=(432, -15), b=(436, -36), extend=11, lift=3),             # あ
    "uni306E.vert": dict(a=(480, 11), b=(491, -9), extend=13),                       # の
    "uni308A.vert": dict(a=(388, -46), b=(400, -68), extend=10),                     # り
    "uni304B.vert": dict(a=(696, 259), b=(701, 235), extend=9, thin=2.5, radius=76),  # か
    "uni3059.vert": dict(a=(307, -34), b=(320, -58), extend=11.5, thin=3),           # す
}


@register(*VERT_EXITS)
def edit_vert_exit(g: Glyph) -> Glyph:
    g = g.copy()
    p = VERT_EXITS[g.name]
    if brush_exit(g, **p):
        g.notes.append(f"edit: vert exit {p['extend']:g}")
    return g


@register("uni306F.vert")  # は (vertical)
def edit_ha_vert(g: Glyph) -> Glyph:
    g = g.copy()
    # same lifted hook as the horizontal form, but mostly upward: the right margin of the
    # vertical form is kept for the column
    if nudge_region(g, center=(895, 50), radius=66, dx=4, dy=5, falloff=1.3):
        g.notes.append("edit: vert hook+4/+5")
    return g


# ---------------------------------------------------------------------------
# Latin: a delicate upward sweep at the exit serif of m n h u a d i l r k p q
# ---------------------------------------------------------------------------

def _find_exit_serif(g: Glyph):
    """Locate (contour index, BR index) of the bottom-right foot serif.

    Nanum's feet are drawn (CCW) bottom-left → bottom-right (BR) → top-right (TR)
    → bracket (BRK) → stem.  Returns None if the glyph has no such foot."""
    best = None
    for ci, c in enumerate(g.contours):
        n = len(c)
        for i, nd in enumerate(c):
            if not (-10 <= nd.y <= 22):
                continue
            tr = c[(i + 1) % n]; brk = c[(i + 2) % n]
            if abs(tr.x - nd.x) > 4 or not (18 <= tr.y - nd.y <= 60):
                continue
            if not (brk.y > tr.y + 5 and brk.x < tr.x - 25):
                continue
            if best is None or nd.x > best[2]:
                best = (ci, i, nd.x)
    if best is None:
        return None
    b = g.bounds()
    if b and best[2] < b[2] - 60:   # must be the right-most feature of the glyph
        return None
    return best[0], best[1]


def exit_sweep(g: Glyph, lift: float = 9.0, extend: float = 6.0) -> bool:
    """Turn the right half of the foot serif into a soft upward flick.

    ``extend`` equals the 6 units the design pass adds to the advance width of a swept
    letter, so the right sidebearing stays that of the Nanum original."""
    hit = _find_exit_serif(g)
    if hit is None:
        return False
    ci, i = hit
    c = g.contours[ci]; n = len(c)
    br = c[i]; tr = c[(i + 1) % n]; brk = c[(i + 2) % n]
    top = tr.y                      # height of the flat top edge before the lift
    # extend the foot to the right, lifting its outer corner into a soft flick
    br.x += extend * 0.6
    if br.hin is not None:
        br.hin = (br.hin[0] + extend * 0.6, br.hin[1])
    tr.x += extend; tr.y += lift
    # The contour runs br → tr → bracket: the right edge owns br.hout / tr.hin and the
    # top edge owns tr.hout / brk.hin.
    h = tr.y - br.y
    br.hout = (br.x + 2.5, br.y + h * 0.35)     # right edge: slightly convex, not a vertical cut
    tr.hin = (tr.x + 2.0, tr.y - h * 0.45)
    # top edge: from the raised corner it dips to the old edge height, then climbs into the
    # bracket along the bracket's own tangent
    tr.hout = (tr.x - (tr.x - brk.x) * 0.25, tr.y - lift * 0.85)
    if brk.hin is not None and brk.hin[1] < brk.y - 0.5:
        t = (brk.y - top) / (brk.y - brk.hin[1])
        brk.hin = lerp(brk.pt, brk.hin, min(t, 2.0))
    for nd in (br, tr, brk):
        nd.tag = "edit"
    return True


@register("m", "n", "h", "u", "a", "d", "i", "l", "r", "k", "p", "q", "uniFF4D", "uniFF4E", "uniFF48",
          "uniFF55", "uniFF41", "uniFF44", "uniFF49", "uniFF4C", "uniFF52", "uniFF4B", "uniFF50", "uniFF51")
def edit_exit_sweep(g: Glyph) -> Glyph:
    g = g.copy()
    if exit_sweep(g):
        g.notes.append("edit: exit sweep")
    return g


# ---------------------------------------------------------------------------
# Latin ligatures.  lovelyserif/ligatures.py rebuilds them from the Nanum f, i and l; the
# edits below only touch those rebuilt outlines, never Noto's heavier originals.
# ---------------------------------------------------------------------------

def tuck_hook(g: Glyph, ball: Point, dx: float, neck: float = 75.0) -> bool:
    """Shorten the arch of an f: the ball terminal (right-most node at ``ball``) moves by
    ``dx`` without changing shape, and the ``neck`` units to its left absorb the move."""
    hit = nearest_node(g, ball, 3.0)
    if hit is None:
        return False
    x1 = ball[0] - 50.0; x0 = x1 - neck; ymin = ball[1] - 45.0
    def f(p: Point) -> Point:
        if p[1] < ymin or p[0] <= x0:
            return p
        t = min(1.0, (p[0] - x0) / neck)
        return (p[0] + dx * t * t * (3 - 2 * t), p[1])
    for n in g.contours[hit[0]]:
        n.x, n.y = f(n.pt)
        n.hin = f(n.hin) if n.hin is not None else None
        n.hout = f(n.hout) if n.hout is not None else None
    return True


@register("uniFB01", "uniFB02", "uniFB03", "uniFB04")  # ﬁ ﬂ ﬃ ﬄ
def edit_ligature(g: Glyph) -> Glyph:
    if g.source != "nanum":
        return g
    g = g.copy()
    if g.name in ("uniFB02", "uniFB04"):
        # the ball of the f almost touches the flag of the l: open a clear gap
        ball = max((n for c in g.contours for n in c if 750 < n.y < 775 and n.hin and n.hout
                    and abs(n.hin[0] - n.x) < 0.5 and abs(n.hout[0] - n.x) < 0.5), key=lambda n: n.x, default=None)
        if ball is not None and tuck_hook(g, ball.pt, dx=-14):
            g.notes.append("edit: f hook-14 before l")
    if exit_sweep(g):
        g.notes.append("edit: exit sweep")
    return g
