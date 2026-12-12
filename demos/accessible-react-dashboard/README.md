# Demo: Accessible React dashboard with charts

**Task:** build an accessible React dashboard with charts and test it

Selected 8 of 716 catalogue skills, ordered into phases: design → build → verify → ship.

## Why these skills

### design

- **[data-visualization](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/data-visualization)** (Code/Frontend-UI, score 0.535; matched: charts, accessible) — Select chart types and design data encodings — marks, axes, labels, and accessible chart styling.
- **[color-system](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/color-system)** (Code/Frontend-UI, score 0.490; matched: charts, accessible, build) — Build a product colour system — tonal scales, semantic roles, and contrast compliance.

### build

- **[dithercn](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/dithercn)** (Code/Frontend-UI, score 0.665; matched: dashboard, charts, react, build) — Build any dithered visual with the dithercn engine (dither-core, in lib/dither) in a React or shadcn app.
- **[remotion-video-creation](https://github.com/GeltraxGT/Skill-Info/tree/main/Video/remotion-video-creation)** (Video, score 0.586; matched: charts, react, build) — Best practices for Remotion - Video creation in React.
- **[react-patterns](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/react-patterns)** (Code/Frontend-UI, score 0.512; matched: react, accessible, build) — React 18/19 patterns including hooks discipline, server/client component boundaries, Suspense + error boundaries, form actions, data fetching, state management decision trees, and accessibility-first composition.
- **[motion-brew](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/motion-brew)** (Code/Frontend-UI, score 0.502; matched: charts, react) — Use Motion Brew animated React components (101 cards, forms, navigation, buttons, charts, text effects, galleries, backgrounds and feedback components built with Motion, GSAP, Three.

### verify

- **[react-testing](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Testing-QA/react-testing)** (Code/Testing-QA, score 0.622; matched: react, accessible, test) — React component testing with React Testing Library, Vitest/Jest, MSW for network mocking, accessibility assertions with axe, and the decision boundary between component tests and Playwright/Cypress end-to-end runs.

### ship

- **[dashboard-builder](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/DevOps-Cloud/dashboard-builder)** (Code/DevOps-Cloud, score 0.514; matched: dashboard, build) — Build monitoring dashboards that answer real operator questions for Grafana, SigNoz, and similar platforms.

## Conflicts

None flagged (near-duplicate / same-phase description-overlap checks in `composer/workflow.py`).

## Reading this composition honestly

Four phases populated (design → build → verify → ship) and the core picks are on-topic: data-visualization and color-system for design, dithercn / react-patterns / motion-brew for build, react-testing for verify. One honest miss: remotion-video-creation scored on "react" + "charts" in its description — lexical retrieval cannot tell a video skill from a dashboard skill when the words overlap. That is exactly why every pick ships with its evidence terms.

## Reproduce it

```bash
python3 -m composer compose "build an accessible React dashboard with charts and test it" --out demos/accessible-react-dashboard
python3 scripts/render_demos.py  # regenerates this README, index.html, demos/index.json
```

Outputs in this folder: `composition.json` (machine-readable composition with evidence), `SKILL.md` (the generated combined skill), `plan.md` (workflow plan), `index.html` (static page for the web gallery).

> Retrieval + template composition, no LLM: skills were selected by hybrid BM25 + TF-IDF lexical retrieval over the Skill-Info catalogue metadata, ordered into phases by documented category + keyword-cue rules, and the SKILL.md / plan were rendered from templates. Scores and matched terms are evidence, not judgement — check each pick before loading it.
