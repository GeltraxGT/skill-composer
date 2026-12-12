"""Render a composition as a standalone SKILL.md and a workflow plan.

The generated SKILL.md is a valid skill in its own right: YAML frontmatter
with a kebab-case ``composed-<slug>`` name and a description naming the task
and source skills, then purpose, workflow by phase with evidence,
conflicts & resolutions, and provenance with a licence note.  Metadata and
links only: no source skill content is embedded.
"""

from __future__ import annotations

import json
import re

from .retrieval import STOPWORDS

_SLUG_TOKEN_RE = re.compile(r"[a-z0-9]+")


def slugify(task: str, max_words: int = 6, max_length: int = 48) -> str:
    """Kebab-case slug from a task, stopwords dropped."""
    words = [
        word
        for word in _SLUG_TOKEN_RE.findall((task or "").lower())
        if word not in STOPWORDS
    ][:max_words]
    slug = "-".join(words)[:max_length].strip("-")
    return slug or "task"


def composed_name(task: str) -> str:
    return f"composed-{slugify(task)}"


def _all_skills(composition: dict) -> list[dict]:
    return [
        skill
        for phase in composition.get("phases", [])
        for skill in phase.get("skills", [])
    ]


def _clean(text: str) -> str:
    return " ".join(str(text or "").split())


def _skill_block(skill: dict) -> list[str]:
    lines = [f"#### {skill.get('name', '')}", ""]
    meta = []
    if skill.get("url"):
        meta.append(f"[Skill-Info]({skill['url']})")
    if skill.get("category"):
        meta.append(skill["category"])
    if skill.get("license"):
        meta.append(f"licence: {skill['license']}")
    meta.append(f"relevance score: {skill.get('score', 0):.3f}")
    lines.append(" · ".join(meta))
    lines.append("")
    evidence = skill.get("evidence", {})
    terms = ", ".join(evidence.get("terms", [])) or "—"
    lines.append(f"**Why selected:** matched terms: {terms}.")
    if evidence.get("excerpt"):
        lines.append(f"> {_clean(evidence['excerpt'])}")
    lines.append("")
    lines.append("**Inputs:**")
    lines.extend(f"- {item}" for item in skill.get("inputs", []))
    lines.append("")
    lines.append("**Outputs:**")
    lines.extend(f"- {item}" for item in skill.get("outputs", []))
    lines.append("")
    return lines


def _conflict_lines(composition: dict) -> list[str]:
    conflicts = composition.get("conflicts", [])
    if not conflicts:
        return [
            "No conflicts detected among the selected skills. If two skills "
            "still pull in different directions in practice, prefer the "
            "higher-scored one and record the decision.",
            "",
        ]
    lines = []
    for conflict in conflicts:
        names = " + ".join(conflict.get("skills", []))
        lines.append(f"- **{names}** — {conflict.get('reason', '')}")
    lines.extend(
        [
            "",
            "Resolution rule: flagged skills are kept, not dropped. Pick "
            "one primary per overlap before starting that phase; use the "
            "other only to fill gaps the primary leaves.",
            "",
        ]
    )
    return lines


def _provenance_lines(composition: dict) -> list[str]:
    lines = [
        "Composed by Skill Composer (GeltraxGT/skill-composer) using hybrid "
        "BM25 + TF-IDF retrieval and template composition over the "
        f"Skill-Info catalogue ({composition.get('catalogue_count', 0)} "
        "skills) — no LLM was used. Generated "
        f"{composition.get('generated', '')}.",
        "",
        "Source skills (metadata and links only; no source content is "
        "embedded in this file):",
        "",
    ]
    for skill in _all_skills(composition):
        label = skill.get("name", "")
        if skill.get("url"):
            label = f"[{label}]({skill['url']})"
        licence = skill.get("license") or "licence not stated in catalogue"
        lines.append(f"- {label} — {skill.get('category', '')} — {licence}")
    lines.extend(
        [
            "",
            "Licence note: each source skill keeps its own licence (listed "
            "above where the catalogue states one); check it before reusing "
            "that skill's content. Licence-gated Skill-Info material (React "
            "Bits source, ITF font files) is never embedded here.",
            "",
        ]
    )
    return lines


