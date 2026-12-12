# Demo: Automated GitHub issue triage and changelog reports

**Task:** automate daily GitHub issue triage and changelog reports

Selected 8 of 716 catalogue skills, ordered into phases: discover → build → verify → ship.

## Why these skills

### discover

- **[project-flow-ops](https://github.com/GeltraxGT/Skill-Info/tree/main/Product-Business/project-flow-ops)** (Product-Business, score 0.349; matched: github, triage) — Operate execution flow across GitHub and Linear by triaging issues and pull requests, linking active work, and keeping GitHub public-facing while Linear remains the internal execution layer.

### build

- **[triage-issue-reports](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/triage-issue-reports)** (Agents-Workflows, score 0.701; matched: automate, issue, triage, reports) — Triage Slack issue reports with one thread-only verdict, evidence review, cause-aware routing, tracker dedupe, and fail-closed ticket creation.
- **[triage](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/triage)** (Agents-Workflows, score 0.383; matched: issue, triage) — Move issues and external PRs through a state machine of triage roles, categorise, verify, grill if needed, and write agent-ready briefs.
- **[setup-matt-pocock-skills](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/setup-matt-pocock-skills)** (Code/Frontend-UI, score 0.359; matched: issue, triage) — Configure this repo for the engineering skills: set up its issue tracker, triage label vocabulary, and domain doc layout.
- **[to-spec](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/to-spec)** (Agents-Workflows, score 0.299; matched: issue, triage) — Turn the current conversation into a spec and publish it to the project issue tracker: no interview, just synthesis of what you've already discussed.
- **[reproduce-and-fix-issues](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/reproduce-and-fix-issues)** (Agents-Workflows, score 0.281; matched: automate, triage) — Use only from the configured Benny repro automation.

### verify

- **[issue-review](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/issue-review)** (Agents-Workflows, score 0.705; matched: github, issue, triage, reports) — Review a GitHub issue the way /code-review reviews a PR.

### ship

- **[github-ops](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/DevOps-Cloud/github-ops)** (Code/DevOps-Cloud, score 0.702; matched: automate, github, issue, triage) — GitHub repository operations, automation, and management.

## Conflicts

None flagged (near-duplicate / same-phase description-overlap checks in `composer/workflow.py`).

## Reading this composition honestly

The strongest composition of the set: triage-issue-reports and github-ops anchor build/ship, issue-review lands in verify, and project-flow-ops opens in discover. Note "changelog" itself matched nothing by name — the report skills were found through "reports" / "triage" / "github", so the changelog step is covered by the reporting skills rather than a dedicated one.

## Reproduce it

```bash
python3 -m composer compose "automate daily GitHub issue triage and changelog reports" --out demos/github-issue-triage-automation
python3 scripts/render_demos.py  # regenerates this README, index.html, demos/index.json
```

Outputs in this folder: `composition.json` (machine-readable composition with evidence), `SKILL.md` (the generated combined skill), `plan.md` (workflow plan), `index.html` (static page for the web gallery).

> Retrieval + template composition, no LLM: skills were selected by hybrid BM25 + TF-IDF lexical retrieval over the Skill-Info catalogue metadata, ordered into phases by documented category + keyword-cue rules, and the SKILL.md / plan were rendered from templates. Scores and matched terms are evidence, not judgement — check each pick before loading it.
