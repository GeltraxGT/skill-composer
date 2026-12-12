# Workflow plan: build an accessible React dashboard with charts and test it

Generated 2026-12-12T13:57:50Z by Skill Composer from a 716-skill catalogue (hybrid BM25 + TF-IDF retrieval, template composition, no LLM).

Selected 8 of 716 catalogue skills by hybrid BM25 + TF-IDF retrieval (threshold 0.08), ordered into phases: design, build, verify, ship. Phase assignment follows the documented category + keyword-cue rules in composer/workflow.py; inputs/outputs are template-derived from phase and matched terms. No conflicts detected.

## Phase: design

- [ ] **[data-visualization](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/data-visualization)** (Code/Frontend-UI, score 0.535)
  - Evidence: matched charts, accessible — “Select chart types and design data encodings — marks, axes, labels, and accessible chart styling.”
  - Input: discover findings
  - Input: brand and product constraints
  - Input: task context covering: charts, accessible (template-derived)
  - Output: design direction / specification
  - Output: wireframes or prototypes
- [ ] **[color-system](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/color-system)** (Code/Frontend-UI, score 0.490)
  - Evidence: matched charts, accessible, build — “Build a product colour system — tonal scales, semantic roles, and contrast compliance.”
  - Input: discover findings
  - Input: brand and product constraints
  - Input: task context covering: charts, accessible, build (template-derived)
  - Output: design direction / specification
  - Output: wireframes or prototypes

## Phase: build

- [ ] **[dithercn](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/dithercn)** (Code/Frontend-UI, score 0.665)
  - Evidence: matched dashboard, charts, react, build — “Build any dithered visual with the dithercn engine (dither-core, in lib/dither) in a React or shadcn app.”
  - Input: design specification / requirements
  - Input: existing codebase or assets
  - Input: task context covering: dashboard, charts, react, build (template-derived)
  - Output: working implementation
  - Output: documented changes
- [ ] **[remotion-video-creation](https://github.com/GeltraxGT/Skill-Info/tree/main/Video/remotion-video-creation)** (Video, score 0.586)
  - Evidence: matched charts, react, build — “Best practices for Remotion - Video creation in React.”
  - Input: design specification / requirements
  - Input: existing codebase or assets
  - Input: task context covering: charts, react, build (template-derived)
  - Output: working implementation
  - Output: documented changes
- [ ] **[react-patterns](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/react-patterns)** (Code/Frontend-UI, score 0.512)
  - Evidence: matched react, accessible, build — “React 18/19 patterns including hooks discipline, server/client component boundaries, Suspense + error boundaries, form actions, data fetching, state management decision trees, and accessibility-first composition.”
  - Input: design specification / requirements
  - Input: existing codebase or assets
  - Input: task context covering: react, accessible, build (template-derived)
  - Output: working implementation
  - Output: documented changes
- [ ] **[motion-brew](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/motion-brew)** (Code/Frontend-UI, score 0.502)
  - Evidence: matched charts, react — “Use Motion Brew animated React components (101 cards, forms, navigation, buttons, charts, text effects, galleries, backgrounds and feedback components built with Motion, GSAP, Three.”
  - Input: design specification / requirements
  - Input: existing codebase or assets
  - Input: task context covering: charts, react (template-derived)
  - Output: working implementation
  - Output: documented changes

## Phase: verify

- [ ] **[react-testing](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Testing-QA/react-testing)** (Code/Testing-QA, score 0.622)
  - Evidence: matched react, accessible, test — “React component testing with React Testing Library, Vitest/Jest, MSW for network mocking, accessibility assertions with axe, and the decision boundary between component tests and Playwright/Cypress end-to-end runs.”
  - Input: implementation under test
  - Input: acceptance criteria
  - Input: task context covering: react, accessible, test (template-derived)
  - Output: test / audit report
  - Output: fix list with severity

## Phase: ship

- [ ] **[dashboard-builder](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/DevOps-Cloud/dashboard-builder)** (Code/DevOps-Cloud, score 0.514)
  - Evidence: matched dashboard, build — “Build monitoring dashboards that answer real operator questions for Grafana, SigNoz, and similar platforms.”
  - Input: verified build
  - Input: release notes
  - Input: task context covering: dashboard, build (template-derived)
  - Output: deployed / published release
  - Output: rollback plan

## Conflicts

No conflicts detected among the selected skills. If two skills still pull in different directions in practice, prefer the higher-scored one and record the decision.

## Provenance

Composed by Skill Composer (GeltraxGT/skill-composer) using hybrid BM25 + TF-IDF retrieval and template composition over the Skill-Info catalogue (716 skills) — no LLM was used. Generated 2026-12-12T13:57:50Z.

Source skills (metadata and links only; no source content is embedded in this file):

- [data-visualization](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/data-visualization) — Code/Frontend-UI — MIT
- [color-system](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/color-system) — Code/Frontend-UI — MIT
- [dithercn](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/dithercn) — Code/Frontend-UI — MIT
- [remotion-video-creation](https://github.com/GeltraxGT/Skill-Info/tree/main/Video/remotion-video-creation) — Video — MIT (ECC upstream)
- [react-patterns](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/react-patterns) — Code/Frontend-UI — MIT (ECC upstream)
- [motion-brew](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/motion-brew) — Code/Frontend-UI — unknown
- [react-testing](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Testing-QA/react-testing) — Code/Testing-QA — MIT (ECC upstream)
- [dashboard-builder](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/DevOps-Cloud/dashboard-builder) — Code/DevOps-Cloud — MIT (ECC upstream)

Licence note: each source skill keeps its own licence (listed above where the catalogue states one); check it before reusing that skill's content. Licence-gated Skill-Info material (React Bits source, ITF font files) is never embedded here.
