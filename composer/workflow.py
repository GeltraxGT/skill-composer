"""Workflow composition: order ranked skills into phases.

Phases, in order: ``discover -> design -> build -> verify -> ship -> operate``.

Phase assignment rules (documented, deterministic):

1. The skill's category gives its home phase a vote of 2
   (``CATEGORY_PHASE``; unknown categories default to ``build``).
2. Each phase cue word appearing in the skill *name* adds 3 to that phase.
3. Each distinct phase cue word appearing in the *description* adds 1 to
   that phase, capped at +2 per phase, so a passing mention ("...and
   testing") cannot drag a build skill into verify.
4. Highest vote wins; ties go to the earlier phase in workflow order.

Conflicts are flagged, never silently dropped:

* near-duplicate descriptions (token-set Jaccard >= 0.55), and
* same-phase overlaps (same phase and Jaccard >= 0.30).

Inputs/outputs are template-derived from the phase plus the skill's matched
evidence terms, and are labelled as such in the rationale.

An honest no-match (retrieval returns nothing: no candidate clears the
``max(SCORE_THRESHOLD, 15% of best)`` floor, or the single-common-term
guard fires — see ``composer/retrieval.py``, mirroring the JS) returns a
composition with empty phases and ``no_match: True`` rather than padding the
workflow with irrelevant skills.
"""

from __future__ import annotations

from datetime import datetime, timezone

from .retrieval import SCORE_THRESHOLD, rank, tokenise

PHASES = ["discover", "design", "build", "verify", "ship", "operate"]

CATEGORY_PHASE = {
    "Research-Writing": "discover",
    "Product-Business": "discover",
    "Design": "design",
    "Code/Frontend-UI": "build",
    "Code/Backend": "build",
    "Code/Mobile": "build",
    "Code/Languages-Frameworks": "build",
    "Code/Data-AI-ML": "build",
    "Agents-Workflows": "build",
    "Video": "build",
    "Animations": "build",
    "Code/Testing-QA": "verify",
    "Code/Security": "verify",
    "Code/DevOps-Cloud": "ship",
    "Life-Productivity": "operate",
}

#: Cue words per phase, matched against stemmed name/description tokens.
PHASE_CUES: dict[str, frozenset[str]] = {
    "discover": frozenset(
        "research interview discovery requirement analysis strategy market "
        "survey persona journey planning roadmap brief".split()
    ),
    "design": frozenset(
        "design ux brand typography layout wireframe prototype visual "
        "identity colour color palette style guide".split()
    ),
    "build": frozenset(
        "build implement develop code component api backend frontend mobile "
        "animation video generate create scaffold".split()
    ),
    "verify": frozenset(
        "test testing audit review qa verify validation lint security "
        "eval benchmark debug".split()
    ),
    "ship": frozenset(
        "deploy release publish launch pipeline ci cd distribution package "
        "packaging ship rollout".split()
    ),
    "operate": frozenset(
        "monitor observability incident operate operations maintenance "
        "support retention analytics growth oncall sre".split()
    ),
}

#: Template inputs/outputs per phase (labelled template-derived in output).
PHASE_IO: dict[str, tuple[list[str], list[str]]] = {
    "discover": (
        ["task brief", "existing research and context"],
        ["findings and constraints", "prioritised requirements"],
    ),
    "design": (
        ["discover findings", "brand and product constraints"],
        ["design direction / specification", "wireframes or prototypes"],
    ),
    "build": (
        ["design specification / requirements", "existing codebase or assets"],
        ["working implementation", "documented changes"],
    ),
    "verify": (
        ["implementation under test", "acceptance criteria"],
        ["test / audit report", "fix list with severity"],
    ),
    "ship": (
        ["verified build", "release notes"],
        ["deployed / published release", "rollback plan"],
    ),
    "operate": (
        ["live system / audience", "usage and error signals"],
        ["monitoring and support actions", "improvement backlog"],
    ),
}

NEAR_DUPLICATE_JACCARD = 0.55
SAME_PHASE_JACCARD = 0.30


def assign_phase(skill: dict) -> str:
    """Assign a workflow phase from category + keyword cues (see module doc)."""
    votes = {phase: 0 for phase in PHASES}
    votes[CATEGORY_PHASE.get(skill.get("category", ""), "build")] += 2

    name_tokens = set(tokenise(skill.get("name", "")))
    description_tokens = set(tokenise(skill.get("description", "")))
    for phase in PHASES:
        # Cues are stored unstemmed for readability; stem them the same way.
        cues = {tokenise(cue)[0] if tokenise(cue) else cue for cue in PHASE_CUES[phase]}
        votes[phase] += 3 * len(cues & name_tokens)
        votes[phase] += min(2, len(cues & description_tokens))

    return max(PHASES, key=lambda phase: (votes[phase], -PHASES.index(phase)))


