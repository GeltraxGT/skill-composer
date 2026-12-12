"""Catalogue ingestion: parse Skill-Info ``know.md`` into skill dicts.

Only Skills sections are ingested.  A skills section is a level-2 heading of
the form ``## <Category> (N skills)``; Components / Inspiration / Appendix
sections use different heading shapes (``(N items)``, no count, ...) and are
therefore excluded, as is any heading naming those areas explicitly.

Each skill dict follows CONTRACT.md::

    {"name", "category", "also_fits", "path", "description", "how",
     "license", "url"}

Stdlib only.  ``python3 -m composer.catalogue --know know.md --out
data/catalogue.json`` regenerates the shipped snapshot.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

DEFAULT_KNOW_URL = (
    "https://raw.githubusercontent.com/GeltraxGT/Skill-Info/main/know.md"
)
SKILL_INFO_TREE = "https://github.com/GeltraxGT/Skill-Info/tree/main"
GENERATED_FROM = "GeltraxGT/Skill-Info know.md"
DEFAULT_CATALOGUE_PATH = "data/catalogue.json"

_CATEGORY_RE = re.compile(r"^##\s+(.+?)\s+\(([\d,]+)\s+skills\)\s*$")
_HEADING2_RE = re.compile(r"^##\s+")
_ENTRY_RE = re.compile(r"^###\s+(.+?)\s*$")
_PATH_RE = re.compile(r"\*\*Path:\*\*\s*`([^`]+)`")
_ALSO_FITS_RE = re.compile(r"\*\*Also fits:\*\*\s*([^·\n]+)")
_LICENSE_RE = re.compile(r"\*\*License:\*\*\s*(.+?)(?:\s*·\s*\*\*|\s*$)", re.M)
_EXCLUDED_PREFIXES = ("components", "inspiration", "appendix")


def _field(body: str, label: str) -> str:
    """Return the paragraph after ``**<label>:**`` (whitespace-collapsed)."""
    match = re.search(r"\*\*" + re.escape(label) + r":\*\*\s*", body)
    if not match:
        return ""
    rest = body[match.end():]
    # Paragraph ends at a blank line or the next bold field label.
    end = re.search(r"\n\s*\n|\n\*\*[A-Z][^*]*:\*\*", rest)
    if end:
        rest = rest[:end.start()]
    return " ".join(rest.split())


def _parse_entry(name: str, category: str, body: str) -> dict:
    path_match = _PATH_RE.search(body)
    path = path_match.group(1).strip() if path_match else ""

    also_fits: list[str] = []
    fits_match = _ALSO_FITS_RE.search(body)
    if fits_match:
        also_fits = [
            part.strip()
            for part in re.split(r"[,;]", fits_match.group(1))
            if part.strip()
        ]

    license_match = _LICENSE_RE.search(body)
    license_ = license_match.group(1).strip() if license_match else ""

    url = ""
    if path:
        quoted = urllib.parse.quote(path.strip("/"), safe="/")
        url = f"{SKILL_INFO_TREE}/{quoted}"

    return {
        "name": name.strip(),
        "category": category,
        "also_fits": also_fits,
        "path": path,
        "description": _field(body, "What it does"),
        "how": _field(body, "How it works"),
        "license": license_,
        "url": url,
    }


def parse_know_md(text: str) -> list[dict]:
    """Parse know.md text into a list of skill dicts (Skills sections only)."""
    skills: list[dict] = []
    category: str | None = None
    entry_name: str | None = None
    entry_lines: list[str] = []

    def flush() -> None:
        nonlocal entry_name, entry_lines
        if category is not None and entry_name is not None:
            skills.append(
                _parse_entry(entry_name, category, "\n".join(entry_lines))
            )
        entry_name = None
        entry_lines = []

    for line in text.splitlines():
        category_match = _CATEGORY_RE.match(line)
        if category_match:
            flush()
            candidate = category_match.group(1).strip()
            if candidate.lower().startswith(_EXCLUDED_PREFIXES):
                category = None
            else:
                category = candidate
            continue
        if _HEADING2_RE.match(line):
            # Any other level-2 section (Components, Inspiration, Appendix,
            # Contents, ...) ends skills ingestion until the next category.
            flush()
            category = None
            continue
        entry_match = _ENTRY_RE.match(line)
        if entry_match and category is not None:
            flush()
            entry_name = entry_match.group(1)
            entry_lines = []
            continue
        if entry_name is not None:
            entry_lines.append(line)
    flush()
    return skills


def fetch_know_md(url: str = DEFAULT_KNOW_URL, timeout: float = 30.0) -> str:
    """Fetch know.md over HTTP(S) with urllib."""
    request = urllib.request.Request(
        url, headers={"User-Agent": "skill-composer/0.1 (+catalogue fetch)"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", errors="replace")


def read_know(source: str) -> str:
    """Read know.md from a local path or an http(s) URL."""
    if source.startswith(("http://", "https://")):
        return fetch_know_md(source)
    return Path(source).read_text(encoding="utf-8")


def catalogue_dict(skills: list[dict], generated_from: str = GENERATED_FROM) -> dict:
    """Wrap skills in the shipped ``data/catalogue.json`` envelope."""
    return {
        "generated_from": generated_from,
        "count": len(skills),
        "skills": skills,
    }


def write_catalogue(skills: list[dict], out: str | Path) -> Path:
    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(catalogue_dict(skills), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return out_path


def load_catalogue(path: str | Path) -> list[dict]:
    """Load a catalogue JSON file and return its skills list.

    Accepts the contract envelope ``{"skills": [...]}`` or a bare list, so
    the engine works with any catalogue file, not only the shipped snapshot.
    """
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        skills = data.get("skills")
        if not isinstance(skills, list):
            raise ValueError(f"{path}: catalogue JSON has no 'skills' list")
    elif isinstance(data, list):
        skills = data
    else:
        raise ValueError(f"{path}: catalogue JSON must be an object or a list")
    for skill in skills:
        if not isinstance(skill, dict) or not skill.get("name"):
            raise ValueError(f"{path}: every skill needs at least a 'name'")
    return skills


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="composer catalogue",
        description="Build data/catalogue.json from Skill-Info know.md.",
    )
    parser.add_argument(
        "--know", default=DEFAULT_KNOW_URL,
        help="know.md path or URL (default: Skill-Info raw GitHub URL)",
    )
    parser.add_argument(
        "--out", default=DEFAULT_CATALOGUE_PATH,
        help="output catalogue JSON path (default: %(default)s)",
    )
    args = parser.parse_args(argv)
    try:
        skills = parse_know_md(read_know(args.know))
        if not skills:
            print(f"error: no skills parsed from {args.know}", file=sys.stderr)
            return 1
        write_catalogue(skills, args.out)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {len(skills)} skills to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
