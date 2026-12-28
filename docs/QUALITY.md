# 検証結果と制限 / Test results and limitations

[日本語](../README.md)　·　[English](../README.en.md)　·　**v0.2.1 · Regular 400**

## どこまで確かめたか / What we checked

| 対象 / Scope | 結果 / Result |
|---|---|
| [通常版 / Full](../reports/coverage.md) | OTF, TTF, WOFF2 · 10,135 code points · 10,374 glyphs · Jōyō 2,136/2,136 · Jinmeiyō 863/863 |
| [軽量版 / Std](../tests/test_quality.py) | WOFF2 · 3,752 code points · 4,169 glyphs · Jōyō 2,136/2,136 · Jinmeiyō 566/863 |
| [ファイル検査 / Integrity](../reports/verification.md) | fontTools + OpenType Sanitizer · 4/4 formats passed |
| [輪郭 / Outlines](../reports/qa.md) | 10,374 glyphs processed · 0 structural flags · 771 visual differences to review |
| [字間 / Spacing](../reports/verification.md) | 2,704 Latin pairs, ligatures off · 0 new collisions vs. Nanum Myeongjo · 42 corrected pairs tested for ink overlap |
| [描画 / Rendering](../reports/verification.md) | 42 characters per desktop format at 12, 15, 16 and 48 px · 1,845 sampled OTF/TTF outlines, worst pixel difference 4.4% |
| [組版 / Layout](../tests/test_quality.py) | Japanese vertical forms, punctuation, composed kana, fullwidth forms, kerning, ligatures, caret positions, fixed-width digits |
| [配布物 / Packages](../tests/test_packages.py) | Font versions and formats, ZIP members, notices, UFO contents, script and style hashes, CRC and SHA-256 |
| [ブラウザ / Browser](../scripts/dev/mobile_check.js) | 22 scenarios across Chromium and WebKit, including both languages, 320–1,440 px widths, offline HTML, unpacked Web ZIP and the HTML example |
| [Next.js](../examples/next/app/layout.js) | Production build on Ubuntu with Node.js 24 · emitted WOFF2 matches the repository file |

日本語の文字数は [常用漢字](../data/joyo.txt) と [人名用漢字](../data/jinmeiyo.txt) の[一覧](../data/README.md)との照合です。通常版にも異体字セレクタ（IVS）はありません。「ゑ・ヱ・ヹ・㋽」は対象外です。人名を印刷する前に、必要な字形と表示が一致するか確認してください。

Coverage is measured against two lists of encoded characters. A name may use another form. No variation sequences are provided. Four characters are deliberately omitted — ゑ, ヱ, ヹ and ㋽. Check names before printing.

### 字間と試し書き / Spacing and specimen

`f` と合字 `ff` について、`W` や `ì` など後ろに続く21文字との接触を検査しました。通常のカーニングが有効な場合、4形式の42組で、48・128・500・1,000・2,000 px の各サイズでインクの重なりはありませんでした。カーニングを無効にすると字間の調整は適用されません。文字の輪郭と送り幅は v0.2.0 と同じです。

With kerning enabled, HarfBuzz and FreeType showed no overlapping ink in 42 pairs across four formats at 48, 128, 500, 1,000 and 2,000 px. The check uses unhinted rendering and counts pixels with over half coverage in both glyphs. [Regression tests](../tests/test_quality.py) repeat the 500 px check and compare advances with ligatures on and off. The adjustment requires kerning. Individual outlines and widths match v0.2.0.

[見本の検査](../scripts/dev/mobile_check.js)では、欧文の分解形、漢字の異体字、軽量版の読み込み失敗と通常版への復帰を確認します。The specimen tests cover decomposed Latin accents, CJK variants, a missing Std font and recovery when switching back to Full.

## 実機とシミュレーション / Devices and browser engines

