# セキュリティ / Security

## 配布物の確認

[Lovely Serif の公式ページ](https://github.com/daikintosh/Lovely-Serif)から入手してください。セキュリティ修正は最新の正式版を対象にし、版番号を上げて公開します。

Mac で Desktop だけを確認する場合は、ダウンロード先で次のコマンドを実行します。表示された64桁を、その版の [SHA256SUMS.txt](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.2/release/SHA256SUMS.txt) の `LovelySerif-Desktop.zip` の行と照合します。

```sh
shasum -a 256 LovelySerif-Desktop.zip
```

Windows PowerShell では `Get-FileHash .\LovelySerif-Desktop.zip -Algorithm SHA256`、Linux では `sha256sum LovelySerif-Desktop.zip` を使えます。他の配布物はファイル名を置き換えます。4ファイルすべてと照合表を同じフォルダに置いた場合は、Mac で `shasum -a 256 -c SHA256SUMS.txt` が使えます。

一致しなければ開かずに、配布元と版番号を確認してください。照合で分かるのは、保存した内容が比較先と同じかどうかです。チェックサムだけでは、作成元は分かりません。

### 配布元も確かめる

v0.2.2 の5ファイルには GitHub のビルド証明があります。[GitHub CLI](https://cli.github.com/manual/gh_attestation_verify) にログインした状態で、確認したいファイルがあるフォルダから実行します。コマンドは Mac と Linux 用です。ファイル名は置き換えられます。

```sh
repo=daikintosh/Lovely-Serif
commit=$(gh api "repos/$repo/commits/v0.2.2" --jq .sha) &&
gh attestation verify LovelySerif-Desktop.zip --repo "$repo" \
  --signer-workflow "$repo/.github/workflows/release.yml" \
  --source-digest "$commit" --deny-self-hosted-runners
```

指定したコミットの公開処理が証明したファイルと一致するかを検査します。ZIP は展開前に確認してください。v0.2.0 にはこの証明がありません。

## 報告方法

- 公開できる表示上の不具合は [Issues](https://github.com/daikintosh/Lovely-Serif/issues/new/choose) へ。個人情報を含まない短い例と、版番号・形式・環境を添えてください。
- セキュリティに関する非公開の情報は、GitHub の [Security](https://github.com/daikintosh/Lovely-Serif/security) に「Report a vulnerability」が表示される場合はそこから送ってください。表示されない場合は、Issue に「非公開の連絡先を希望」とだけ書き、連絡方法の案内をお待ちください。詳細・再現ファイル・鍵・個人情報は公開しないでください。

## Verify a download

Use the download links on the [Lovely Serif project page](https://github.com/daikintosh/Lovely-Serif). Security fixes target the current stable version and ship under a new version number.

Compare the SHA-256 of the file you downloaded with its entry in the [versioned manifest for v0.2.2](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.2/release/SHA256SUMS.txt). Use the macOS command above, `sha256sum LovelySerif-Desktop.zip` on Linux, or `Get-FileHash .\LovelySerif-Desktop.zip -Algorithm SHA256` in PowerShell. Substitute the exact filename for other assets.

If the values differ, leave the file closed and check the source and version. A matching digest verifies that you have the same bytes as the reference. A checksum alone cannot identify the producer.

### Verify provenance

All five v0.2.2 downloads carry [GitHub artifact attestations](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations). With an authenticated [GitHub CLI](https://cli.github.com/manual/gh_attestation_verify), use the shell commands above on macOS or Linux. Change the filename for another download. Check the original archive before extracting it.

The command checks that the file matches a digest attested by this repository’s release workflow at the tagged commit on a GitHub-hosted runner. It cannot establish that a font is free of defects. These attestations are unavailable for v0.2.0.

## Report a problem

Use [Issues](https://github.com/daikintosh/Lovely-Serif/issues/new/choose) for ordinary display problems. Include the version, file format, platform and a short public example.

For sensitive reports, use **Report a vulnerability** on the [Security tab](https://github.com/daikintosh/Lovely-Serif/security) if available. If that option is absent, open an issue requesting a private contact channel and wait for instructions. Keep vulnerability details, test files, credentials and personal data out of public issues.

[公開手順 / Release process](docs/RELEASING.md)　·　[検査範囲 / Test coverage](docs/QUALITY.md)
