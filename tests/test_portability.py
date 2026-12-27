"""Check portability even when one name shadows another on the current volume."""
import json
from pathlib import Path
import subprocess
import unicodedata
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def normalized(path):
    return unicodedata.normalize("NFD", path).casefold()


def paths():
    if (ROOT / ".git").exists():
        data = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        return data.decode("utf-8").split("\0")[:-1]
    return [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
            if p.is_file() and not set(p.parts).intersection({"node_modules", ".venv", "__pycache__"})]


class Portability(unittest.TestCase):
    def test_distinct_paths(self):
        self.assertEqual(normalized("dir/É.svg"), normalized("dir/e\u0301.SVG"))
        seen = {}
        for path in paths():
            key = normalized(path)
            self.assertNotIn(key, seen, f"{path} clashes with {seen.get(key)}")
            seen[key] = path
            self.assertTrue((ROOT / path).is_file(), path)

    def test_qa_proofs(self):
        folder = ROOT / "reports" / "qa"
        index = json.loads((folder / "index.json").read_text(encoding="utf-8"))
        flagged = json.loads((ROOT / "reports/qa.json").read_text(encoding="utf-8"))
        self.assertEqual(len(index), min(70, len(flagged)))
        self.assertEqual(set(index), {p.name for p in folder.glob("*.svg")})
        self.assertEqual(len(index), len(set(index.values())))
        for file, glyph in index.items():
            self.assertRegex(file, r"^gid[0-9]{5}\.svg$")
            self.assertIn(glyph, flagged)
            root = ET.parse(folder / file).getroot()
            self.assertIn(glyph, " ".join(root.itertext()))
