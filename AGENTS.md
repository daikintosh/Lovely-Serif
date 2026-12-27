# Lovely Serif の開発

このリポジトリは日本語と英語のための明朝体 Lovely Serif（ラブリーセリフ）の開発・配布元です。現在の版は `lovelyserif/__init__.py`、配布版は [GitHub Releases](https://github.com/daikintosh/Lovely-Serif/releases) で確認します。

## 再開するとき

- `git status -sb`、`git branch -avv`、`git log --graph --oneline --all` で作業と履歴を確認します。リモートの各ブランチ、進行中の PR、タグ、配布物、検査状況も照合してください。
- 既存の編集と他の人の作業を保護します。作業ブランチを分け、検証前の変更を公開しません。公開専用の `publish/v*` ブランチを通常の開発に使わないでください。
- [日本語](README.md) と [English](README.en.md)、[検証範囲](docs/QUALITY.md)、[ビルド](docs/BUILD.md)、[公開手順](docs/RELEASING.md)、[セキュリティ](SECURITY.md) を参照します。確認できたことと未確認のことを分けてください。

## 造形と品質の分担

- Claude Code が字形と造形の試作を担当します。Codex が統合、品質、セキュリティ、配布、公開と保守を担当します。作業ファイルを分け、比較見本を添えて引き継ぎます。
- Lovely Serif 89％、[Allo](https://allo.joshpuckett.me/) 11％は造形の目安です。明朝の太細、ウロコ、細い払い、欧文のセリフを保ちます。小さいサイズでの空きと判別性は参考にし、Allo のファイルや輪郭は取り込みません。一律の角丸化を避けます。
- 「ゑ・ヱ・ヹ・㋽」は意図的な除外です。`EXCLUDE_CODEPOINTS` とテストで維持します。
- 代表文字だけでなく日英混植・縦組み・濁点・約物・数字・合字・長音付きラテン文字を確認します。新しいウェイトは太さ、間隔、手作業の編集をウェイトごとに見直します。
- 環境に依存する確認は記録を分けます。OS へのインストールや別サイトの変更は、所有者の明示依頼があるときだけ行います。

## 主なファイル

| 場所 | 内容 |
|---|---|
| `lovelyserif/sources.py`、`coverage.py`、`data/` | 元データの取得元と照合、文字範囲、漢字の検査表 |
| `lovelyserif/config.py`、`build.py` | デザイン値、メタデータ、組み立て、フォントと UFO の生成 |
| `lovelyserif/edits.py`、`ligatures.py` | 個別の字形、縦組み、英字の足、合字5組 |
| `lovelyserif/outline.py`、`geometry.py`、`filters.py` | 3次ベジェの輪郭、接線、角、重なりと太さの処理 |
| `scripts/lab.py` | 少数の文字で試作。例は `python scripts/lab.py --text "かす office" --out tmp/lab/test.ttf` |
| `scripts/qa.py`、`verify.py`、`tests/` | 構造・組版・描画・収録文字・配布物の検査 |
| `sources/LovelySerif-Regular.ufo.zip` | 生成済みの編集用マスター。編集する前に別の場所に展開 |
| `fonts/`、`preview/`、`examples/` | 書体、試し書き、HTML と Next.js の例 |
| `release/`、`scripts/package_release.py` | 配布物の案内、照合表、明示したファイルだけを含む ZIP と単体見本 |

## よくある落とし穴

- マスターの直接編集は自動ビルドに引き継がれません。配布対象の変更はコードに反映し、フルビルドと検査で確かめます。`--quick` の成果物は試作用です。
- 合字は `compose_accented` の後、`design_pass` の前に生成します。アクセント付きラテン文字は Nanum の基本字に合成し、線の太さを合わせます。太さを変えたら送り幅と衝突も確認します。
- 自己交差のある輪郭では角の半径を段階的に縮めます。複雑な入れ子で面積を二重計上しないよう、比較には `lovelyserif/qa.py` の非ゼロ巻き数のラスタ画像を使います。
- 比較画像のファイル名はグリフ ID です。大小文字だけが違う名前は一般的な Mac のボリュームで衝突します。`reports/qa/index.json` が名前との対応表です。
- `preview/template.html` が見本の入力です。生成した HTML、各形式、比較画像、レポート、日英の文書、配布用の照合表を同じ版に揃えます。
- 元フォントと依存関係の取得元、バージョン、ハッシュ、ライセンスを確認します。OFL の著作権表示と予約名の条件を保持し、非公開資料や個人のパスを含めません。
