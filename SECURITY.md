# セキュリティ / Security

## 配布物の確認

[公式リリース](https://github.com/daikintosh/Lovely-Serif/releases/latest)から入手してください。セキュリティ修正は最新の正式版を対象にし、版番号を上げて公開します。

Mac で Desktop だけを確認する場合は、ダウンロード先で次のコマンドを実行します。表示された64桁を、その版の [SHA256SUMS.txt](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.0/release/SHA256SUMS.txt) の `LovelySerif-Desktop.zip` の行と照合します。

```sh
shasum -a 256 LovelySerif-Desktop.zip
```

Windows PowerShell では `Get-FileHash .\LovelySerif-Desktop.zip -Algorithm SHA256`、Linux では `sha256sum LovelySerif-Desktop.zip` を使えます。他の配布物はファイル名を置き換えます。4ファイルすべてと照合表を同じフォルダに置いた場合は、Mac で `shasum -a 256 -c SHA256SUMS.txt` が使えます。

一致しなければ開かずに、配布元と版番号を確認してください。照合で分かるのは、保存した内容が比較先と同じかどうかです。照合表は電子署名ではありません。

## 報告方法

- 公開できる表示上の不具合は [Issues](https://github.com/daikintosh/Lovely-Serif/issues/new/choose) へ。個人情報を含まない短い例と、版番号・形式・環境を添えてください。
- セキュリティに関する非公開の情報は、GitHub の [Security](https://github.com/daikintosh/Lovely-Serif/security) に「Report a vulnerability」が表示される場合はそこから送ってください。表示されない場合は、Issue に「非公開の連絡先を希望」とだけ書き、連絡方法の案内をお待ちください。詳細・再現ファイル・鍵・個人情報は公開しないでください。

## Verify a download

Get the [latest official release](https://github.com/daikintosh/Lovely-Serif/releases/latest). Security fixes target the current stable version and ship under a new version number.

Compare the SHA-256 of the file you downloaded with its entry in the [versioned manifest for v0.2.0](https://github.com/daikintosh/Lovely-Serif/blob/v0.2.0/release/SHA256SUMS.txt). Use the macOS command above, `sha256sum LovelySerif-Desktop.zip` on Linux, or `Get-FileHash .\LovelySerif-Desktop.zip -Algorithm SHA256` in PowerShell. Substitute the exact filename for other assets.

If the values differ, leave the file closed and check the source and version. A matching digest verifies that you have the same bytes as the reference. The manifest is unsigned.

## Report a problem

Use [Issues](https://github.com/daikintosh/Lovely-Serif/issues/new/choose) for ordinary display problems. Include the version, file format, platform and a short public example.

For sensitive reports, use **Report a vulnerability** on the [Security tab](https://github.com/daikintosh/Lovely-Serif/security) if available. If that option is absent, open an issue requesting a private contact channel and wait for instructions. Keep vulnerability details, test files, credentials and personal data out of public issues.

[公開手順 / Release process](docs/RELEASING.md)　·　[検査範囲 / Test coverage](docs/QUALITY.md)
