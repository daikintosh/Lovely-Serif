# Lovely Serif をビルドする / Build from source

**v0.2.0 · Regular 400**　[GitHub](https://github.com/daikintosh/Lovely-Serif) · [Release](https://github.com/daikintosh/Lovely-Serif/releases/tag/v0.2.0)

フォントを使うだけならビルドは不要です。デスクトップ用と Web 用の ZIP は上の Release から入手できます。
編集用の配布物には UFO 3 のマスターを収録しています。作業用にコピーしてから開いてください。
ビルドは毎回、このマスターを元データとコードから作り直します。UFO の直接編集は自動で反映されません。

For installation, use the Desktop or Web ZIP. The Source ZIP contains a UFO 3 master with outlines, widths, vertical metrics and kerning. Save a working copy before editing. The build recreates the master from the pinned upstream fonts and Python code. It assembles the OpenType layout tables separately. Exporting the UFO in an editor will not reproduce the complete font.

## 1　環境 / Environment

CPython 3.12、Git。固定済みの Python パッケージは macOS の Apple Silicon・Intel と Linux の x86-64 向けです。実際にビルドを確認したのは Apple Silicon と Ubuntu x86-64 です。ブラウザ検査と Next.js の例には Node.js 24 と npm を使います。

Use a fresh clone with CPython 3.12 and Git. The locked wheel hashes cover macOS on Apple Silicon and Intel, plus glibc Linux on x86-64. The tested build targets are Apple Silicon and Ubuntu x86-64. Node.js 24 and npm are needed only for the browser tests and the Next.js example.

```sh
git clone --branch v0.2.0 --single-branch https://github.com/daikintosh/Lovely-Serif.git
cd Lovely-Serif
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: --require-hashes -r requirements.txt
python -m pip check
```

## 2　再生成 / Rebuild

```sh
python scripts/build.py --fetch
python scripts/check_master.py
python scripts/make_webfonts.py
python scripts/make_preview.py
python scripts/make_preview.py --standalone
python scripts/qa.py
python scripts/verify.py
python -m unittest discover -s tests -v
python scripts/package_release.py
```

- `--fetch` は Nanum Myeongjo Regular と Noto Serif JP Regular を取得し、SHA-256 が一致したものだけを `sources/upstream/` に保存します。検証済みのファイルがそろえば `--fetch` を省略できます。ネットワークに接続できない場合は同じ2ファイルを手動配置してください。
- `fonts/` にデスクトップ版、通常・軽量 WOFF2 と CSS、`sources/` に UFO ZIP、`reports/` に検査結果、`dist/v0.2.0/` に配布物を出力します。`preview/index.html` は自動生成です。見本は `preview/template.html` を編集します。
- `--quick` は TTF のみです。手元の試作でだけ使い、配布前には上記の一式を実行してください。試作を分ける例は `python scripts/lab.py --text "かす office" --out tmp/lab/test.ttf` です。
- 配布用のコードは `lovelyserif/edits.py` と `lovelyserif/ligatures.py` で個別の調整を行います。`lovelyserif/build.py` がフォントを構成し、`scripts/make_webfonts.py` が軽量版を作ります。

The first command retrieves only the two Regular inputs and checks their SHA-256 digests against `lovelyserif/sources.py`. Omit `--fetch` after caching them, or put verified files into `sources/upstream/` manually. The build writes the desktop and web formats to `fonts/`. It exports the master to `sources/` and the evidence to `reports/`. The packaging script checks the reviewed digests before updating `dist/v0.2.0/`.

Edit `preview/template.html` to change the specimen. For a small experiment, use `python scripts/lab.py --text "かす office" --out tmp/lab/test.ttf`. The full build with `--quick` writes only the TTF, so run the complete sequence again before distributing anything.

## 3　ブラウザと Mac / Browsers and Mac

```sh
npm ci --ignore-scripts
./node_modules/.bin/playwright install chromium webkit
npm test
npm run screenshots
```

Linux の新規環境では Playwright がシステムライブラリを必要とすることがあります。GitHub Actions での手順は [checks.yml](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.0/.github/workflows/checks.yml) を参照してください。
The browser tests serve only the specimen and example assets on a temporary loopback server. They also exercise the standalone file offline. The screenshot command refreshes the documentation images.

macOS では Xcode Command Line Tools を使い、次のテストを実行できます。OS へのフォント登録は行いません。
On macOS, run this Core Text test with the Xcode Command Line Tools. It reads the fonts directly without installing them.

```sh
mkdir -p tmp
clang -Wall -Wextra -Werror -fno-modules \
  -framework CoreFoundation -framework CoreGraphics -framework CoreText \
  scripts/dev/check_macos.c -o tmp/check_macos
tmp/check_macos fonts/LovelySerif-Regular.otf fonts/LovelySerif-Regular.ttf
```

## 4　照合 / Verification

```sh
(cd fonts && shasum -a 256 -c SHA256SUMS.txt)
(cd dist/v0.2.0 && shasum -a 256 -c SHA256SUMS.txt)
```

Linux では `sha256sum -c` も使えます。差異が出たら入力、依存関係、バージョン、配布物の順に調べてください。通常の再現テストでは照合表を上書きしません。
Linux users can also run `sha256sum -c`. Investigate any differences in inputs, dependencies, release version and outputs before updating a manifest. The UFO member digest ignores ZIP timestamps and compression, while the published download checksums cover every byte.

[保守と次のリリース / Maintenance](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.0/docs/RELEASING.md) · [検査範囲 / Quality](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.0/docs/QUALITY.md)
