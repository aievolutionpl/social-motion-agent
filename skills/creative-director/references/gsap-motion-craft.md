# GSAP Motion Craft — a film-specific layer

The official GreenSock skills are pinned as local MIT reference documents in [gsap-official/](gsap-official/source.json). These are five selected documents, not a second runtime and not a claim that the Instagram creator distributed these exact files. Read [core](gsap-official/gsap-core.md), [timeline](gsap-official/gsap-timeline.md) and [performance](gsap-official/gsap-performance.md) for a new GSAP animation; open [plugins](gsap-official/gsap-plugins.md) and [utils](gsap-official/gsap-utils.md) only for the relevant technique. For React or scrolling websites, consult the official upstream website-specific skill and use the target framework; never carry web interactions into a captured film.

## Film contract (overrides interactive-web advice)

- Keep the existing pinned GSAP/HyperFrames runtime and the existing job, render and review gates. No CDN, new npm dependency or external service is required.
- Build one paused finite master timeline. Label story beats, put explicit start states in fromTo, and use positions rather than timer chains. Sequence overlaps deliberately. Set all scene state before capture. The timeline duration must equal the composition; a hold is part of the duration.
- The same time must produce the same frame after forward, reverse and nonmonotonic seeks. Use the existing window.__timelines registration and a pure absolute seek; no random() inside tweens, autoplay, requestAnimationFrame loops, setTimeout, onComplete-driven DOM mutations, responsive autosplitting or user-input-driven ScrollTrigger/Draggable in captured scenes. Use measured beat and speech cues only. Avoid will-change on camera-scaled ancestors. Do not copy upstream interactive examples verbatim into film code.
- Use transforms and opacity first. Reserve SVG path morph/draw, masks and blur for a focal event; test actual frame pixels. Build word masks once after fonts are stable. Do not dynamically split text on resize mid-capture. Register only plugins actually used, from the locked local npm distribution. If unavailable, fall back to explicit transform/clip-path/opacity or a static SVG path, and report the limitation.
- Hold text long enough to read, change the speed and ease by purpose (see RUCH), not a constant bounce or an effects catalogue pasted onto every shot. For 9:16 review type and crop against current app overlay and actual phone playback. Never guarantee smooth first try or engagement.

## Recipes

| Technique | Implementation | Use |
| --- | --- | --- |
| Masked typography | SplitText words, masks, explicit fromTo, short stagger | Strong hook and editorial titles |
| SVG draw | DrawSVGPlugin from zero to complete path | Explainer, diagram, logo reveal |
| Shape morph | MorphSVGPlugin, fixed SVG source/target, timed reveal | Logo, graphic identity, visual transformation |
| Camera focus | Transform-only scale/translation with easing | Product detail and UI zoom |
| Match cut | Precompute FLIP start/end geometry before capture; animate transforms | Product/UI transitions; guidance only |
| Path motion | MotionPathPlugin with an explicit bounded timeline | Travel, process diagram; guidance only |

The first four have a runnable original demo. The last two are recipe guidance; do not claim they have rendered examples. Reuse templates/gsap-motion.js for the finite timeline, masked reveal, focus, draw, morph and seek helpers. The helper does not register plugins for you.

    python -S studio.py gsap list
    python -S studio.py gsap demo
    python -S studio.py gsap demo --render

The demo is a new silent synthetic 8 s, 1080x1920 job with original artwork. Run npm ci first, then inspect the returned source and MP4 if rendered. No reference screenshot or creator media is copied. The CLI status checks the Git blob identity of the imported docs and local runtime file presence, not browser execution. Chromium pixel tests exercise actual SplitText, DrawSVG and MorphSVG plus nonmonotonic seeking. The MP4 test uses the normal HyperFrames renderer and ffprobe/provenance checks. Inspect real frames manually before claiming visual approval.

Source: https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760 — original MIT documents and license included; the GSAP npm package retains its own license.
