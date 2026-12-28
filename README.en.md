# Lovely Serif

[日本語](README.md)　·　**English**　　Regular 400　·　[SIL OFL 1.1](LICENSE)

A soft Mincho typeface for Japanese and English. Tapered kana strokes and gently curved Latin serifs give both scripts a similar rhythm, even when they share a line.

**[Try your own text](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Specimen.html)**　·　[Desktop](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Desktop.zip)　·　[Web](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Web.zip)　·　[Editable source](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Source.zip)

[![Lovely Serif with the character 永 in vermilion on warm white paper](docs/screenshots/preview-en.png)](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Specimen.html)

## Choose a download

Each download gives you the latest stable version.

| I want to… | Download | What's inside |
|---|---|---|
| Try the font | [Offline specimen](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Specimen.html) · 4.27 MB | A self-contained HTML file. Save it and open it in a browser. |
| Install it on a Mac or PC | [Desktop](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Desktop.zip) · 6.42 MB | OTF, TTF and installation instructions |
| Build a site or app | [Web](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Web.zip) · 3.11 MB | Full and Std WOFF2 files, CSS, plain HTML and Next.js examples |
| Edit the outlines | [Source](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Source.zip) · 20.41 MB | A UFO 3 master and rebuild instructions |

Open the specimen and select **EN** if it starts in Japanese. Switch between horizontal and vertical text, light and dark backgrounds, and Full and Std. The specimen processes your text in your browser and points out characters missing from the selected font.

[SHA-256 checksums](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/SHA256SUMS.txt)　·　[Verify your download](SECURITY.md)

## Install on a computer

1. Extract the Desktop ZIP. **Choose one format**, OTF or TTF. Start with OTF if you’re unsure. Back up older versions and avoid installing duplicates.
2. On macOS, double-click the file, review the preview and validation results in Font Book, then select Install. On Windows, right-click the file and select Install.
3. Reopen your app. Look for **Lovely Serif** or **ラブリーセリフ**. This release has one weight, Regular (400).

## Use it on the web

Extract the Web ZIP. Put `fonts/`, `LICENSE` and `licenses/` next to your HTML file. Add this line to the `head`.

```html
<link rel="stylesheet" href="./fonts/lovely-serif.css">
```

Then apply the class to any element in the `body`.

```html
<p class="lovely-serif" lang="ja">雨あがりの空に、光が差した。</p>
<p class="lovely-serif" lang="en">The first light after the rain.</p>
```

| CSS class | Size | Jōyō kanji | Jinmeiyō kanji | Best for |
|---|---:|---:|---:|---|
| `lovely-serif` | 2.19 MB | 2,136 / 2,136 | 863 / 863 | Articles, names and places |
| `lovely-serif-std` | 0.84 MB | 2,136 / 2,136 | 566 / 863 | Short passages with known text |

To trim adjacent Japanese punctuation such as `」「`, set `font-feature-settings: "chws" 1` for horizontal text. For vertical text, use `writing-mode: vertical-rl` and `font-feature-settings: "vchw" 1`. Turn off contextual trimming in the same direction when using `palt` or `vpal`.

The operators `+ = < > − ¬` now have the same width as `× ÷ ±`. To use their earlier proportional widths, set `font-feature-settings: "palt" 1, "chws" 0`. The browser or app handles discretionary line breaks at a soft hyphen (U+00AD).

You can serve all files from your own domain without a third-party font service.

**[Plain HTML](examples/html/index.html)** works directly in most browsers. If your browser restricts local fonts, run `python3 -m http.server 8080 --bind 127.0.0.1` in the extracted Web folder and open `http://127.0.0.1:8080/examples/html/`.

**[The Next.js example](examples/next/app/layout.js)** uses `next/font/local`. With Node.js 24 and npm, run the following commands from the extracted Web folder. The example copies the font and notices from the original directory structure. Visit `http://127.0.0.1:3000/`.

```sh
cd examples/next
npm ci --ignore-scripts
npm run dev
```

## A closer look

![A letter in Japanese and English alongside a vertical passage in white on charcoal](docs/screenshots/mixed-vertical.png)

Look at the final stroke of か and the curve of す. Each tapers a little more gradually in this release. In words like *office* and *affluent*, the ligatures now carry the same stroke weight as the surrounding lowercase letters.

[Kana endings](docs/design/01-kana-exits.png)　·　[Horizontal and vertical forms](docs/design/02-kana-horizontal-vertical.png)　·　[Latin serifs](docs/design/03-latin-feet.png)　·　[Ligatures and figures](docs/design/04-ligatures-il1-o0.png)　·　[Mobile specimen](docs/screenshots/phone-dark.png)

Full maps **10,134 Unicode code points to a font with 10,374 glyphs**, including ligatures and vertical forms. It covers the kanji in JIS X 0208 levels 1 and 2 and JIS X 0213 plane 1.

- Four characters are deliberately omitted — ゑ, ヱ, ヹ and ㋽. Your system may use a fallback font for missing characters.
- Ideographic variation sequences (IVS) are unsupported. Check the exact forms of personal names before printing. Latin coverage focuses on English and includes selected accented letters.
- To edit the outlines, extract Source and open a copy of `LovelySerif-Regular.ufo`. For a complete rebuild with OpenType layout, use the [tagged source code](https://github.com/daikintosh/Lovely-Serif/tree/v0.2.2) and the [build guide](docs/BUILD.md).

## Quality and licensing

[Coverage](reports/coverage.md)　·　[Tests and limitations](docs/QUALITY.md)　·　[Changelog](CHANGELOG.md)　·　[Release process](docs/RELEASING.md)　·　[Report an issue](https://github.com/daikintosh/Lovely-Serif/issues/new/choose)　·　[Security](SECURITY.md)

The Japanese outlines are adapted from Noto Serif JP and the Latin outlines from Nanum Myeongjo. The [SIL Open Font License 1.1](LICENSE) allows personal and commercial use. Include the copyright notices, license and [upstream notices](licenses/) with redistributed font files. The font may not be sold by itself.

## 作者 / Author

平山大貴（Hirayama Daiki / HirayamaDaiki）

AIやアプリをつくったり、カートに乗ったりしています。つくったものや日々考えたことは、個人ブログに書いています。

I’m Daiki Hirayama. I build AI tools and apps, and I drive karts. I write about things I make and things I’ve been thinking about on my personal blog.

- Blog: [平山大貴 | Hirayama Daiki](https://hirayamadaiki.com/)
- X: [@daikintosh_10k](https://x.com/daikintosh_10k)
