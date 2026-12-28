# Lovely Serif　ラブリーセリフ

**日本語**　·　[English](README.en.md)　　Regular 400　·　[SIL OFL 1.1](LICENSE)

日本語と英語のための、やわらかな明朝体です。かなの細い払いと、英字の足もとに残る小さな丸み。ひとつの段落に二つの言葉が並んでも、目が自然に次の行に移るように整えました。

**[試し書きする](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Specimen.html)**　·　[PC 用](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Desktop.zip)　·　[Web 用](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Web.zip)　·　[編集用データ](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Source.zip)

[![Lovely Serif。生成りの紙に「文字から、美しさを。」と大きな朱色の「永」](docs/screenshots/preview-ja.png)](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Specimen.html)

## 目的に合わせてダウンロード

各リンクから最新の正式版を直接ダウンロードできます。

| やりたいこと | ファイル | 中身 |
|---|---|---|
| 自分の文章で試す | [見本を保存](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Specimen.html) · 4.27 MB | ブラウザで開ける単体の HTML。インストール不要 |
| Mac や Windows で使う | [Desktop](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Desktop.zip) · 6.42 MB | OTF・TTF と導入ガイド |
| サイトやアプリに組み込む | [Web](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Web.zip) · 3.11 MB | 通常版・軽量版の WOFF2、CSS、HTML、Next.js の例 |
| 字形を編集する | [Source](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/LovelySerif-Source.zip) · 20.41 MB | UFO 3 マスターと再ビルド手順 |

見本を保存して開くと、横書きと縦書き、明るい背景と暗い背景、通常版と軽量版を切り替えられます。入力した文章はブラウザの中で処理されます。収録されていない文字もその場で確認できます。

[照合用の SHA-256](https://github.com/daikintosh/Lovely-Serif/releases/latest/download/SHA256SUMS.txt)　·　[ファイルの確認方法](SECURITY.md)

## PC に入れる

1. Desktop を展開し、**OTF か TTF の片方だけ**を選びます。迷ったら OTF から。古い版があれば、控えを取って重複を避けてください。
2. Mac ではファイルをダブルクリックし、Font Book のプレビューと検証結果を確認してインストールします。Windows ではファイルを右クリックして「インストール」を選びます。
3. 使いたいアプリを開き直し、書体一覧から「Lovely Serif」または「ラブリーセリフ」を選びます。太さは Regular（400）のみです。

## Web で使う

Web を展開し、`fonts/` と `LICENSE`、`licenses/` をサイトの HTML と同じ階層に置きます。以下の `link` を `head` 内に、`p` を `body` 内に入れます。

```html
<link rel="stylesheet" href="./fonts/lovely-serif.css">
```

```html
<p class="lovely-serif" lang="ja">雨あがりの空に、光が差した。</p>
<p class="lovely-serif" lang="en">The first light after the rain.</p>
```

| クラス | 容量 | 常用漢字 | 人名用漢字 | おすすめ |
|---|---:|---:|---:|---|
| `lovely-serif` | 2.19 MB | 2,136 / 2,136 | 863 / 863 | 本文・人名・地名 |
| `lovely-serif-std` | 0.84 MB | 2,136 / 2,136 | 566 / 863 | 文字を確認できる見出し・短文 |

和文のかぎ括弧が `」「` と続くとき、隣り合う部分だけを半角分詰められます。横組みでは `font-feature-settings: "chws" 1`、縦組みでは `writing-mode: vertical-rl` と `font-feature-settings: "vchw" 1` を使います。`palt` や `vpal` で全体を詰める場合は、同じ方向の自動詰めをオフにしてください。

書体を自分のサイトから配信できるので、外部のフォントサービスは不要です。

**[HTML の最小例](examples/html/index.html)** はそのまま開けます。ローカルファイルの読み込みに制限がある場合は、Web の展開先で `python3 -m http.server 8080 --bind 127.0.0.1` を実行し、`http://127.0.0.1:8080/examples/html/` を開いてください。

**[Next.js の例](examples/next/app/layout.js)** は `next/font/local` を使います。Node.js 24 と npm を用意し、展開先で次を実行してください。起動先は `http://127.0.0.1:3000/` です。サンプルは親フォルダのフォントとライセンスを自動でコピーします。

```sh
cd examples/next
npm ci --ignore-scripts
npm run dev
```

## 文字を組んでみる

数式の `+ = < > − ¬` は、`× ÷ ±` と同じ幅です。以前の幅で組む場合は `font-feature-settings: "palt" 1, "chws" 0` を指定します。折り返し候補を示すソフトハイフン（U+00AD）の表示はブラウザやアプリが処理します。

![窓辺の手紙。日本語と英語を横組みにし、右に縦書きの一節を添えた見本](docs/screenshots/mixed-vertical.png)

「か」の点と「す」の結びは、細く抜けるところに少し余白を残しました。英語は `office` や `affluent` で続く文字を一つの形にまとめる合字を描き直し、周囲の小文字と線の太さをそろえました。

[かなの払い](docs/design/01-kana-exits.png)　·　[横組みと縦組み](docs/design/02-kana-horizontal-vertical.png)　·　[英字の足もと](docs/design/03-latin-feet.png)　·　[合字と数字](docs/design/04-ligatures-il1-o0.png)　·　[スマートフォンの見本](docs/screenshots/phone-dark.png)

通常版は **10,134 文字、10,374 グリフ**。グリフには縦書き用の形や合字も含みます。JIS X 0208 の第1・第2水準漢字と JIS X 0213 第1面の漢字を収録しています。

- 「ゑ・ヱ・ヹ・㋽」は意図的に収録していません。未収録の文字には、環境に応じて別の書体が使われます。
- 異体字セレクタ（IVS）には未対応です。人名や印刷物では実際の字形を確認してください。欧文の対応範囲は英語を中心としています。
- 編集には Source を展開し、`LovelySerif-Regular.ufo` のコピーを開きます。合字・縦書きなどの機能も含めた再生成には [v0.2.2 のコード](https://github.com/daikintosh/Lovely-Serif/tree/v0.2.2) と[ビルド手順](docs/BUILD.md)を使います。

## 品質とライセンス

[収録文字](reports/coverage.md)　·　[検証結果と制限](docs/QUALITY.md)　·　[変更履歴](CHANGELOG.md)　·　[公開手順](docs/RELEASING.md)　·　[不具合の報告](https://github.com/daikintosh/Lovely-Serif/issues/new/choose)　·　[セキュリティ](SECURITY.md)

日本語は Noto Serif JP、欧文は Nanum Myeongjo をもとに字形を調整しています。[SIL Open Font License 1.1](LICENSE) のもとで、個人・商用どちらにも利用できます。フォントを再配布する場合は、著作権表示と[元書体のライセンス](licenses/)を含めてください。フォント単体での販売はできません。

## 作者 / Author

平山大貴（Hirayama Daiki / HirayamaDaiki）

AIやアプリをつくったり、カートに乗ったりしています。つくったものや日々考えたことは、個人ブログに書いています。

I’m Daiki Hirayama. I build AI tools and apps, and I drive karts. I write about things I make and things I’ve been thinking about on my personal blog.

- Blog: [平山大貴 | Hirayama Daiki](https://hirayamadaiki.com/)
- X: [@daikintosh_10k](https://x.com/daikintosh_10k)