def _inputs_outputs(phase: str, skill: dict) -> tuple[list[str], list[str]]:
    inputs, outputs = PHASE_IO[phase]
    inputs = list(inputs)
    terms = skill.get("evidence", {}).get("terms", [])
    if terms:
        inputs.append(
            "task context covering: " + ", ".join(terms)
            + " (template-derived)"
        )
    return inputs, list(outputs)


def _jaccard(left: set[str], right: set[str]) -> float:
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def detect_conflicts(phased: list[tuple[str, dict]]) -> list[dict]:
    """Flag near-duplicates and same-phase overlaps; nothing is dropped."""
    conflicts: list[dict] = []
    token_sets = [
        set(tokenise(skill.get("description", ""))) for _, skill in phased
    ]
    for i in range(len(phased)):
        for j in range(i + 1, len(phased)):
            phase_i, skill_i = phased[i]
            phase_j, skill_j = phased[j]
            names = sorted([skill_i.get("name", ""), skill_j.get("name", "")])
            overlap = _jaccard(token_sets[i], token_sets[j])
            if skill_i.get("name") == skill_j.get("name"):
                reason = (
                    "Same skill name selected twice; keep one copy and "
                    "check which category home is canonical."
                )
            elif overlap >= NEAR_DUPLICATE_JACCARD:
                reason = (
                    f"Near-duplicate descriptions (overlap {overlap:.2f}); "
                    "pick one as primary and use the other only for gaps."
                )
            elif phase_i == phase_j and overlap >= SAME_PHASE_JACCARD:
                reason = (
                    f"Same-phase ({phase_i}) overlap "
                    f"(description overlap {overlap:.2f}); sequence them "
                    "deliberately or drop the weaker fit."
                )
            else:
                continue
            conflicts.append({"skills": names, "reason": reason})
    conflicts.sort(key=lambda item: (item["skills"], item["reason"]))
    return conflicts


def compose(
    task: str,
    skills: list[dict],
    top: int = 8,
    threshold: float = SCORE_THRESHOLD,
    now: datetime | str | None = None,
) -> dict:
    """Compose a workflow for ``task`` from catalogue ``skills``.

    Returns the composition dict from CONTRACT.md, plus ``no_match``.
    ``now`` is injectable for deterministic tests.
    """
    if isinstance(now, str):
        generated = now
    else:
        moment = now or datetime.now(timezone.utc)
        generated = moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    ranked = [
        skill for skill in rank(task, skills, top=top)
        if skill["score"] >= threshold
    ]

    if not ranked:
        return {
            "task": task,
            "generated": generated,
            "catalogue_count": len(skills),
            "phases": [],
            "conflicts": [],
            "no_match": True,
            "rationale": (
                f"No skill in the {len(skills)}-skill catalogue scored at "
                f"or above the {threshold} relevance threshold for this "
                "task. Honest no-match: try rephrasing with the domain, "
                "artefact, or technique you have in mind."
            ),
        }

    phased = [(assign_phase(skill), skill) for skill in ranked]
    conflicts = detect_conflicts(phased)

    phases: list[dict] = []
    for phase in PHASES:
        members = [skill for member_phase, skill in phased if member_phase == phase]
        if not members:
            continue
        members.sort(key=lambda skill: (-skill["score"], skill.get("name", "")))
        entries = []
        for skill in members:
            inputs, outputs = _inputs_outputs(phase, skill)
            entries.append(
                {
                    "name": skill.get("name", ""),
                    "category": skill.get("category", ""),
                    "url": skill.get("url", ""),
                    "license": skill.get("license", ""),
                    "score": skill["score"],
                    "evidence": skill["evidence"],
                    "inputs": inputs,
                    "outputs": outputs,
                }
            )
        phases.append({"phase": phase, "skills": entries})

    phase_names = ", ".join(entry["phase"] for entry in phases)
    rationale = (
        f"Selected {len(ranked)} of {len(skills)} catalogue skills by hybrid "
        f"BM25 + TF-IDF retrieval (threshold {threshold}), ordered into "
        f"phases: {phase_names}. Phase assignment follows the documented "
        "category + keyword-cue rules in composer/workflow.py; "
        "inputs/outputs are template-derived from phase and matched terms. "
        + (
            f"{len(conflicts)} conflict(s) flagged, none dropped."
            if conflicts
            else "No conflicts detected."
        )
    )
    return {
        "task": task,
        "generated": generated,
        "catalogue_count": len(skills),
        "phases": phases,
        "conflicts": conflicts,
        "no_match": False,
        "rationale": rationale,
    }
