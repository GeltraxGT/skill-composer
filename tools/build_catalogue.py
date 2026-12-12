#!/usr/bin/env python3
"""Build data/catalogue.json from Skill-Info's know.md.

Standalone (stdlib only) generator for slice C. It implements the catalogue
schema in CONTRACT.md; once slice A's `composer.catalogue` lands, the two
parsers must produce the same output for the same know.md.

Only the Skills sections of know.md are ingested: headings of the form
`## <Category> (N skills)`. Component libraries, inspiration/font indexes and
the Muse system-skills appendix are excluded, so no licence-gated content
(React Bits source, ITF font files) can enter the catalogue — metadata and
links only.

Usage:
    python3 tools/build_catalogue.py [--know PATH|URL] [--out data/catalogue.json]

--know defaults to the published catalogue on raw GitHub; pass a local path
to regenerate from a local copy instead.
"""

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

DEFAULT_KNOW = "https://raw.githubusercontent.com/GeltraxGT/Skill-Info/main/know.md"
REPO_URL = "https://github.com/GeltraxGT/Skill-Info/tree/main"

SECTION_RE = re.compile(r"^## (.+?) \((\d+) skills\)\s*$", re.MULTILINE)
ENTRY_RE = re.compile(r"^### (.+?)\s*$", re.MULTILINE)
PATH_RE = re.compile(r"\*\*Path:\*\* `([^`]+)`")
ALSO_FITS_RE = re.compile(r"\*\*Also fits:\*\* ([^·\n]+)")
LICENSE_RE = re.compile(r"\*\*License:\*\* ([^·\n]+)")


def field(entry, label):
    """Return the text of a `**Label:** ...` paragraph, whitespace-collapsed."""
    match = re.search(
        r"\*\*" + re.escape(label) + r":\*\* (.+?)(?=\n\n\*\*|\Z)",
        entry,
        re.DOTALL,
    )
    if not match:
        return ""
    return " ".join(match.group(1).split())


def parse_know(text):
    """Parse know.md text into a list of skill dicts (CONTRACT.md schema).

    Raises ValueError on structural problems: a section whose entry count
    disagrees with its heading, an entry missing Path/What it does/How it
    works, or a duplicate skill name/path. A missing License is recorded as
    "unknown" (know.md omits it for some skills); a missing Also fits is [].
    """
    skills = []
    sections = list(SECTION_RE.finditer(text))
    for index, section in enumerate(sections):
        category, expected = section.group(1), int(section.group(2))
        start = section.end()
        # The section runs until the next `## ` heading of any kind, so
        # non-skill sections (components, appendix, ...) never leak in.
        next_heading = re.search(r"^## ", text[start:], re.MULTILINE)
        end = start + next_heading.start() if next_heading else len(text)
        body = text[start:end]

        entries = list(ENTRY_RE.finditer(body))
        if len(entries) != expected:
            raise ValueError(
                f"section {category!r}: heading says {expected} skills, "
                f"found {len(entries)} entries"
            )
        for entry_index, entry_match in enumerate(entries):
            name = entry_match.group(1).strip()
            entry_start = entry_match.end()
            entry_end = (
                entries[entry_index + 1].start()
                if entry_index + 1 < len(entries)
                else len(body)
            )
            entry = body[entry_start:entry_end]

            path_match = PATH_RE.search(entry)
            description = field(entry, "What it does")
            how = field(entry, "How it works")
            missing = [
                label
                for label, value in (
                    ("Path", path_match),
                    ("What it does", description),
                    ("How it works", how),
                )
                if not value
            ]
            if missing:
                raise ValueError(
                    f"skill {name!r} in {category!r}: missing {', '.join(missing)}"
                )
            path = path_match.group(1).strip()

            also_match = ALSO_FITS_RE.search(entry)
            also_fits = (
                [part.strip() for part in also_match.group(1).split(",") if part.strip()]
                if also_match
                else []
            )
            license_match = LICENSE_RE.search(entry)
            license_name = license_match.group(1).strip() if license_match else "unknown"

            skills.append(
                {
                    "name": name,
                    "category": category,
                    "also_fits": also_fits,
                    "path": path,
                    "description": description,
                    "how": how,
                    "license": license_name,
                    "url": REPO_URL
                    + "/"
                    + urllib.parse.quote(path.rstrip("/"), safe="/"),
                }
            )

    for key in ("name", "path"):
        seen, duplicates = set(), set()
        for skill in skills:
            if skill[key] in seen:
                duplicates.add(skill[key])
            seen.add(skill[key])
        if duplicates:
            raise ValueError(f"duplicate skill {key}s: {sorted(duplicates)}")
    return skills


def load_know(source):
    if source.startswith(("http://", "https://")):
        request = urllib.request.Request(
            source, headers={"User-Agent": "skill-composer catalogue builder"}
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.read().decode("utf-8")
    return Path(source).read_text(encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--know", default=DEFAULT_KNOW, help="know.md path or URL")
    parser.add_argument("--out", default="data/catalogue.json", help="output JSON path")
    args = parser.parse_args(argv)

    try:
        skills = parse_know(load_know(args.know))
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if not skills:
        print("error: no skill sections found in know.md", file=sys.stderr)
        return 1

    catalogue = {
        "generated_from": "GeltraxGT/Skill-Info know.md",
        "count": len(skills),
        "skills": skills,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(catalogue, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    categories = sorted({skill["category"] for skill in skills})
    print(f"wrote {out}: {len(skills)} skills in {len(categories)} categories")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
