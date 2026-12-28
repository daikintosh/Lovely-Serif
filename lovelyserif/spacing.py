"""Contextual half-em Japanese punctuation spacing, horizontal and vertical.

Use the inherited halt/vhal adjustments only at adjacent punctuation boundaries.
A chaining lookup visits each glyph, so runs of three or more marks work too.
See OpenType chws/vchw and CSS Text 4, adjacent-pairs trimming.
"""
from fontTools.otlLib import builder as otl
from fontTools.ttLib.tables import otTables as ot


def _context(targets, neighbors, previous, adjustment, glyph_map):
    rule = ot.ChainContextPos()
    rule.Format = 3
    context = [otl.buildCoverage(neighbors, glyph_map)]
    rule.BacktrackCoverage = context if previous else []
    rule.BacktrackGlyphCount = len(rule.BacktrackCoverage)
    rule.InputCoverage = [otl.buildCoverage(targets, glyph_map)]
    rule.InputGlyphCount = 1
    rule.LookAheadCoverage = [] if previous else context
    rule.LookAheadGlyphCount = len(rule.LookAheadCoverage)
    apply = ot.PosLookupRecord()
    apply.SequenceIndex = 0
    apply.LookupListIndex = adjustment
    rule.PosLookupRecord = [apply]
    rule.PosCount = 1
    return rule


def _install(gpos, tag, rules):
    lookup_list = gpos.LookupList
    lookup_list.Lookup.append(otl.buildLookup(rules))
    lookup_list.LookupCount = len(lookup_list.Lookup)
    feature = ot.FeatureRecord()
    feature.FeatureTag = tag
    feature.Feature = ot.Feature()
    feature.Feature.FeatureParams = None
    feature.Feature.LookupListIndex = [lookup_list.LookupCount - 1]
    feature.Feature.LookupCount = 1
    features = gpos.FeatureList
    features.FeatureRecord.append(feature)
    features.FeatureCount = len(features.FeatureRecord)
    for record in gpos.ScriptList.ScriptRecord:
        script = record.Script
        for lang in [script.DefaultLangSys, *(r.LangSys for r in script.LangSysRecord)]:
            if lang is not None:
                lang.FeatureIndex.append(features.FeatureCount - 1)
                lang.FeatureCount = len(lang.FeatureIndex)


def add_contextual_spacing(font):
    """Append GPOS rules before sorting the complete feature list."""
    gpos = font["GPOS"].table
    glyph_map = font.getReverseGlyphMap()
    cmap = font.getBestCmap()
    half = font["head"].unitsPerEm // 2
    records = {r.FeatureTag: r.Feature for r in gpos.FeatureList.FeatureRecord}

    def names(chars):
        return {cmap[ord(c)] for c in chars if ord(c) in cmap}

    for tag, base in (("chws", "halt"), ("vchw", "vhal")):
        if base not in records:
            continue
        adjustment, = records[base].LookupListIndex
        opening, closing = set(), set()
        # The vhal coverage already identifies the glyphs substituted by vert.
        # Only half-width adjustments that remove one whole side qualify.
        for sub in gpos.LookupList.Lookup[adjustment].SubTable:
            if sub.Format != 1 or sub.LookupType != 1:
                raise ValueError(f"Unexpected {base} adjustment format")
            value = sub.Value
            if tag == "chws":
                advance = value.XAdvance
                shift = -getattr(value, "XPlacement", 0)
            else:
                advance = value.YAdvance
                shift = getattr(value, "YPlacement", 0)
            if advance == -half and shift in (0, half):
                (opening if shift else closing).update(sub.Coverage.glyphs)

        middle = names("　・‧：；")
        centered = set()
        if tag == "chws":
            # Synthesized western marks sit in the middle of the full cell.
            # Offset the bracket by a quarter em to center it in the new cell.
            middle |= names("，．")
            closing -= middle
            centered = names("（）［］｛｝") & (opening | closing)
        elif "uniFF1A.vert" in glyph_map:
            middle.add("uniFF1A.vert")

        rules = []
        if centered:
            correction = otl.buildValue({"XPlacement": -half // 2, "XAdvance": -half})
            single = otl.buildSinglePos({g: correction for g in centered}, glyph_map)
            centered_index = len(gpos.LookupList.Lookup)
            gpos.LookupList.Lookup.append(otl.buildLookup(single))
        for targets, neighbors, previous in ((opening, opening | closing | middle, True),
                                              (closing, closing | middle, False)):
            if targets - centered:
                rules.append(_context(targets - centered, neighbors, previous, adjustment, glyph_map))
            if targets & centered:
                rules.append(_context(targets & centered, neighbors, previous, centered_index, glyph_map))
        if rules:
            _install(gpos, tag, rules)

    # The source font has side-aligned brackets. Ours are synthesized from
    # centered Latin marks. Use a centered half-em cell for halt and palt
    # as well. Context rules above still need the original left/right classes.
    marks = names("（）［］｛｝，．")
    for tag in ("halt", "palt"):
        if not marks or tag not in records:
            continue
        for index in records[tag].LookupListIndex:
            lookup = gpos.LookupList.Lookup[index]
            for sub in lookup.SubTable:
                if sub.Format == 2:
                    for i, name in enumerate(sub.Coverage.glyphs):
                        if name in marks:
                            sub.Value[i].XPlacement = -half // 2
                elif tag == "halt" and sub.Format == 1:
                    # Move the synthesized glyphs into the centered subtable.
                    glyphs = set(sub.Coverage.glyphs) - marks
                    if getattr(sub.Value, "XPlacement", 0) == -half // 2:
                        glyphs |= marks
                    sub.Coverage = otl.buildCoverage(glyphs, glyph_map)
