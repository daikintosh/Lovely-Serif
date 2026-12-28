# 保守と公開 / Maintaining a release

[使い方](../README.md)　·　[English](../README.en.md)　·　[Build](BUILD.md)　·　[Quality](QUALITY.md)　·　[Security](../SECURITY.md)

## 1　版ごとに揃えるもの / Prepare the version

1. `main` と作業中のブランチ、公開済みのタグ、未処理の報告を確認します。リリースごとに作業ブランチを用意します。造形変更は比較見本を残し、前の版と同じサイズで本文と見出しを確認します。
2. `lovelyserif/__init__.py` の版番号と `lovelyserif/config.py` の固定日時・名前・メタデータを更新します。アプリ内の版番号は3桁の小数で表し、`0.2.1` は `0.201` になります。
3. [ビルド手順](BUILD.md)に従い、元データを照合して通常版・軽量版・UFO・見本・レポートを作り直します。意図した変更の範囲を確認後、変更されたマスターは `python scripts/check_master.py --write` で記録します。
4. 日英 README・ZIP 用案内・ビルド手順・検証結果・更新履歴・`release/NOTES.md` を揃えます。画像は `npm run screenshots` で更新します。レビューした配布物に限り `python scripts/package_release.py --record` を実行し、`fonts/SHA256SUMS.txt` と `release/SHA256SUMS.txt` の差分を確認します。
5. 図版・上流ライセンス・依存関係・テストの期待値を含めて差分を確認し、[検査](#checks)を実行します。システムのフォントと同名のファイルを重複登録しないでください。

Start from the current main branch. Inspect open work and previous releases. Give each version a branch and review the visual changes against the previous version. Set the version, build timestamp and metadata. Rebuild from pinned inputs using the [build guide](BUILD.md).

The build regenerates the UFO. Review its contents before recording a changed member digest with `python scripts/check_master.py --write`. Update both languages, all included notices, examples, documentation images, release notes and the changelog. Review each download before recording its new digest with `python scripts/package_release.py --record`. Run the normal, read-only checks again. Never update the manifests just to clear a failed comparison.

## Checks

```sh
python scripts/check_master.py
python scripts/qa.py
python scripts/verify.py
python scripts/package_release.py
python -W error::ResourceWarning -m unittest discover -s tests -v
git diff --check
```

```sh
version=$(python -c 'import lovelyserif; print(lovelyserif.__version__)')
release="dist/v$version"
web=$(mktemp -d)
unzip -q "$release/LovelySerif-Web.zip" -d "$web"
npm ci --ignore-scripts
./node_modules/.bin/playwright install chromium webkit
SPECIMEN="$release/LovelySerif-Specimen.html" WEB_PREVIEW="$web/index.html" npm test
(cd "$web/examples/next" && npm ci --ignore-scripts && npm audit --audit-level=high && npm run build)
```

[Check fonts](../.github/workflows/checks.yml) は読み取り専用です。通常の変更と公開前の `main` で、ファイル検査、元データからの再ビルド、字形比較、ブラウザ、Next.js、macOS と Windows の検査を実行します。依存関係の更新時は、固定したハッシュ・配布元・既知の問題を再確認します。

The read-only workflow checks the committed data and an independent rebuild. It runs on pull requests to main and pushes to main or `codex/**`. Inspect font warnings, browser evidence and native results. Review pinned hashes and upstream advisories on dependency updates. A failed check blocks publication.

On macOS, use the compiler command in [BUILD.md](BUILD.md), then run `tmp/check_macos --process fonts/LovelySerif-Regular.otf fonts/LovelySerif-Regular.ttf` to test temporary registration confined to the test process. On Windows, run `.\scripts\dev\check_windows.ps1` in Windows PowerShell. Record any separate Font Book, Windows desktop or phone tests explicitly.

## 2　公開操作 / Publish

- 検査済みの変更を `main` に統合し、**そのコミットの main 向け Check fonts が成功するまで待ちます**。
- [Publish Lovely Serif](../.github/workflows/release.yml) を `main` で手動実行し、`v0.2.1` のように先頭に v を付けて対象版を指定します。別の方法として、検証済みの `main` と同じコミットに `publish/v0.2.1` 形式のブランチを作成すると、公開処理が始まります。**どちらか一方だけ**を実行します。通常の `main` 更新ではリリースは作成されません。
- 読み取り専用のジョブで5つの検査の成功を確認し、配布物を生成します。独立した証明ジョブで照合表と配布物4点を確認し、GitHub のビルド証明を発行します。公開ジョブだけにリポジトリへの書き込み権限を与えます。同名のタグやリリース、より新しい版があれば公開しません。

Merge the reviewed change, then wait for the successful **main push** run of Check fonts at that exact commit. Use one release trigger. Run **Publish Lovely Serif** manually on `main` with the exact tag, or create the matching `publish/v<version>` branch at that same commit. Creating this branch is a publication request. A normal main push only runs checks.

The read-only job requires successful fonts, mac, next, specimen and windows jobs. It tests and packages the version. A separate job checks the exact subjects and generates [artifact attestations](https://github.com/actions/attest) for the four downloads and the manifest. Only that job can request an identity token. Only the publication job has contents write access. Neither privileged job checks out project code. The publisher verifies main, the file list, digests and notes, then uses [GitHub CLI](https://cli.github.com/manual/gh_release_create) to create a new tag and release. An existing release or tag with the same name, or a higher numeric release, stops this step. Keep actions pinned to full commit IDs as described in [GitHub’s security guidance](https://docs.github.com/en/actions/reference/security/secure-use).

## 3　配布後の確認と修正 / Verify and recover

公開後は5ファイルの証明をリポジトリ、ワークフロー、コミットに照らして検証します。公開したタグとコミットを照合し、ログアウトした状態でも5ファイルを取得できることを確認します。`SHA256SUMS.txt` 自体も該当タグの `release/SHA256SUMS.txt` と照合します。ZIP の展開、オフライン見本、日英リンク、フォント、サンプルを再確認します。

不具合があれば影響範囲と回避策を記録し、以前の確認済みバージョンがある場合は、その版に固定して案内します。最初のリリースであれば使用停止や代替書体を案内します。修正は新しい版として公開します。公開済みのタグの付け替えや同名ファイルの差し替えは行いません。

Check the tag and commit, retrieve all five assets anonymously and compare the downloaded manifest with the tagged copy. Verify the individual downloads. Open the specimen and the extracted examples, then check both sets of links. The last workflow job checks the public digests and verifies each attestation against the repository, release workflow and source commit on a GitHub-hosted runner.

If publishing stops partway through, inspect the tag, any draft and uploaded digests before proceeding. If users are affected, document the scope and workaround. Pin a previous known-good version, or use a fallback face if none exists. Ship the correction under a new version and preserve published tags and files. See [SECURITY.md](../SECURITY.md) for private reports.
