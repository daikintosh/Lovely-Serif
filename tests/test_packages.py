"""Check what an end user actually receives after downloading a ZIP."""
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from fontTools.ttLib import TTFont

from lovelyserif import config as C
from lovelyserif.checks import FILES, ROOT, validate_names
from scripts import check_master, package_release as release


class Downloads(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.out = Path(temp.name) / "out"
        release.package(cls.out)

    def test_exact_manifest(self):
        self.assertEqual({p.name for p in self.out.iterdir()}, set(release.ASSETS) | {release.DIGESTS})
        self.assertEqual(release.sums(self.out, release.ASSETS), (self.out / release.DIGESTS).read_text())
        self.assertEqual((release.RELEASE / release.DIGESTS).read_bytes(), (self.out / release.DIGESTS).read_bytes())
        self.assertEqual(release.sums(ROOT / "fonts", FILES + ("lovely-serif.css",)),
                         (ROOT / "fonts" / release.DIGESTS).read_text())

    def test_notices_and_clean_filenames(self):
        for kind in release.SETS:
            with ZipFile(self.out / f"LovelySerif-{kind}.zip") as archive:
                paths = archive.namelist()
                validate_names(paths)
                for path in release.NOTICES:
                    self.assertEqual(archive.read(path), (ROOT / path).read_bytes())
                instructions = archive.read("README.txt").decode("utf-8")
                self.assertIn("v" + C.VERSION, instructions)
                self.assertNotIn("{{VERSION}}", instructions)
                self.assertIn("日本語", instructions)
                self.assertIn("English", instructions)
                self.assertFalse(any(part.startswith(".") or part in ("__MACOSX", "node_modules")
                                     for name in paths for part in name.split("/")))

    def test_desktop_zip(self):
        with ZipFile(self.out / "LovelySerif-Desktop.zip") as archive:
            self.assertEqual(set(archive.namelist()), set(release.NOTICES) | set(FILES[:2]) | {"README.txt"})
            for name in FILES[:2]:
                self.assertEqual(archive.read(name), (ROOT / "fonts" / name).read_bytes())

    def test_web_zip(self):
        with ZipFile(self.out / "LovelySerif-Web.zip") as archive:
            for path in (*release.EXAMPLES, "fonts/lovely-serif.css", *("fonts/" + name for name in FILES[2:])):
                self.assertEqual(archive.read(path), (ROOT / path).read_bytes())
            index = archive.read("index.html").decode()
            for name in FILES[2:]:
                self.assertIn("url('fonts/" + name + "')", index)
            self.assertNotIn("../reports/", index)
            for asset in release.ASSETS:
                self.assertIn(C.PROJECT_URL + "/releases/download/v" + C.VERSION + "/" + asset, index)

    def test_source_zip(self):
        with ZipFile(self.out / "LovelySerif-Source.zip") as bundle, ZipFile(check_master.ARCHIVE) as master:
            self.assertEqual(set(bundle.namelist()) - set(master.namelist()),
                             set(release.NOTICES) | {"BUILD.md", "README.txt"})
            for name in master.namelist():
                self.assertEqual(bundle.read(name), master.read(name), name)

    def test_reject_unrelated_directory(self):
        with TemporaryDirectory() as temp:
            item = Path(temp) / "notes.txt"
            item.write_text("keep")
            with self.assertRaises(ValueError):
                release.package(Path(temp))
            self.assertEqual(item.read_text(), "keep")


class PackageGuards(unittest.TestCase):
    def test_preserve_unrelated_checksum_file(self):
        with TemporaryDirectory() as temp:
            out = Path(temp)
            manifest = out / release.DIGESTS
            manifest.write_bytes(b"keep")
            with self.assertRaisesRegex(ValueError, "output directory"):
                release.package(out)
            self.assertEqual(manifest.read_bytes(), b"keep")
            self.assertEqual(list(out.iterdir()), [manifest])

    def test_record_rejects_mixed_versions(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp).resolve()
            (folder / "fonts").mkdir()
            with TTFont(ROOT / "fonts" / FILES[0], recalcTimestamp=False) as font:
                font["head"].fontRevision = C.VERSION_FIXED + 1
                font.save(folder / "fonts" / FILES[0])
            with patch.object(release, "ROOT", folder), patch.object(release, "RELEASE", folder / "release"):
                with self.assertRaisesRegex(ValueError, "Wrong font version"):
                    release.package(folder / "out", record=True)
            self.assertFalse((folder / "fonts" / release.DIGESTS).exists())
            self.assertFalse((folder / "release" / release.DIGESTS).exists())

    def test_detect_mislabeled_fonts(self):
        for destination, source, message in ((FILES[0], FILES[1], "format"), (FILES[3], FILES[2], "glyph counts")):
            with self.subTest(destination=destination), TemporaryDirectory() as temp:
                folder = Path(temp).resolve()
                (folder / "fonts").mkdir()
                for name in FILES:
                    original = source if name == destination else name
                    shutil.copyfile(ROOT / "fonts" / original, folder / "fonts" / name)
                with patch.object(release, "ROOT", folder), self.assertRaisesRegex(ValueError, message):
                    release.validate_fonts()

    def test_reject_unlisted_source_file(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / check_master.ARCHIVE.name
            shutil.copyfile(check_master.ARCHIVE, path)
            with ZipFile(path, "a") as archive:
                release.member(archive, C.PS_NAME + ".ufo/notes.txt", b"local notes")
            with self.assertRaisesRegex(ValueError, "Master files"):
                check_master.fingerprint(path)
