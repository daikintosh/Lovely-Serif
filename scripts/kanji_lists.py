"""Regenerate both character checklists from a local, verified Unihan release."""
from pathlib import Path
import argparse
import hashlib
import zipfile

DIGEST = "f7a48b2b545acfaa77b2d607ae28747404ce02baefee16396c5d2d7a8ef34b5e"
DATA = Path(__file__).resolve().parents[1] / "data"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("archive", type=Path, help="Unicode 17.0.0 Unihan.zip")
    ap.add_argument("--write", action="store_true", help="Update the local checklists")
    args = ap.parse_args()
    with args.archive.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != DIGEST:
            raise SystemExit("Unexpected Unihan archive")
        with zipfile.ZipFile(handle) as z:
            lines = z.read("Unihan_OtherMappings.txt").decode("utf-8").splitlines()
    values = {"kJoyoKanji": set(), "kJinmeiyoKanji": set()}
    for line in lines:
        if not line.startswith("U+"):
            continue
        cp, key, value = line.split("\t", 2)
        if key in values and (key != "kJoyoKanji" or value == "2010"):
            values[key].add(int(cp[2:], 16))
    for key, filename, expected in (("kJoyoKanji", "joyo.txt", 2136), ("kJinmeiyoKanji", "jinmeiyo.txt", 863)):
        if len(values[key]) != expected:
            raise SystemExit(f"Unexpected count for {key}")
        data = "".join(map(chr, sorted(values[key]))) + "\n"
        path = DATA / filename
        if args.write:
            path.write_text(data, encoding="utf-8")
        if path.read_text(encoding="utf-8") != data:
            raise SystemExit(f"Stale checklist: {filename}")
        print(f"{key} OK ({expected})")


if __name__ == "__main__":
    main()