- **Mac**　Apple Silicon、macOS 27.2.1。[Core Text](../scripts/dev/check_macos.c) に OTF と TTF を直接読み込み、各10,374グリフ、縦組み9字、合字の切り替え、日英混植と4サイズでの描画を確認しました。別のテストでは各書体を検査プロセス内に一時登録し、書体名で該当ファイルを取得してから登録を解除しました。前版 v0.2.0 では実機の Safari 27.2 でローカル配信した通常・軽量 WOFF2 の読み込み、試し書き、日英切替、縦書き、ダーク表示と非収録文字の案内を確認しました。
- **GitHub Actions**　macOS では上記の Core Text 検査を実行します。Windows Server 2025 では [WPF](../scripts/dev/check_windows.ps1) で OTF・TTF を開き、書体名とウェイト、13文字の輪郭を4サイズで確認します。
- **未確認**　v0.2.1 の Safari 実機、Font Book の検証結果とインストール、Windows と iPhone の実機、全アプリでの表示と印刷。小サイズ用の個別ヒンティングはありません。
- **Mac**　On Apple Silicon with macOS 27.2.1, Core Text opened each desktop file directly. Tests checked nine vertical alternates, ligatures on and off, mixed runs without fallback, and rendering at four sizes. An additional process-only test registered each file, resolved the family to the correct path and unregistered it. For v0.2.0, Safari 27.2 loaded both locally served WOFF2 files. Manual checks covered text entry, language and theme changes, vertical writing and missing-character feedback.
- **Hosted runners**　The macOS job runs the same Core Text tests. On Windows Server 2025, Windows Presentation Foundation opens both desktop files and checks family, weight and 13 glyph outlines at four sizes.
- **Open checks**　Safari on hardware for v0.2.1, Font Book validation and installation, Windows and iPhone hardware, app-specific display and printing. The narrow browser tests simulate viewport sizes. The outlines lack per-glyph hints, so small text may render differently across platforms.

## 字形の判断 / Interpreting outline differences

[輪郭検査](../lovelyserif/qa.py)では、輪郭の消失、新たな自己交差、向きの異常、長さのない線分などを調べます。検出した構造上の問題はビルドの検査を失敗させます。

自動加工した文字では、変更前のインク面積に対する画素の差が8％、面積の変化が6％、または外接枠の移動が12単位を超えた場合も記録します。**771字**が一つ以上の基準に該当しました。これは造形の変更を見直すための一覧です。すべてを目視で承認したわけではありません。

Structural checks gate the build. A second set of thresholds highlights visual changes outside individually edited glyphs. A pixel difference above 8% of the original ink, an ink-area change above 6%, or a bounding-box shift above 12 units triggers review. These criteria overlap. The [complete list](../reports/qa.json) has 771 entries. The [illustrated report](../reports/qa.md) includes the first 70 comparisons. Visual review is selective.

[かなの払い / Kana](design/01-kana-exits.png)　·　[縦と横 / Vertical forms](design/02-kana-horizontal-vertical.png)　·　[英字 / Serifs](design/03-latin-feet.png)　·　[合字 / Ligatures](design/04-ligatures-il1-o0.png)

## FontBakery

[Universal · TTF · offline](../reports/fontbakery-universal.txt)　 **0 ERROR · 0 FAIL · 6 WARN · 3 INFO · 38 SKIP · 79 PASS**

オンラインの書体名照合は除外しました。未実行項目を合格数には含めていません。The network name check is excluded. Skipped checks are counted separately.

| 警告 / Warning | 影響と判断 / Interpretation |
|---|---|
| `chws` / `vchw` | 文脈に応じた約物の自動詰めは未対応です。Contextual half-spacing is absent. Applications can opt into `palt` / `vpal` for proportional spacing. |
| Contour count | ℊ・↹・◌ の輪郭数は順に3・2・19で、元書体と一致します。These counts match the corresponding Noto Serif JP glyphs in both desktop formats. |
| File size | 日本語の収録範囲が広く、TTF は約7.24 MB です。For bandwidth-sensitive pages, check the text against Std before using it. |
| Math signs | 英字と和文の記号で幅が異なります。Signs have proportional and fullwidth advances. Use a dedicated math face for aligned equations. |
| Soft hyphen | U+00AD を含みます。Review discretionary hyphens in the target layout engine. |
| Typographic ascender | 和文の基準値は880で、À の上端981を下回ります。Allow line-height and room above accented capitals, especially in clipped boxes. |

[検査の再現 / Reproduce the checks](BUILD.md)　·　[公開手順 / Release process](RELEASING.md)　·　[照合方法 / Verify downloads](../SECURITY.md)
