"""Release gates shared by the verification report, packaging and CI."""
from __future__ import annotations

import hashlib
import re
import unicodedata
from pathlib import Path
from typing import Iterable

from . import config as C

FILES = tuple(f"{C.PS_NAME}{suffix}" for suffix in (".otf", ".ttf", ".woff2", "-std.woff2"))
ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def checklist(name: str) -> str:
    return (ROOT / "data" / (name + ".txt")).read_text(encoding="utf-8").strip()


def validate_names(names: Iterable[str]) -> None:
    seen = set()
    for name in names:
        key = unicodedata.normalize("NFD", name).casefold()
        if (key in seen or "\\" in name or ":" in name or
                any(part in ("", ".", "..") or part.endswith((" ", ".")) for part in name.split("/"))):
            raise ValueError(f"Duplicate or non-portable filename: {name}")
        seen.add(key)


def bakery_counts(output: str, code: int) -> dict[str, int]:
    entries = re.findall(r"^\s*(ERROR|FAIL|WARN|INFO|SKIP|PASS):\s*([0-9]+)\s*$", output, re.M)
    counts = {name: int(value) for name, value in entries}
    fatal = re.findall(r"^\s*FATAL:\s*([0-9]+)\s*$", output, re.M)
    if any(int(value) for value in fatal) or len(fatal) > 1:
        raise ValueError("Unexpected fatal FontBakery result")
    if code or len(entries) != 6 or len(counts) != 6 or counts["ERROR"] or counts["FAIL"] or not counts["PASS"]:
        raise ValueError(f"FontBakery returned {code}. Summary: {counts}")
    return counts


def check_bakery_warnings(output: str, counts: dict[str, int]) -> None:
    """Fail on new warnings, including a new check replacing an old one."""
    reviewed = {"contour_count", "file_size", "typoascender_exceeds_Agrave"}
    sections = re.split(r"(?m)^\s*>>\s+", output)[1:]
    warnings = [s.splitlines()[0].strip() for s in sections
                if re.search(r"(?m)^\s*Result: WARN\s*$", s)]
    if len(set(warnings)) != counts["WARN"] or len(warnings) != counts["WARN"] or set(warnings) - reviewed:
        raise ValueError(f"Review FontBakery warnings ({counts['WARN']} reported): {warnings}")
