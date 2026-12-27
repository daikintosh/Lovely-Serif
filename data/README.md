# 漢字の照合表 / Kanji checklists

常用漢字 2,136 字と人名用漢字 863 字を Unicode の符号位置順に並べた検査用データです。
通常版では両方、軽量版では常用漢字全体を検査します。戸籍のあらゆる異体字には対応していません。

Both UTF-8 lists are extracted from `Unihan_OtherMappings.txt` in
[Unicode 17.0.0 Unihan](https://www.unicode.org/Public/17.0.0/ucd/Unihan.zip)
and sorted by code point. See [UAX #38](https://www.unicode.org/reports/tr38/#kJoyoKanji)
and the [2010 Jōyō table](https://www.bunka.go.jp/kokugo_nihongo/sisaku/joho/joho/kijun/naikaku/kanji/).
These tests cover specific code points, not every name variant or variation sequence.

- `joyo.txt` selects the 2,136 entries where `kJoyoKanji` is `2010`, including 𠮟 剝 頰 塡.
  The four compatibility spellings 叱 剥 頬 填 are checked separately.
- `jinmeiyo.txt` selects all 863 entries with `kJinmeiyoKanji`.

From the repository root, run `python scripts/kanji_lists.py /path/to/Unihan.zip` to compare
or add `--write` to regenerate. The script checks the source archive's SHA-256 first.
The lists are distributed under the [Unicode License v3](UNICODE-LICENSE.txt).
The earlier Jōyō checklist was sourced from [kanji-data](https://github.com/davidluzgouveia/kanji-data).
Both current lists are produced directly from Unihan.
