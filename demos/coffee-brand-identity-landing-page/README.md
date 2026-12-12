# Demo: Brand identity and landing page for a coffee startup

**Task:** design a brand identity and landing page for a coffee startup

Selected 8 of 716 catalogue skills, ordered into phases: discover → design → build.

## Why these skills

### discover

- **[marketing-campaign](https://github.com/GeltraxGT/Skill-Info/tree/main/Product-Business/marketing-campaign)** (Product-Business, score 0.455; matched: landing, page) — Covers audience research, positioning, campaign angle definition, landing page copy, email sequences, social posts, ad copy, short-form video scripts, and content calendars.

### design

- **[brand](https://github.com/GeltraxGT/Skill-Info/tree/main/Design/brand)** (Design, score 0.710; matched: identity, brand, design) — Brand voice, visual identity, messaging frameworks, asset management, brand consistency.
- **[brand-identity](https://github.com/GeltraxGT/Skill-Info/tree/main/Design/brand-identity)** (Design, score 0.679; matched: identity, brand, design) — Brand identity sets from one brief - logo, typography and colour palette built together, measured (contrast, colour blindness, glyph coverage, font licences, small-size logo renders) and compared side by side as ident…
- **[brand-discovery](https://github.com/GeltraxGT/Skill-Info/tree/main/Design/brand-discovery)** (Design, score 0.607; matched: identity, brand, design) — Run a structured, resumable multi-session brand identity interview across 8 modules (purpose, positioning, audience, personality, voice, narrative, founder tension) using laddering, 5 Whys, and projective techniques,…
- **[design](https://github.com/GeltraxGT/Skill-Info/tree/main/Design/design)** (Design, score 0.574; matched: identity, brand, design) — Comprehensive design skill: brand identity, design tokens, UI styling, logo generation (55 styles, Gemini, Atlas Cloud, or MuAPI AI), corporate identity program (50 deliverables, CIP mockups), HTML presentations (Chart.
- **[brand-voice](https://github.com/GeltraxGT/Skill-Info/tree/main/Design/brand-voice)** (Design, score 0.509; matched: landing, brand, page, design) — Build a source-derived writing style profile from real posts, essays, launch notes, docs, or site copy, then reuse that profile across content, outreach, and social workflows. Use when the user wants voice consistency…
- **[illustration-style](https://github.com/GeltraxGT/Skill-Info/tree/main/Design/illustration-style)** (Design, score 0.477; matched: identity, brand, design) — For icons, use icon-system (design-systems).

### build

- **[design-taste-frontend](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/design-taste-frontend)** (Code/Frontend-UI, score 0.430; matched: landing, page, design) — ai: plain copy in a voice of its own, one system, one section per screen, equal edges, real photographs and real product UI (licensed stand-in photographs when the client has none; a product render only when the brief…

## Conflicts

None flagged (near-duplicate / same-phase description-overlap checks in `composer/workflow.py`).

## Reading this composition honestly

The design phase is a tight brand cluster (brand, brand-identity, brand-discovery, brand-voice, illustration-style) with marketing-campaign in discover and design-taste-frontend carrying the landing-page build. No conflict was flagged even though the brand skills overlap in intent — their description overlap stayed below the conflict thresholds, so a human should still pick one primary brand skill rather than loading all of them.

## Reproduce it

```bash
python3 -m composer compose "design a brand identity and landing page for a coffee startup" --out demos/coffee-brand-identity-landing-page
python3 scripts/render_demos.py  # regenerates this README, index.html, demos/index.json
```

Outputs in this folder: `composition.json` (machine-readable composition with evidence), `SKILL.md` (the generated combined skill), `plan.md` (workflow plan), `index.html` (static page for the web gallery).

> Retrieval + template composition, no LLM: skills were selected by hybrid BM25 + TF-IDF lexical retrieval over the Skill-Info catalogue metadata, ordered into phases by documented category + keyword-cue rules, and the SKILL.md / plan were rendered from templates. Scores and matched terms are evidence, not judgement — check each pick before loading it.
