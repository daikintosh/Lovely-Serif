# 検証結果と制限 / Test results and limitations

[日本語](../README.md)　·　[English](../README.en.md)　·　**v0.2.2 · Regular 400**

## どこまで確かめたか / What we checked

| 対象 / Scope | 結果 / Result |
|---|---|
| [通常版 / Full](../reports/coverage.md) | OTF, TTF, WOFF2 · 10,134 code points · 10,374 glyphs · Jōyō 2,136/2,136 · Jinmeiyō 863/863 |
| [軽量版 / Std](../tests/test_quality.py) | WOFF2 · 3,751 code points · 4,169 glyphs · Jōyō 2,136/2,136 · Jinmeiyō 566/863 |
| [ファイル検査 / Integrity](../reports/verification.md) | fontTools + OpenType Sanitizer · 4/4 formats passed |
| [輪郭 / Outlines](../reports/qa.md) | 10,374 glyphs processed · 0 structural flags · 771 visual differences to review |
| [字間 / Spacing](../reports/verification.md) | 2,704 Latin pairs, ligatures off · 0 new collisions vs. Nanum Myeongjo · 42 corrected pairs tested for ink overlap |
| [描画 / Rendering](../reports/verification.md) | 42 characters per desktop format at 12, 15, 16 and 48 px · 1,844 sampled OTF/TTF outlines, worst pixel difference 4.4% |
| [組版 / Layout](../tests/test_quality.py) | Japanese vertical forms, punctuation, composed kana, fullwidth forms, kerning, ligatures, caret positions, fixed-width digits |
| [配布物 / Packages](../tests/test_packages.py) | Font versions and formats, ZIP members, notices, UFO contents, script and style hashes, CRC and SHA-256 |
| [ブラウザ / Browser](../scripts/dev/mobile_check.js) | 22 scenarios across Chromium and WebKit, including both languages, 320–1,440 px widths, offline HTML, unpacked Web ZIP and the HTML example |
| [Next.js](../examples/next/app/layout.js) | Production build on Ubuntu with Node.js 24 · emitted WOFF2 matches the repository file |

日本語の文字数は [常用漢字](../data/joyo.txt) と [人名用漢字](../data/jinmeiyo.txt) の[一覧](../data/README.md)との照合です。通常版にも異体字セレクタ（IVS）はありません。「ゑ・ヱ・ヹ・㋽」は対象外です。人名を印刷する前に、必要な字形と表示が一致するか確認してください。

Coverage is measured against two lists of encoded characters. A name may use another form. No variation sequences are provided. Four characters are deliberately omitted — ゑ, ヱ, ヹ and ㋽. Check names before printing.

### 字間と試し書き / Spacing and specimen

