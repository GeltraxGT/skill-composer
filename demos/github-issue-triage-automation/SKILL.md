---
name: composed-automate-daily-github-issue-triage-changelog
description: "Use for this task: automate daily GitHub issue triage and changelog reports. Composes project-flow-ops, triage-issue-reports, triage, setup-matt-pocock-skills, to-spec, reproduce-and-fix-issues, issue-review, github-ops from the Skill-Info catalogue into a phased workflow (discover, design, build, verify, ship, operate)."
---

# composed-automate-daily-github-issue-triage-changelog

## Purpose

Task: automate daily GitHub issue triage and changelog reports

Selected 8 of 716 catalogue skills by hybrid BM25 + TF-IDF retrieval (threshold 0.08), ordered into phases: discover, build, verify, ship. Phase assignment follows the documented category + keyword-cue rules in composer/workflow.py; inputs/outputs are template-derived from phase and matched terms. No conflicts detected.

## How to use

Work the phases in order. For each skill, load the linked Skill-Info skill, apply it to the listed inputs, and do not move to the next phase until the listed outputs exist. Inputs/outputs are template-derived from phase and matched terms; adapt them to the project and say what you changed.

## Workflow

### Phase: discover

#### project-flow-ops

[Skill-Info](https://github.com/GeltraxGT/Skill-Info/tree/main/Product-Business/project-flow-ops) · Product-Business · licence: MIT (ECC upstream) · relevance score: 0.349

**Why selected:** matched terms: github, triage.
> Operate execution flow across GitHub and Linear by triaging issues and pull requests, linking active work, and keeping GitHub public-facing while Linear remains the internal execution layer.

**Inputs:**
- task brief
- existing research and context
- task context covering: github, triage (template-derived)

**Outputs:**
- findings and constraints
- prioritised requirements

### Phase: build

#### triage-issue-reports

[Skill-Info](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/triage-issue-reports) · Agents-Workflows · licence: MIT · relevance score: 0.701

**Why selected:** matched terms: automate, issue, triage, reports.
> Triage Slack issue reports with one thread-only verdict, evidence review, cause-aware routing, tracker dedupe, and fail-closed ticket creation.

**Inputs:**
- design specification / requirements
- existing codebase or assets
- task context covering: automate, issue, triage, reports (template-derived)

**Outputs:**
- working implementation
- documented changes

#### triage

[Skill-Info](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/triage) · Agents-Workflows · licence: unknown · relevance score: 0.383

**Why selected:** matched terms: issue, triage.
> Move issues and external PRs through a state machine of triage roles, categorise, verify, grill if needed, and write agent-ready briefs.

**Inputs:**
- design specification / requirements
- existing codebase or assets
- task context covering: issue, triage (template-derived)

**Outputs:**
- working implementation
- documented changes

#### setup-matt-pocock-skills

[Skill-Info](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/setup-matt-pocock-skills) · Code/Frontend-UI · licence: unknown · relevance score: 0.359

**Why selected:** matched terms: issue, triage.
> Configure this repo for the engineering skills: set up its issue tracker, triage label vocabulary, and domain doc layout.

**Inputs:**
- design specification / requirements
- existing codebase or assets
- task context covering: issue, triage (template-derived)

**Outputs:**
- working implementation
- documented changes

#### to-spec

[Skill-Info](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/to-spec) · Agents-Workflows · licence: unknown · relevance score: 0.299

**Why selected:** matched terms: issue, triage.
> Turn the current conversation into a spec and publish it to the project issue tracker: no interview, just synthesis of what you've already discussed.

**Inputs:**
- design specification / requirements
- existing codebase or assets
- task context covering: issue, triage (template-derived)

**Outputs:**
- working implementation
- documented changes

#### reproduce-and-fix-issues

[Skill-Info](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/reproduce-and-fix-issues) · Agents-Workflows · licence: MIT · relevance score: 0.281

**Why selected:** matched terms: automate, triage.
> Use only from the configured Benny repro automation.

**Inputs:**
- design specification / requirements
- existing codebase or assets
- task context covering: automate, triage (template-derived)

**Outputs:**
- working implementation
- documented changes

### Phase: verify

#### issue-review

[Skill-Info](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/issue-review) · Agents-Workflows · licence: MIT (ECC upstream) · relevance score: 0.705

**Why selected:** matched terms: github, issue, triage, reports.
> Review a GitHub issue the way /code-review reviews a PR.

**Inputs:**
- implementation under test
- acceptance criteria
- task context covering: github, issue, triage, reports (template-derived)

**Outputs:**
- test / audit report
- fix list with severity

### Phase: ship

#### github-ops

[Skill-Info](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/DevOps-Cloud/github-ops) · Code/DevOps-Cloud · licence: MIT (ECC upstream) · relevance score: 0.702

**Why selected:** matched terms: automate, github, issue, triage.
> GitHub repository operations, automation, and management.

**Inputs:**
- verified build
- release notes
- task context covering: automate, github, issue, triage (template-derived)

**Outputs:**
- deployed / published release
- rollback plan

## Conflicts & resolutions

No conflicts detected among the selected skills. If two skills still pull in different directions in practice, prefer the higher-scored one and record the decision.

## Provenance

Composed by Skill Composer (GeltraxGT/skill-composer) using hybrid BM25 + TF-IDF retrieval and template composition over the Skill-Info catalogue (716 skills) — no LLM was used. Generated 2026-12-12T13:57:55Z.

Source skills (metadata and links only; no source content is embedded in this file):

- [project-flow-ops](https://github.com/GeltraxGT/Skill-Info/tree/main/Product-Business/project-flow-ops) — Product-Business — MIT (ECC upstream)
- [triage-issue-reports](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/triage-issue-reports) — Agents-Workflows — MIT
- [triage](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/triage) — Agents-Workflows — unknown
- [setup-matt-pocock-skills](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/setup-matt-pocock-skills) — Code/Frontend-UI — unknown
- [to-spec](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/to-spec) — Agents-Workflows — unknown
- [reproduce-and-fix-issues](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/reproduce-and-fix-issues) — Agents-Workflows — MIT
- [issue-review](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/issue-review) — Agents-Workflows — MIT (ECC upstream)
- [github-ops](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/DevOps-Cloud/github-ops) — Code/DevOps-Cloud — MIT (ECC upstream)

Licence note: each source skill keeps its own licence (listed above where the catalogue states one); check it before reusing that skill's content. Licence-gated Skill-Info material (React Bits source, ITF font files) is never embedded here.
