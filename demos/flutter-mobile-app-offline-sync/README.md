# Demo: Flutter mobile app with offline sync and push notifications

**Task:** build a Flutter mobile app with offline sync and push notifications

Selected 8 of 716 catalogue skills, ordered into phases: design → build.

## Why these skills

### design

- **[apple-design](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/apple-design)** (Code/Frontend-UI, score 0.530; matched: flutter, mobile, app) — Use it to audit, review, critique, or improve any mobile app (iOS, Flutter, React Native) or desktop app (macOS, Tauri, Electron) design: design review, UI audit, HIG compliance, accessibility audit, dark mode, Liquid…

### build

- **[flutter-dart-code-review](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Mobile/flutter-dart-code-review)** (Code/Mobile, score 0.665; matched: flutter, mobile, build) — Library-agnostic Flutter/Dart code review checklist covering widget best practices, state management patterns (BLoC, Riverpod, Provider, GetX, MobX, Signals), Dart idioms, performance, accessibility, security, and cle…
- **[dart-flutter-patterns](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Mobile/dart-flutter-patterns)** (Code/Mobile, score 0.613; matched: flutter, mobile) — Production-ready Dart and Flutter patterns covering null safety, immutable state with Freezed, async composition, widget architecture, state management (BLoC, Riverpod, Provider), GoRouter navigation with auth guards,…
- **[foundation-models-on-device](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Mobile/foundation-models-on-device)** (Code/Mobile, score 0.517; matched: offline, mobile, app) — Apple FoundationModels framework for on-device LLM — text generation, guided generation with @Generable, tool calling, and snapshot streaming in iOS 26+. Use when adding on-device LLM features with Apple FoundationMod…
- **[logo-animation](https://github.com/GeltraxGT/Skill-Info/tree/main/Animations/logo-animation)** (Animations, score 0.506; matched: sync, app, build) — This skill should be used when the user asks to "animate our logo", "make a logo intro/stinger", "build a brand reveal", "create an app splash animation", "loop a loader logo", "draw on our SVG mark", "morph an icon i…
- **[unified-notifications-ops](https://github.com/GeltraxGT/Skill-Info/tree/main/Agents-Workflows/unified-notifications-ops)** (Agents-Workflows, score 0.455; matched: notifications) — Operate notifications as one ECC-native workflow across GitHub, Linear, desktop alerts, hooks, and connected communication surfaces.
- **[android-for-cars-parked-apps](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Mobile/android-for-cars-parked-apps)** (Code/Mobile, score 0.399; matched: mobile, app, build) — Adapt existing Android video streaming apps, games, and web browsers to run as parked apps on Android Auto and Android Automotive OS.
- **[mobile-native](https://github.com/GeltraxGT/Skill-Info/tree/main/Code/Frontend-UI/mobile-native)** (Code/Frontend-UI, score 0.393; matched: mobile, app, build) — Make a web app feel native on a phone — the small CSS and meta-tag fixes that separate "a website in a browser" from something that feels installed.

## Conflicts

None flagged (near-duplicate / same-phase description-overlap checks in `composer/workflow.py`).

## Reading this composition honestly

The core is right — dart-flutter-patterns, flutter-dart-code-review, foundation-models-on-device (offline), unified-notifications-ops (push) — with apple-design opening in the design phase. Two lexical passengers ride along: logo-animation (matched "sync" / "app") and android-for-cars-parked-apps (matched "mobile" / "app"). Evidence terms make both easy to spot and drop.

## Reproduce it

```bash
python3 -m composer compose "build a Flutter mobile app with offline sync and push notifications" --out demos/flutter-mobile-app-offline-sync
python3 scripts/render_demos.py  # regenerates this README, index.html, demos/index.json
```

Outputs in this folder: `composition.json` (machine-readable composition with evidence), `SKILL.md` (the generated combined skill), `plan.md` (workflow plan), `index.html` (static page for the web gallery).

> Retrieval + template composition, no LLM: skills were selected by hybrid BM25 + TF-IDF lexical retrieval over the Skill-Info catalogue metadata, ordered into phases by documented category + keyword-cue rules, and the SKILL.md / plan were rendered from templates. Scores and matched terms are evidence, not judgement — check each pick before loading it.