- [日本語の約物](../tests/test_spacing.py)　横826組と縦868組を4形式で検査しました。`chws`・`vchw` が有効な場合、対象の組み合わせの送りは合計1.5 em で、外接枠が接触しません。試し書きでは、横書きで `palt`、縦書きで `vpal` を選ぶと同方向の自動詰めを解除します。
- [縦位置](../tests/test_vertical_metrics.py)　OTF の `VORG` を基準に、TTF・通常版 WOFF2 の各10,374グリフと軽量版 WOFF2 の全4,169グリフで縦書きの原点と送りが一致します。三次曲線から二次曲線に変換した後の上端を使い、変換による原点の差を解消しました。
- [欧文](../tests/test_quality.py)　`f`・合字 `ff` と後続21文字の42組を、カーニング有効・500 px で検査します。数式記号6字は標準で1 em、`palt` を指定すると従来の幅です。改行位置を示す [U+00AD](https://www.unicode.org/reports/tr14/#SoftHyphen) を通常のハイフンに割り当てるのをやめました。U+002D、U+2010、U+2011 の表示用グリフと漢字の収録範囲は維持しています。

Across four formats, [contextual spacing tests](../tests/test_spacing.py) check 826 horizontal and 868 vertical combinations per font. Each trimmed pair advances 1.5 em with positive clearance. The specimen switches off contextual trimming when using proportional spacing in the same direction. The [vertical tests](../tests/test_vertical_metrics.py) compare every origin and advance with the OTF master, including alternate glyphs.

The [Latin tests](../tests/test_quality.py) check 42 pairs beginning with `f` or the `ff` ligature for overlapping ink at 500 px with kerning enabled. Six operators share the default one-em grid and retain their previous widths under `palt`. U+00AD is a discretionary line-break control. The layout engine handles it. The visible hyphens U+002D, U+2010 and U+2011 remain available.

[見本の検査](../scripts/dev/mobile_check.js)では、欧文の分解形、漢字の異体字、軽量版の読み込み失敗と通常版への復帰を確認します。The specimen tests cover decomposed Latin accents, CJK variants, a missing Std font and recovery when switching back to Full.

## 実機とシミュレーション / Devices and browser engines

- **Mac**　Apple Silicon、macOS 27.2.1。[Core Text](../scripts/dev/check_macos.c) に OTF と TTF を直接読み込み、各10,374グリフ、縦組み9字、合字の切り替え、日英混植と4サイズでの描画を確認しました。別のテストでは各書体を検査プロセス内に一時登録し、書体名で該当ファイルを取得してから登録を解除しました。WKWebView で単体見本と展開した Web 版の動作を確認しました。v0.2.0 では実機の Safari 27.2 でローカル配信した通常・軽量 WOFF2 の読み込み、試し書き、日英切替、縦書き、ダーク表示と非収録文字の案内を確認しました。
- **GitHub Actions**　macOS では上記の Core Text 検査を実行します。Windows Server 2025 では [WPF](../scripts/dev/check_windows.ps1) で OTF・TTF を開き、書体名とウェイト、13文字の輪郭を4サイズで確認します。
- **未確認**　v0.2.2 の Safari 実機、Font Book の検証結果とインストール、Windows と iPhone の実機、全アプリでの表示と印刷。小サイズ用の個別ヒンティングはありません。
- **Mac**　On Apple Silicon with macOS 27.2.1, Core Text opened each desktop file directly. Tests checked nine vertical alternates, ligatures on and off, mixed runs without fallback, and rendering at four sizes. An additional process-only test registered each file, resolved the family to the correct path and unregistered it. WKWebView loaded the standalone specimen and the extracted Web example offline. For v0.2.0, Safari 27.2 loaded both locally served WOFF2 files. Manual checks covered text entry, language and theme changes, vertical writing and missing-character feedback.
- **Hosted runners**　The macOS job runs the same Core Text tests. On Windows Server 2025, Windows Presentation Foundation opens both desktop files and checks family, weight and 13 glyph outlines at four sizes.
- **Open checks**　Safari on hardware for v0.2.2, Font Book validation and installation, Windows and iPhone hardware, app-specific display and printing. The narrow browser tests simulate viewport sizes. The outlines lack per-glyph hints, so small text may render differently across platforms.

## 字形の判断 / Interpreting outline differences

[輪郭検査](../lovelyserif/qa.py)では、輪郭の消失、新たな自己交差、向きの異常、長さのない線分などを調べます。検出した構造上の問題はビルドの検査を失敗させます。

自動加工した文字では、変更前のインク面積に対する画素の差が8％、面積の変化が6％、または外接枠の移動が12単位を超えた場合も記録します。**771字**が一つ以上の基準に該当しました。これは造形の変更を見直すための一覧です。すべてを目視で承認したわけではありません。

Structural checks gate the build. A second set of thresholds highlights visual changes outside individually edited glyphs. A pixel difference above 8% of the original ink, an ink-area change above 6%, or a bounding-box shift above 12 units triggers review. These criteria overlap. The [complete list](../reports/qa.json) has 771 entries. The [illustrated report](../reports/qa.md) includes the first 70 comparisons. Visual review is selective.

[かなの払い / Kana](design/01-kana-exits.png)　·　[縦と横 / Vertical forms](design/02-kana-horizontal-vertical.png)　·　[英字 / Serifs](design/03-latin-feet.png)　·　[合字 / Ligatures](design/04-ligatures-il1-o0.png)

## FontBakery

[Universal · TTF · offline](../reports/fontbakery-universal.txt)　 **0 ERROR · 0 FAIL · 3 WARN · 3 INFO · 38 SKIP · 82 PASS**

オンラインの書体名照合は除外しました。未実行項目を合格数には含めていません。The network name check is excluded. Skipped checks are counted separately.

FontBakery の警告は3件です。検査を除外せず、[警告の種類と件数を照合](../lovelyserif/checks.py)します。新しい種類や同じ検査での重複した結果があれば公開処理を止めます。The three advisories below remain visible. An unreviewed warning or a mismatch between the reported count and the check names blocks release.

| 警告 / Warning | 判断と追加検査 / Decision and checks |
|---|---|
| `typoascender_exceeds_Agrave` | [OpenType の和文縦組み仕様](https://learn.microsoft.com/en-us/typography/opentype/spec/os2#stypoascender)に合わせて仮想ボディを −120〜880 に保ちます。À の上端981と Å の上端1,009 は `hhea` と Windows の上限1,151に収まります。The CJK em box agrees with BASE and VORG. [Core Text](../scripts/dev/check_macos.c) checks two lines of mixed text and two vertical columns. Avoid clipping the line box above accented capitals. |
| `contour_count` | ℊ・↹・◌ の輪郭数は順に3・2・19。元書体と同じです。[描画比較](../tests/test_cjk_scope.py)で字形を確認します。The OTF matches pinned Noto Serif JP at 256 px. TTF and Full WOFF2 must stay within a 2% pixel difference. |
| `file_size` | 通常版 TTF は約7.21 MB です。全グリフを保ち、二次曲線から正確に復元できる中点だけ省略しました。The TTF exceeds FontBakery’s generic 1 MB recommendation. For limited bandwidth, consider the 0.84 MB Std WOFF2 after checking coverage. [Size tests](../tests/test_cjk_scope.py) cover all four formats. |

[検査の再現 / Reproduce the checks](BUILD.md)　·　[公開手順 / Release process](RELEASING.md)　·　[照合方法 / Verify downloads](../SECURITY.md)