def render_skill_md(composition: dict) -> str:
    """Render a valid standalone SKILL.md for a composition."""
    task = _clean(composition.get("task", ""))
    skills = _all_skills(composition)
    names = ", ".join(skill.get("name", "") for skill in skills)
    if composition.get("no_match") or not skills:
        description = (
            f"No catalogue skill matched the task: {task}. "
            "Honest no-match from Skill Composer; rephrase the task and "
            "compose again."
        )
    else:
        description = (
            f"Use for this task: {task}. Composes {names} from the "
            "Skill-Info catalogue into a phased workflow "
            "(discover, design, build, verify, ship, operate)."
        )
    if len(description) > 500:
        description = description[:497].rstrip() + "..."

    lines = [
        "---",
        f"name: {composed_name(task)}",
        # JSON string syntax is valid YAML double-quoted scalar syntax.
        f"description: {json.dumps(description, ensure_ascii=False)}",
        "---",
        "",
        f"# {composed_name(task)}",
        "",
        "## Purpose",
        "",
        f"Task: {task}",
        "",
        _clean(composition.get("rationale", "")),
        "",
    ]
    if composition.get("no_match") or not skills:
        lines.extend(
            [
                "## No match",
                "",
                "Nothing in the catalogue scored above the relevance "
                "threshold for this task, so no workflow was composed "
                "rather than padding one with irrelevant skills. Rephrase "
                "with the domain, artefact, or technique involved and run "
                "the composer again.",
                "",
                "## Provenance",
                "",
            ]
        )
        lines.extend(_provenance_lines(composition))
        return "\n".join(lines).rstrip() + "\n"

    lines.extend(
        [
            "## How to use",
            "",
            "Work the phases in order. For each skill, load the linked "
            "Skill-Info skill, apply it to the listed inputs, and do not "
            "move to the next phase until the listed outputs exist. "
            "Inputs/outputs are template-derived from phase and matched "
            "terms; adapt them to the project and say what you changed.",
            "",
            "## Workflow",
            "",
        ]
    )
    for phase in composition.get("phases", []):
        lines.append(f"### Phase: {phase.get('phase', '')}")
        lines.append("")
        for skill in phase.get("skills", []):
            lines.extend(_skill_block(skill))

    lines.extend(["## Conflicts & resolutions", ""])
    lines.extend(_conflict_lines(composition))
    lines.extend(["## Provenance", ""])
    lines.extend(_provenance_lines(composition))
    return "\n".join(lines).rstrip() + "\n"


def render_plan_md(composition: dict) -> str:
    """Render the human workflow plan (checklist form) for a composition."""
    task = _clean(composition.get("task", ""))
    lines = [
        f"# Workflow plan: {task}",
        "",
        f"Generated {composition.get('generated', '')} by Skill Composer "
        f"from a {composition.get('catalogue_count', 0)}-skill catalogue "
        "(hybrid BM25 + TF-IDF retrieval, template composition, no LLM).",
        "",
        _clean(composition.get("rationale", "")),
        "",
    ]
    if composition.get("no_match") or not _all_skills(composition):
        lines.extend(
            [
                "## No match",
                "",
                "No skill scored above the relevance threshold. Rephrase "
                "the task with its domain, artefact, or technique and "
                "compose again.",
                "",
            ]
        )
        return "\n".join(lines).rstrip() + "\n"

    for phase in composition.get("phases", []):
        lines.append(f"## Phase: {phase.get('phase', '')}")
        lines.append("")
        for skill in phase.get("skills", []):
            label = skill.get("name", "")
            if skill.get("url"):
                label = f"[{label}]({skill['url']})"
            lines.append(
                f"- [ ] **{label}** ({skill.get('category', '')}, "
                f"score {skill.get('score', 0):.3f})"
            )
            evidence = skill.get("evidence", {})
            if evidence.get("terms"):
                lines.append(
                    "  - Evidence: matched "
                    + ", ".join(evidence["terms"])
                    + (
                        f" — “{_clean(evidence['excerpt'])}”"
                        if evidence.get("excerpt")
                        else ""
                    )
                )
            for item in skill.get("inputs", []):
                lines.append(f"  - Input: {item}")
            for item in skill.get("outputs", []):
                lines.append(f"  - Output: {item}")
        lines.append("")

    lines.extend(["## Conflicts", ""])
    lines.extend(_conflict_lines(composition))
    lines.extend(["## Provenance", ""])
    lines.extend(_provenance_lines(composition))
    return "\n".join(lines).rstrip() + "\n"
