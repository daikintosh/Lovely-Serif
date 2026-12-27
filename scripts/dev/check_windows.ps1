# Open the actual files with Windows Presentation Foundation. No installation.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName PresentationCore

foreach ($Extension in @('otf', 'ttf')) {
    $File = Get-Item -LiteralPath (Join-Path $PSScriptRoot "../../fonts/LovelySerif-Regular.$Extension")
    $Typeface = [System.Windows.Media.GlyphTypeface]::new([System.Uri]::new($File.FullName))
    if ($Typeface.GlyphCount -ne 10374 -or $Typeface.Weight.ToOpenTypeWeight() -ne 400) {
        throw "Unexpected glyph count or weight in $File"
    }
    if ($Typeface.FamilyNames[[System.Globalization.CultureInfo]::GetCultureInfo('en-US')] -ne 'Lovely Serif') {
        throw "Unexpected family name in $File"
    }
    $Map = $Typeface.CharacterToGlyphMap
    $Sample = @(0x6C38,0x7F8E,0x304B,0x3059,0x3042,0x3093,0x9B31,0x20B9F,0x014C,0x0049,0x006C,0x0031,0xFB03)
    foreach ($CodePoint in $Sample) {
        $Glyph = $Map[$CodePoint]
        if (-not $Glyph) { throw ('Missing U+{0:X4}' -f $CodePoint) }
        foreach ($Size in @(12, 15, 16, 48)) {
            $Geometry = $Typeface.GetGlyphOutline($Glyph, $Size, $Size)
            if ($Geometry.IsEmpty() -or $Geometry.Bounds.Width -le 0 -or $Geometry.Bounds.Height -le 0) {
                throw ('Empty geometry U+{0:X4} at {1}' -f $CodePoint, $Size)
            }
        }
    }
    foreach ($CodePoint in @(0x3091, 0x30F1, 0x30F9, 0x32FD)) {
        if ($Map.ContainsKey($CodePoint)) { throw ('Unexpected U+{0:X4}' -f $CodePoint) }
    }
    Write-Output "PASS $($File.Name) | $($Typeface.GlyphCount) glyphs | WPF outlines at 12/15/16/48"
}
