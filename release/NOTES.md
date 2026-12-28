**[Lovely Serif · 使い方とダウンロード / Start here](https://github.com/daikintosh/Lovely-Serif)**

日本語と英語のための、やわらかな明朝体。**Lovely Serif v0.2.2** では、和文の約物詰めに対応し、形式による縦位置のずれを直しました。

### ダウンロード / Downloads

| 用途 · Use | ファイル · File |
|---|---|
| 自分の文章で試す · Try your own text | [Offline specimen · HTML](https://github.com/daikintosh/Lovely-Serif/releases/download/v0.2.2/LovelySerif-Specimen.html) |
| Mac・Windows に入れる · Install on a computer | [Desktop · OTF / TTF](https://github.com/daikintosh/Lovely-Serif/releases/download/v0.2.2/LovelySerif-Desktop.zip) |
| サイトに組み込む · Self-host on the web | [Web · WOFF2 / CSS / HTML / Next.js](https://github.com/daikintosh/Lovely-Serif/releases/download/v0.2.2/LovelySerif-Web.zip) |
| 字形を編集する · Edit the outlines | [Source · UFO 3](https://github.com/daikintosh/Lovely-Serif/releases/download/v0.2.2/LovelySerif-Source.zip) |
| ファイルの照合 · Verify the files | [SHA256SUMS.txt](https://github.com/daikintosh/Lovely-Serif/releases/download/v0.2.2/SHA256SUMS.txt) |

### 日本語

- 見本は、ダウンロードした HTML をブラウザで開くだけ。縦書きや英語も試せます。PC 用は OTF と TTF のどちらか片方を入れてください。
- 横組みの `chws` と縦組みの `vchw` で、隣接する約物の余白を調整できます。試し書きでは標準で有効です。
- OTF と TTF・WOFF2 で縦書きの原点を統一しました。従来の字形と漢字の収録範囲は維持しています。
- `+ ¬ = < > −` をほかの数式記号と同じ幅にしました。従来の字幅を使う場合は `palt` を指定してください。改行位置を示す U+00AD はアプリが処理します。
- 配布ファイル5点を [GitHub CLI で検証](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.2/SECURITY.md)できます。インストール済みの方は古い版との重複にご注意ください。
- 通常版は10,374グリフ、常用漢字2,136字、人名用漢字863字。軽量 Web 版には常用漢字すべてと人名用漢字566字を収録しています。
- 「ゑ・ヱ・ヹ・㋽」は未収録。異体字セレクタには未対応です。人名は実際の字形を確認してください。

[導入ガイド](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.2/README.md)　·　[検証結果・制限](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.2/docs/QUALITY.md)　·　[ファイルの確認方法](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.2/SECURITY.md)

### English

Lovely Serif is a soft Mincho typeface for Japanese and English. Regular 400 gains contextual punctuation spacing and consistent vertical placement across formats.

- Save the HTML specimen and open it in your browser. On desktop, install either OTF or TTF. The Web ZIP includes two local WOFF2 coverage options and working examples.
- Enable `chws` for horizontal Japanese or `vchw` for vertical Japanese to tighten adjacent punctuation. The specimen does this by default.
- All formats now share the same vertical origins. Glyph shapes and kanji coverage are unchanged.
- Six operators (`+ ¬ = < > −`) now match the width of the other math signs. Use `palt` to retain their earlier widths. The app handles soft hyphens at line breaks.
- You can [verify all five downloads with GitHub CLI](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.2/SECURITY.md). Avoid keeping two versions of the same font active.
- Full includes 10,374 glyphs, all 2,136 Jōyō and all 863 Jinmeiyō kanji. Std includes every Jōyō and 566 Jinmeiyō kanji.
- The font omits ゑ, ヱ, ヹ and ㋽. It does not support ideographic variation sequences. Check personal names before printing.

[Getting started](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.2/README.en.md)　·　[Tests and limitations](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.2/docs/QUALITY.md)　·　[Verify a download](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.2/SECURITY.md)

[SIL Open Font License 1.1](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.2/LICENSE)　·　[Nanum Myeongjo and Noto Serif JP notices](https://github.com/daikintosh/Lovely-Serif/tree/v0.2.2/licenses)
