"""Fetch and verify the upstream fonts (SIL OFL 1.1)."""
from __future__ import annotations

import hashlib
import os
import re
import sys
import tempfile
import urllib.request
from pathlib import Path

SOURCES = {
    "NanumMyeongjo-Regular.ttf": {
        "url": "https://raw.githubusercontent.com/google/fonts/88c1e20fc00d7119afe4d4be3227cf3853ede956/ofl/nanummyeongjo/NanumMyeongjo-Regular.ttf",
        "sha256": "7ed9e8653a8ed04285d51dc343ffea6eb3d9c73afc27383ea8929ee4ffd03205",
        "license": "licenses/OFL-NanumMyeongjo.txt",
    },
    "NanumMyeongjo-Bold.ttf": {
        "url": "https://raw.githubusercontent.com/google/fonts/88c1e20fc00d7119afe4d4be3227cf3853ede956/ofl/nanummyeongjo/NanumMyeongjo-Bold.ttf",
        "sha256": "bc9ed8e60d93fe6db054b8fb988481b625f2eef8cb2317ad0e9834681b8fe3f3",
        "license": "licenses/OFL-NanumMyeongjo.txt",
    },
    "NotoSerifJP-Regular.otf": {
        "url": "https://raw.githubusercontent.com/notofonts/noto-cjk/9b0f1436e455d902de067a2501422e5dc71ad16b/Serif/SubsetOTF/JP/NotoSerifJP-Regular.otf",
        "sha256": "2c9a12dbd4f2408c4610c7ee84a108b62d7236c3775baed618c64d9cb44b2f04",
        "license": "licenses/OFL-NotoSerifCJK.txt",
    },
    "NotoSerifJP-Medium.otf": {
        "url": "https://raw.githubusercontent.com/notofonts/noto-cjk/9b0f1436e455d902de067a2501422e5dc71ad16b/Serif/SubsetOTF/JP/NotoSerifJP-Medium.otf",
        "sha256": "f3a906cadd27f812a8b4b18618fa750928e65339fb372bd3f825f24e3271180b",
        "license": "licenses/OFL-NotoSerifCJK.txt",
    },
}
LICENSE_URLS = {
    "licenses/OFL-NanumMyeongjo.txt": "https://raw.githubusercontent.com/google/fonts/88c1e20fc00d7119afe4d4be3227cf3853ede956/ofl/nanummyeongjo/OFL.txt",
    "licenses/OFL-NotoSerifCJK.txt": "https://raw.githubusercontent.com/notofonts/noto-cjk/9b0f1436e455d902de067a2501422e5dc71ad16b/Serif/LICENSE",
}


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


REGULAR = ("NanumMyeongjo-Regular.ttf", "NotoSerifJP-Regular.otf")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Fail before making a second request, even to another path on the same host.
        fp.close()
        raise ValueError("Unexpected redirect from pinned font URL")


def _download(url):
    if not re.fullmatch(r"https://raw\.githubusercontent\.com/[\w.-]+/[\w.-]+/[a-f0-9]{40}/[\w./-]+", url):
        raise ValueError("Expected a pinned upstream font URL")
    return urllib.request.build_opener(_NoRedirect()).open(url, timeout=60)


def fetch(dest_dir: str, names=None) -> None:
    """Only replace the cache with a verified complete file on the same filesystem."""
    root = Path(dest_dir)
    root.mkdir(parents=True, exist_ok=True)
    for name in REGULAR if names is None else names:
        meta = SOURCES[name]
        path = root / name
        if path.is_file() and not path.is_symlink() and sha256(path) == meta["sha256"]:
            print(f"ok      {name}")
            continue
        print(f"fetch   {name}")
        with tempfile.TemporaryDirectory(dir=root) as work:
            target = Path(work) / name
            with _download(meta["url"]) as response, target.open("xb") as f:
                if response.geturl() != meta["url"] or response.status != 200:
                    raise ValueError("Unexpected upstream response")
                size = 0
                while chunk := response.read(1 << 20):
                    size += len(chunk)
                    if size > (32 << 20):
                        raise ValueError("Oversized upstream font")
                    f.write(chunk)
            if sha256(target) != meta["sha256"]:
                raise ValueError(f"Checksum mismatch for {name}")
            os.replace(target, path)
        print(f"verified {name}")


def verify(dest_dir: str, names=None) -> bool:
    ok = True
    for name in REGULAR if names is None else names:
        meta = SOURCES[name]
        path = os.path.join(dest_dir, name)
        if not os.path.isfile(path) or os.path.islink(path):
            print(f"missing {name}"); ok = False; continue
        if sha256(path) != meta["sha256"]:
            print(f"BAD     {name}"); ok = False
        else:
            print(f"ok      {name}")
    return ok


if __name__ == "__main__":
    fetch(sys.argv[1] if len(sys.argv) > 1 else "sources/upstream")
