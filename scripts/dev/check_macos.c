// Compile on macOS with Clang and CoreText, CoreGraphics and CoreFoundation.
// Read each supplied file directly. No system or session font registration.
#include <CoreFoundation/CoreFoundation.h>
#include <CoreGraphics/CoreGraphics.h>
#include <CoreText/CoreText.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#define REQUIRE(test) do { if (!(test)) { \
    fprintf(stderr, "Failed on line %d: %s\n", __LINE__, #test); exit(1); } } while (0)

static CFStringRef utf8(const char *in) {
    CFStringRef str = CFStringCreateWithCString(NULL, in, kCFStringEncodingUTF8);
    REQUIRE(str);
    return str;
}

static CFIndex shape(CTFontRef font, const char *text, bool vertical, int ligatures,
                     CGGlyph *first) {
    CFStringRef string = utf8(text);
    CFNumberRef liga = CFNumberCreate(NULL, kCFNumberIntType, &ligatures);
    const void *keys[] = {kCTFontAttributeName, kCTVerticalFormsAttributeName, kCTLigatureAttributeName};
    const void *values[] = {font, vertical ? kCFBooleanTrue : kCFBooleanFalse, liga};
    CFDictionaryRef attributes = CFDictionaryCreate(NULL, keys, values, 3,
        &kCFTypeDictionaryKeyCallBacks, &kCFTypeDictionaryValueCallBacks);
    CFAttributedStringRef attributed = CFAttributedStringCreate(NULL, string, attributes);
    CTLineRef line = CTLineCreateWithAttributedString(attributed);
    REQUIRE(line);
    CFArrayRef runs = CTLineGetGlyphRuns(line);
    CFIndex count = CTLineGetGlyphCount(line);
    REQUIRE(count > 0);
    for (CFIndex i = 0; i < CFArrayGetCount(runs); ++i) {
        CTRunRef run = CFArrayGetValueAtIndex(runs, i);
        CTFontRef used = CFDictionaryGetValue(CTRunGetAttributes(run), kCTFontAttributeName);
        CFStringRef name = CTFontCopyPostScriptName(used);
        REQUIRE(CFEqual(name, CFSTR("LovelySerif-Regular")));
        CFRelease(name);
        CGGlyph glyphs[128];
        CFIndex n = CTRunGetGlyphCount(run);
        REQUIRE(n > 0 && n <= 128);
        CTRunGetGlyphs(run, CFRangeMake(0, n), glyphs);
        for (CFIndex j = 0; j < n; ++j) REQUIRE(glyphs[j]);
        if (!i && first) *first = glyphs[0];
    }
    CFRelease(line); CFRelease(attributed); CFRelease(attributes); CFRelease(liga); CFRelease(string);
    return count;
}

static void verify_line_spacing(CTFontRef font, bool vertical) {
    // Set one point per font unit to keep Core Text rounding below one unit.
    CTFontRef face = CTFontCreateCopyWithAttributes(font, 1000, NULL, NULL);
    CFStringRef sample = vertical ? CFSTR("あのりはかす「」。\nあのりはかす「」。")
                                  : CFSTR("ÀÅéTōkyō がぱ 美しい\nÀÅéTōkyō がぱ 美しい");
    const void *keys[] = {kCTFontAttributeName, kCTVerticalFormsAttributeName};
    const void *values[] = {face, vertical ? kCFBooleanTrue : kCFBooleanFalse};
    CFDictionaryRef attrs = CFDictionaryCreate(NULL, keys, values, 2,
        &kCFTypeDictionaryKeyCallBacks, &kCFTypeDictionaryValueCallBacks);
    CFAttributedStringRef text = CFAttributedStringCreate(NULL, sample, attrs);
    CTFramesetterRef setter = CTFramesetterCreateWithAttributedString(text);
    CGPathRef page = CGPathCreateWithRect(CGRectMake(0, 0, 30000, 30000), NULL);
    int direction = vertical ? kCTFrameProgressionRightToLeft : kCTFrameProgressionTopToBottom;
    CFNumberRef progression = CFNumberCreate(NULL, kCFNumberIntType, &direction);
    const void *frameKeys[] = {kCTFrameProgressionAttributeName};
    const void *frameValues[] = {progression};
    CFDictionaryRef options = CFDictionaryCreate(NULL, frameKeys, frameValues, 1,
        &kCFTypeDictionaryKeyCallBacks, &kCFTypeDictionaryValueCallBacks);
    CTFrameRef frame = CTFramesetterCreateFrame(setter, CFRangeMake(0, 0), page, options);
    REQUIRE(frame && CFArrayGetCount(CTFrameGetLines(frame)) == 2);
    CGPoint points[2];
    CTFrameGetLineOrigins(frame, CFRangeMake(0, 2), points);
    CGFloat step = vertical ? points[0].x - points[1].x : points[0].y - points[1].y;
    REQUIRE(fabs(step - (vertical ? 1000 : 1437)) <= 1);
    CFRelease(frame); CFRelease(options); CFRelease(progression); CGPathRelease(page);
    CFRelease(setter); CFRelease(text); CFRelease(attrs); CFRelease(face);
}

static void raster(CTFontRef font, int size) {
    CTFontRef face = CTFontCreateCopyWithAttributes(font, size, NULL, NULL);
    CFStringRef chars = CFSTR("永美あのりはかすがぱシツソン鬱響識LovelySerifIl1O0Ōō");
    unsigned char pixels[96*96];
    CGColorSpaceRef space = CGColorSpaceCreateDeviceGray();
    CGContextRef ctx = CGBitmapContextCreate(pixels, 96, 96, 8, 96, space, kCGImageAlphaNone);
    REQUIRE(ctx);
    CGContextSetGrayFillColor(ctx, 1, 1);
    for (CFIndex j = 0; j < CFStringGetLength(chars); ++j) {
        UniChar ch = CFStringGetCharacterAtIndex(chars, j);
        CGGlyph glyph;
        REQUIRE(CTFontGetGlyphsForCharacters(face, &ch, &glyph, 1) && glyph);
        CGPathRef path = CTFontCreatePathForGlyph(face, glyph, NULL);
        REQUIRE(path && !CGPathIsEmpty(path));
        CGPathRelease(path);
        memset(pixels, 0, sizeof pixels);
        CGPoint point = CGPointMake(16, 25);
        CTFontDrawGlyphs(face, &glyph, &point, 1, ctx);
        CGContextFlush(ctx);
        unsigned ink = 0;
        for (size_t i = 0; i < sizeof pixels; ++i) ink += pixels[i];
        REQUIRE(ink > 0);
    }
    CGContextRelease(ctx); CGColorSpaceRelease(space); CFRelease(face);
}

static void verify_lookup(CFURLRef url) {
    // The scope is confined to this executable and never touches Font Book.
    CFErrorRef error = NULL;
    if (!CTFontManagerRegisterFontsForURL(url, kCTFontManagerScopeProcess, &error)) {
        if (error) { CFShow(error); CFRelease(error); }
        fprintf(stderr, "Process registration failed. Check for an existing copy.\n");
        exit(1);
    }
    CTFontRef found = CTFontCreateWithName(CFSTR("Lovely Serif"), 16, NULL);
    REQUIRE(found);
    CFStringRef name = CTFontCopyPostScriptName(found);
    REQUIRE(CFEqual(name, CFSTR("LovelySerif-Regular")));
    CFURLRef source = CTFontCopyAttribute(found, kCTFontURLAttribute);
    REQUIRE(source);
    CFURLRef abs = CFURLCopyAbsoluteURL(url);
    CFStringRef file = CFURLCopyFileSystemPath(abs, kCFURLPOSIXPathStyle);
    CFStringRef used = CFURLCopyFileSystemPath(source, kCFURLPOSIXPathStyle);
    REQUIRE(CFEqual(file, used));
    REQUIRE(shape(found, "office", false, 1, NULL) == 4);
    CFRelease(used); CFRelease(file); CFRelease(abs);
    CFRelease(source); CFRelease(name); CFRelease(found);
    REQUIRE(CTFontManagerUnregisterFontsForURL(url, kCTFontManagerScopeProcess, &error));
    puts("PASS process-only registration, family lookup, exact file and removal");
}

static void verify(const char *file, bool lookup) {
    CFURLRef url = CFURLCreateFromFileSystemRepresentation(NULL, (const UInt8 *)file, strlen(file), false);
    REQUIRE(url);
    CFArrayRef descriptors = CTFontManagerCreateFontDescriptorsFromURL(url);
    REQUIRE(descriptors && CFArrayGetCount(descriptors) == 1);
    CGDataProviderRef data = CGDataProviderCreateWithURL(url);
    REQUIRE(data);
    CGFontRef cg = CGFontCreateWithDataProvider(data);
    REQUIRE(cg);
    CTFontRef font = CTFontCreateWithGraphicsFont(cg, 48, NULL, NULL);
    REQUIRE(font);
    CFStringRef name = CTFontCopyPostScriptName(font);
    REQUIRE(CFEqual(name, CFSTR("LovelySerif-Regular")));
    REQUIRE(CTFontGetUnitsPerEm(font) == 1000);
    REQUIRE(CTFontGetGlyphCount(font) == 10374);
    REQUIRE(shape(font, "ffi", false, 1, NULL) == 1);
    REQUIRE(shape(font, "ffi", false, 0, NULL) == 3);
    const char *kana[] = {"あ", "の", "り", "は", "か", "す", "。", "「", "ー"};
    for (size_t i = 0; i < sizeof kana / sizeof *kana; ++i) {
        CGGlyph h = 0, v = 0;
        shape(font, kana[i], false, 1, &h);
        shape(font, kana[i], true, 1, &v);
        if (h == v) fprintf(stderr, "No vertical alternate for %s (gid %d)\n", kana[i], h);
        REQUIRE(h != v);
    }
    shape(font, "雨があがると、かすかな光がさした。𠮟剝頰塡 Tōkyō → Ōsaka", false, 1, NULL);
    shape(font, "「パーティー」きゃっぷ、がぱ。", true, 1, NULL);
    verify_line_spacing(font, false);
    verify_line_spacing(font, true);
    const int sizes[] = {12, 15, 16, 48};
    for (size_t i = 0; i < sizeof sizes / sizeof *sizes; ++i) raster(font, sizes[i]);
    printf("PASS %s | %ld glyphs | liga, vertical, mixed text, line spacing, 12/15/16/48 px\n",
           file, (long)CTFontGetGlyphCount(font));
    CFRelease(name); CFRelease(font); CGFontRelease(cg); CGDataProviderRelease(data);
    if (lookup) verify_lookup(url);
    CFRelease(descriptors); CFRelease(url);
}

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    bool lookup = strcmp(argv[1], "--process") == 0;
    if (lookup && argc < 3) return 2;
    for (int i = lookup ? 2 : 1; i < argc; ++i) verify(argv[i], lookup);
    return 0;
}
