# Catalogue data

`catalogue.json` is a shipped snapshot of the skill catalogue from
[GeltraxGT/Skill-Info](https://github.com/GeltraxGT/Skill-Info)'s `know.md`,
in the schema defined by `CONTRACT.md`:

```json
{"generated_from": "GeltraxGT/Skill-Info know.md", "count": 716,
 "skills": [{"name": "accessibility", "category": "Code/Frontend-UI",
   "also_fits": [], "path": "Code/Frontend-UI/accessibility/",
   "description": "…", "how": "…", "license": "MIT (ECC upstream)",
   "url": "https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/accessibility"}]}
```

Snapshot provenance: generated 2026-12-12 from the published catalogue at
<https://raw.githubusercontent.com/GeltraxGT/Skill-Info/main/know.md>
(know.md SHA-256 `cdb808a782f9929e1bb13d98f2440ecc0ea670236661d85483ad660793a24f22`).
716 skills in 15 categories.

## Regenerating

From the published catalogue (default):

```bash
python3 tools/build_catalogue.py --out data/catalogue.json
```

From a local copy of know.md:

```bash
python3 tools/build_catalogue.py --know /path/to/know.md --out data/catalogue.json
```

`tools/build_catalogue.py` is a standalone stdlib-only generator for this
slice; once slice A's `composer.catalogue` lands,
`python3 -m composer.catalogue --know know.md --out data/catalogue.json`
is the canonical command and must produce the same output for the same
know.md. Regeneration is deterministic: same know.md in, byte-identical
JSON out (skill order follows know.md).

## What is ingested

Only the Skills sections of know.md — headings of the form
`## <Category> (N skills)`, entries of the form `### <name>` with
`**Path:**`, `**What it does:**` and `**How it works:**` fields.
Component libraries, inspiration/font indexes and the Muse system-skills
appendix are excluded. Metadata and links only: no React Bits source and
no ITF font content ever enters the catalogue (licence gates in Skill-Info).

The generator fails loudly (exit 1, nothing written) if a section's entry
count disagrees with its heading, an entry is missing Path / What it does /
How it works, or a skill name/path is duplicated.

Field notes:

- `category` is the section heading the entry sits under; `also_fits`
  comes from the entry's `**Also fits:**` field (absent → `[]`).
- `license` comes from `**License:**`. know.md omits it for 200 of the 716
  skills; those are recorded as `"unknown"` rather than guessed.
- `url` is the skill's folder in Skill-Info:
  `https://github.com/GeltraxGT/Skill-Info/tree/main/<path>`.

`tests/test_data.py` pins the schema, count, uniqueness, URL shape,
categories and the licence-gate exclusions.
