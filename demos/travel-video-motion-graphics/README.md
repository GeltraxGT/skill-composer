# Demo: Travel video with motion graphics and captions

**Task:** edit a travel video with motion graphics and captions

Selected 8 of 716 catalogue skills, ordered into phases: build.

## Why these skills

### build

- **[reverse-any-video](https://github.com/GeltraxGT/Skill-Info/tree/main/Video/reverse-any-video)** (Video, score 0.669; matched: graphics, edit, video, motion) — Rebuild any video file as an editable HyperFrames project - motion graphics, talking heads, live action or AI-generated footage - checked against the original frame by frame.
- **[remotion-captions](https://github.com/GeltraxGT/Skill-Info/tree/main/Video/remotion-captions)** (Video, score 0.584; matched: captions, video) — Transcribing, displaying and animating captions
- **[talking-head-b-roll](https://github.com/GeltraxGT/Skill-Info/tree/main/Video/talking-head-b-roll)** (Video, score 0.578; matched: graphics, video, motion) — Add b-roll motion graphics to a talking-head video.
- **[hyperframes](https://github.com/GeltraxGT/Skill-Info/tree/main/Video/hyperframes)** (Video, score 0.574; matched: captions, edit, video) — Read first to make, edit, animate or render any video with HyperFrames (HTML rendered to video), including launch films, explainers, music videos, charts, maps, vertical clips, title cards, captions and overlays.
- **[motion-art-direction](https://github.com/GeltraxGT/Skill-Info/tree/main/Video/motion-art-direction)** (Video, score 0.525; matched: graphics, video, motion) — This skill should be used when the user asks to "direct a motion graphics video", "do creative/art direction for a video", "define a motion language", "set the tone and pacing", "make the animation feel consistent", "…
- **[presentation-video](https://github.com/GeltraxGT/Skill-Info/tree/main/Video/presentation-video)** (Video, score 0.517; matched: graphics, video, motion) — This skill should be used when the user asks to "make an animated presentation", "turn a pitch deck into a video", "convert slides/a deck to video", "make a presentation video", "build a deck video", "narrate a slide…
- **[remotion-elements](https://github.com/GeltraxGT/Skill-Info/tree/main/Video/remotion-elements)** (Video, score 0.484; matched: captions, edit, video) — Installs Elements, reusable video components such as titles, backgrounds, charts and caption styles, into a Remotion project with npx remotion elements use.
- **[map-animation](https://github.com/GeltraxGT/Skill-Info/tree/main/Video/map-animation)** (Video, score 0.483; matched: graphics, video, motion) — This skill should be used when the user asks to "make a Vox-style map animation", "animate a map zoom", "draw a route on a map", "highlight a country/region", "use Google Earth Studio", "drop pins on a map and animate…

## Conflicts

None flagged (near-duplicate / same-phase description-overlap checks in `composer/workflow.py`).

## Reading this composition honestly

All eight picks are Video-category skills and every one is relevant (captions, motion graphics, editing, map animation for a travel piece). The flip side: they all land in a single "build" phase, because the phase rules map video production to build and no discover/ship skill out-scored them for the top 8. A real workflow would still need a publish step the composer did not invent.

## Reproduce it

```bash
python3 -m composer compose "edit a travel video with motion graphics and captions" --out demos/travel-video-motion-graphics
python3 scripts/render_demos.py  # regenerates this README, index.html, demos/index.json
```

Outputs in this folder: `composition.json` (machine-readable composition with evidence), `SKILL.md` (the generated combined skill), `plan.md` (workflow plan), `index.html` (static page for the web gallery).

> Retrieval + template composition, no LLM: skills were selected by hybrid BM25 + TF-IDF lexical retrieval over the Skill-Info catalogue metadata, ordered into phases by documented category + keyword-cue rules, and the SKILL.md / plan were rendered from templates. Scores and matched terms are evidence, not judgement — check each pick before loading it.
