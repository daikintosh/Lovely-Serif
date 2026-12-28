"""Catch stale release links, version drift and unsafe publication defaults."""
import unittest
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt
import yaml

from lovelyserif import config as C
from lovelyserif.checks import ROOT
from scripts.package_release import ASSETS, DIGESTS

TAG = "v" + C.VERSION
DOWNLOAD = f"{C.PROJECT_URL}/releases/download/{TAG}/"
DOCS = ("README.md", "README.en.md", "SECURITY.md", "CHANGELOG.md", "AGENTS.md",
        "data/README.md", "docs/BUILD.md", "docs/QUALITY.md", "docs/RELEASING.md",
        "release/NOTES.md", "reports/verification.md", "reports/qa.md")


def links(source):
    for block in MarkdownIt().enable("table").parse(source):
        for item in block.children or []:
            if item.type == "link_open":
                yield item.attrGet("href")
            if item.type == "image":
                yield item.attrGet("src")


class Documentation(unittest.TestCase):
    def test_getting_started(self):
        pages = [(ROOT / name).read_text(encoding="utf-8")
                 for name in ("README.md", "README.en.md", "release/NOTES.md")]
        expected = {DOWNLOAD + file for file in ASSETS + (DIGESTS,)}
        self.assertEqual({link for link in links(pages[2]) if "/releases/" in link}, expected)
        self.assertIn(C.PROJECT_URL, set(links(pages[2])))
        stable = {f"{C.PROJECT_URL}/releases/latest/download/{file}" for file in ASSETS + (DIGESTS,)}
        for page in pages[:2]:
            self.assertEqual({link for link in links(page) if "/releases/" in link}, stable)
            self.assertIn("fonts/lovely-serif.css", page)
            self.assertIn('class="lovely-serif"', page)
            self.assertIn("lovely-serif-std", page)
            self.assertIn("npm ci --ignore-scripts", page)
            self.assertIn("npm run dev", page)
            self.assertIn("https://hirayamadaiki.com/", page)
            self.assertIn("https://x.com/daikintosh_10k", page)
            self.assertIn("566 / 863", page)
        self.assertIn("README.en.md", set(links(pages[0])))
        self.assertIn("README.md", set(links(pages[1])))

    def test_link_targets(self):
        for name in DOCS:
            doc = ROOT / name
            for target in links(doc.read_text(encoding="utf-8")):
                with self.subTest(doc=name, target=target):
                    url = urlsplit(target)
                    self.assertIn(url.scheme, ("", "https"))
                    if target.startswith((C.PROJECT_URL + "/tree/", C.PROJECT_URL + "/blob/")):
                        kind, ref, *path = target[len(C.PROJECT_URL) + 1:].split("/")
                        self.assertEqual(ref, TAG)
                        dest = ROOT.joinpath(*path)
                    elif url.scheme or not url.path:
                        continue
                    else:
                        self.assertFalse(url.netloc)
                        dest = doc.parent / unquote(url.path)
                    dest = dest.resolve()
                    self.assertTrue(dest.is_relative_to(ROOT) and dest.exists(), target)
                    cursor = ROOT
                    for part in dest.relative_to(ROOT).parts:
                        self.assertIn(part, {entry.name for entry in cursor.iterdir()})
                        cursor /= part

    def test_action_permissions(self):
        folder = ROOT / ".github/workflows"
        actions = sorted(folder.glob("*.y*ml"))
        self.assertEqual([p.stem for p in actions], ["checks", "release"])
        for path in actions:
            workflow = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
            self.assertEqual(workflow["permissions"], {"contents": "read"})
            self.assertNotIn("pull_request_target", workflow["on"])
            for name, job in workflow["jobs"].items():
                privileged = path.stem == "release" and name in {"publish", "attest"}
                permissions = job.get("permissions", workflow["permissions"])
                if (path.stem, name) == ("release", "attest"):
                    self.assertEqual(job["needs"], "verify")
                    self.assertEqual(permissions, {"contents": "read", "attestations": "write", "id-token": "write"})
                    step = job["steps"][-1]
                    self.assertTrue(step["uses"].startswith("actions/attest@"))
                    self.assertEqual(sorted(step["with"]["subject-path"].splitlines()),
                                     sorted("ship/" + f for f in ASSETS + (DIGESTS,)))
                elif (path.stem, name) == ("release", "publish"):
                    self.assertEqual(job["needs"], ["verify", "attest"])
                    self.assertEqual(permissions, {"contents": "write"})
                elif (path.stem, name) == ("release", "download"):
                    self.assertEqual(permissions, {"contents": "read", "attestations": "read"})
                    for flag in ("gh attestation verify", "--signer-workflow", "--source-digest", "--deny-self-hosted-runners"):
                        self.assertIn(flag, job["steps"][-1]["run"])
                else:
                    self.assertEqual(set(permissions.values()), {"read"})
                for step in job["steps"]:
                    if "uses" in step:
                        action = step["uses"]
                        self.assertRegex(action, r"^actions/[\w-]+@[0-9a-f]{40}$")
                        if action.startswith("actions/checkout@"):
                            self.assertFalse(privileged)
                            self.assertEqual(step["with"]["persist-credentials"], "false")
