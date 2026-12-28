"""Exercise the release shell with a local gh substitute and no credentials."""
import hashlib
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

import yaml

from lovelyserif import config as C
from lovelyserif.checks import ROOT, sha256
from scripts.package_release import ASSETS, DIGESTS

MOCK = r'''
gh() {
  if [[ "$1" == api ]]; then
    case "$2" in
        */git/ref/heads/main) echo "$MAIN" ;;
        */git/matching-refs/tags/*) echo "$REFS" ;;
        */releases) echo "$PREVIOUS" ;;
        */actions/workflows/checks.yml/runs\?*) echo "$CHECKS" ;;
        */actions/runs/123/jobs\?filter=latest) echo "$JOBS" ;;
        *) return 33 ;;
    esac
  elif [[ "$1" == release && "$2" == create ]]; then
    printf '%s\n' "$@" > "$RUNNER_TEMP/call"
  elif [[ "$1" == release && "$2" == view ]]; then
    test -s "$RUNNER_TEMP/call"
  else
    return 34
  fi
}
readonly -f gh
'''


@unittest.skipUnless(shutil.which("bash") and shutil.which("sha256sum"), "requires bash and sha256sum")
class ReleaseGuards(unittest.TestCase):
    def setUp(self):
        root = TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.temp = Path(root.name)
        self.folder = self.temp / "ship"
        self.folder.mkdir()
        self.call = self.temp / "call"
        self.manifest = self.folder / DIGESTS
        self.notes = self.folder / "NOTES.md"
        self.notes.write_text("Example release\n", encoding="utf-8")
        lines = []
        for name in sorted(ASSETS):
            sample = name.encode()
            (self.folder / name).write_bytes(sample)
            lines.append(f"{hashlib.sha256(sample).hexdigest()}  {name}\n")
        self.manifest.write_text("".join(lines), encoding="ascii")
        workflow = ROOT / ".github/workflows/release.yml"
        jobs = yaml.load(workflow.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)["jobs"]
        self.attest = jobs["attest"]["steps"][1]["run"]
        self.publish = jobs["publish"]["steps"][-1]["run"]
        self.verify = jobs["verify"]["steps"][0]["run"]
        self.env = {
            "PATH": "/bin:/sbin:/usr/bin:/usr/sbin",
            "RUNNER_TEMP": str(self.temp),
            "GITHUB_REPOSITORY": "test/example", "GH_REPO": "test/example",
            "GITHUB_SHA": "a" * 40, "MAIN": "a" * 40,
            "EXPECTED": sha256(self.manifest), "NOTES": sha256(self.notes),
            "TAG": "v" + C.VERSION, "REFS": "", "PREVIOUS": "", "CHECKS": "123",
            "JOBS": "fonts,mac,next,specimen,windows",
        }

    def execute(self, script, **changes):
        return subprocess.run(["/bin/bash", "-c", MOCK + script], cwd=self.folder,
                              env=self.env | changes, text=True, capture_output=True, timeout=10)

    def test_requires_passing_main(self):
        self.assertEqual(self.execute(self.verify).returncode, 0)
        for status in ("failure", "cancelled", "null", ""):
            self.assertNotEqual(self.execute(self.verify, CHECKS=status).returncode, 0)
        self.assertNotEqual(self.execute(self.verify, MAIN="b" * 40).returncode, 0)
        for jobs in ("fonts,mac,next,specimen", "mac,next,specimen,windows", ""):
            self.assertNotEqual(self.execute(self.verify, JOBS=jobs).returncode, 0)
        self.assertFalse(self.call.exists())

    def test_attest_only_reviewed_subjects(self):
        result = self.execute(self.attest)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotEqual(self.execute(self.attest, EXPECTED="0" * 64).returncode, 0)
        (self.folder / ASSETS[0]).write_bytes(b"wrong")
        self.assertNotEqual(self.execute(self.attest).returncode, 0)
        self.manifest.write_bytes(self.manifest.read_bytes().replace(b"LovelySerif-Web.zip", b"Other.zip"))
        self.assertNotEqual(self.execute(self.attest, EXPECTED=sha256(self.manifest)).returncode, 0)
        self.assertFalse(self.call.exists())

    def test_numeric_order_and_exact_tag_match(self):
        result = self.execute(self.publish, TAG="v1.2.10", PREVIOUS="v1.2.9", REFS="refs/tags/v1.2.100")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.call.exists())

    def test_exact_download_list(self):
        result = self.execute(self.publish)
        self.assertEqual(result.returncode, 0, result.stderr)
        args = self.call.read_text().splitlines()
        self.assertEqual(args[:8], ["release", "create", self.env["TAG"], *sorted(ASSETS), DIGESTS])
        self.assertEqual(args[args.index("--target") + 1], self.env["GITHUB_SHA"])
        self.assertNotIn("--clobber", args)

    def test_rejects_unreviewed_uploads(self):
        def blocked(**changes):
            self.assertNotEqual(self.execute(self.publish, **changes).returncode, 0)
            self.assertFalse(self.call.exists())

        blocked(MAIN="b" * 40)
        blocked(REFS="refs/tags/" + self.env["TAG"])
        blocked(TAG="v1.2.9", PREVIOUS="v1.2.10")
        blocked(PREVIOUS="v999.0.0")
        blocked(PREVIOUS="v0.0.1\n" + self.env["TAG"])
        blocked(TAG="v0.beta")
        blocked(EXPECTED="0" * 64)
        blocked(NOTES="0" * 64)
        original = self.manifest.read_bytes()
        self.manifest.write_bytes(original.replace(b"LovelySerif-Web.zip", b"Other.zip"))
        blocked(EXPECTED=sha256(self.manifest))
        self.manifest.write_bytes(original)
        asset = self.folder / ASSETS[0]
        asset.write_bytes(b"wrong")
        blocked()
        asset.unlink()
        blocked()
