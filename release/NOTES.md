**[Lovely Serif · 使い方とダウンロード / Start here](https://github.com/daikintosh/Lovely-Serif)**

日本語と英語のための、やわらかな明朝体。**Lovely Serif v0.2.1** では、欧文の字間と試し書きの表示を修正し、配布元を確認できるようにしました。

### ダウンロード / Downloads

| 用途 · Use | ファイル · File |
|---|---|
| 自分の文章で試す · Try your own text | [Offline specimen · HTML](https://github.com/daikintosh/Lovely-Serif/releases/download/v0.2.1/LovelySerif-Specimen.html) |
| Mac・Windows に入れる · Install on a computer | [Desktop · OTF / TTF](https://github.com/daikintosh/Lovely-Serif/releases/download/v0.2.1/LovelySerif-Desktop.zip) |
| サイトに組み込む · Self-host on the web | [Web · WOFF2 / CSS / HTML / Next.js](https://github.com/daikintosh/Lovely-Serif/releases/download/v0.2.1/LovelySerif-Web.zip) |
| 字形を編集する · Edit the outlines | [Source · UFO 3](https://github.com/daikintosh/Lovely-Serif/releases/download/v0.2.1/LovelySerif-Source.zip) |
| ファイルの照合 · Verify the files | [SHA256SUMS.txt](https://github.com/daikintosh/Lovely-Serif/releases/download/v0.2.1/SHA256SUMS.txt) |

### 日本語

- 見本は、ダウンロードした HTML をブラウザで開くだけ。縦書きや英語も試せます。PC 用は OTF と TTF のどちらか片方を入れてください。
- `fW`、`ffV`、`fì` など、線が重なる42組の字間を調整しました。カーニングを有効にすると反映されます。輪郭と1文字ごとの幅は据え置きです。
- 軽量版で `Tōkyō` や `café` のアクセントを別々に入力したときの誤警告と、通常版に戻した後も残る読み込み警告を修正しました。
- 配布ファイル5点を [GitHub CLI で検証](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.1/SECURITY.md)できます。インストール済みの方は古い版との重複にご注意ください。
- 通常版は10,374グリフ、常用漢字2,136字、人名用漢字863字。軽量 Web 版には常用漢字すべてと人名用漢字566字を収録しています。
- 「ゑ・ヱ・ヹ・㋽」は未収録。異体字セレクタには未対応です。人名は実際の字形を確認してください。

[導入ガイド](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.1/README.md)　·　[検証結果・制限](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.1/docs/QUALITY.md)　·　[ファイルの確認方法](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.1/SECURITY.md)

### English

Lovely Serif is a soft Mincho typeface for Japanese and English. This update to Regular 400 improves spacing, fixes two specimen bugs and adds verifiable release provenance.

- Save the HTML specimen and open it in your browser. On desktop, install either OTF or TTF. The Web ZIP includes two local WOFF2 coverage options and working examples.
- Corrected 42 kerning pairs where strokes touched, including `fW`, `ffV` and `fì`. Enable kerning to see the change. Individual glyph outlines and widths are unchanged.
- The Std specimen recognizes decomposed accents in `Tōkyō` and `café`. Switching back to Full clears the warning if only Std failed to load.
- You can [verify all five downloads with GitHub CLI](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.1/SECURITY.md). Avoid keeping two versions of the same font active.
- Full includes 10,374 glyphs, all 2,136 Jōyō and all 863 Jinmeiyō kanji. Std includes every Jōyō and 566 Jinmeiyō kanji.
- The font omits ゑ, ヱ, ヹ and ㋽. It does not support ideographic variation sequences. Check personal names before printing.

[Getting started](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.1/README.en.md)　·　[Tests and limitations](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.1/docs/QUALITY.md)　·　[Verify a download](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.1/SECURITY.md)

[SIL Open Font License 1.1](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.1/LICENSE)　·　[Nanum Myeongjo and Noto Serif JP notices](https://github.com/daikintosh/Lovely-Serif/tree/v0.2.1/licenses)
