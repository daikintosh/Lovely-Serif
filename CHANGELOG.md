# Changelog

## [0.2.0](https://github.com/daikintosh/Lovely-Serif/releases/tag/v0.2.0) · 2026-12-28 JST

### 日本語

Lovely Serif Regular 400 を初めて GitHub Releases で配布します。従来の開発版と同じファミリー名です。更新時は旧版の控えを取り、OTF と TTF の重複を避けてください。

- 「か」「す」の払いと、縦組みの「あ・の・り・は・か・す」を調整。英字 `i l m n k` と全角版のセリフを整え、`ff fi fl ffi ffl` の合字を作り直しました。`fl` と `ffl` は詰まりを防ぐため、通常の並びより 1,000 分の 10 em 広くなります。
- 軽量版の長音付き英字と記号を拡充し、`Tōkyō → Ōsaka` が同じ書体で表示できます。常用漢字と人名用漢字の収録範囲を別々に確認します。
- 大小文字を区別しない環境で検査画像が衝突する問題、書体内の版番号、配布元 URL と著作権表示を修正しました。
- オフラインで試せる日英見本、HTML と Next.js の例、編集用マスター、配布物のチェックサム、複数環境での自動検査を追加しました。

### English

This is the first GitHub Release of Regular 400. It keeps the development builds’ family name. Back up an older copy and install one desktop format only.

- Refined か and す, six vertical kana, and the serifs on `i l m n k` and their fullwidth counterparts. Rebuilt five Latin ligatures. `fl` and `ffl` gain 0.01 em over the unjoined letters to keep their strokes clear.
- Extended the smaller web font to cover macrons and common symbols, including `Tōkyō → Ōsaka`. Checked the two kanji lists separately.
- Fixed proof filenames on case-insensitive volumes, font versions, project URLs and upstream copyright notices.
- Added an offline bilingual specimen, HTML and Next.js examples, editable master download, checksums and cross-platform test jobs.

[検証結果と制限 / Test results and limitations](docs/QUALITY.md)

## 0.1.1 (2026-11-02)

Removed
- ゑ ヱ ヹ ㋽ (the "we" kana in all forms) are no longer in the font. Text that contains them falls back to the next font in the CSS stack.

Fixed
- Accented Latin (À–ÿ, Ç ç, Ā ā …) was taken from Noto Serif JP and looked heavier and different from the rest of the Latin. It is now built from the Nanum Myeongjo base letters plus the accent, and gets the same softening and weight as the other letters.
- Œ œ Ł ł Đ đ Ħ ħ Ŋ ŋ Ĳ ĳ Ŧ ŧ ĸ Ŀ ŀ existed in Nanum Myeongjo but were dropped because Noto Serif JP lacks them. They are now included.
- 啻 撻 瀦 茗: corner rounding made a contour cross itself where it touched itself. Any glyph where this happens is now re-shaped with smaller radii automatically.
- 戀: a zero-area two-point contour left by the rounding is removed.
- Thin Latin ends (hyphen, plus, 4, E, L …) were rounded almost into semicircles, a rounded-gothic look. The rounding now keeps a flat cut.
- The Latin weight adjustment ate 3 units of each sidebearing, which tightened all Latin spacing. Advance widths now grow with the ink so the spacing matches Nanum Myeongjo. m n i l k get extra room for the new exit sweep.
- `LovelySerif-Regular-std.woff2` claimed to contain all Jōyō kanji but lacked 34 of them (鬱 丼 嘲 曖 𠮟 剝 頰 塡 …). It now contains all 2,136, checked against `data/joyo.txt`.
- OpenType feature lists are sorted by tag (OTS warning).
- Preview site: vertical-text cards overflowed the screen on phones; the font preload raised a CORS error when the page was opened from disk.

Added
- `scripts/qa.py`: outline QA over every glyph (self-intersection, degenerate segments, direction, emptied glyphs, deformation vs. the source).
- `scripts/verify.py`: TTF vs OTF outline match, Latin spacing collision check over 2,500 pairs, Jōyō coverage, exclusion check.
- `data/joyo.txt`: the 2,136 Jōyō kanji.

## 0.1.0 (2026-11-01)

First Regular build.
