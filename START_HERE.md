# Start here

For the consolidated local production workspace, read `LOCAL_WORKSPACE.md` when present.
It identifies the active production folders and preservation checks. Historical files under
`output/legacy-workbench/` are references and never override the current instructions or code.
See `docs/LOCAL_WORKSPACE.md` for the portable consolidation and preservation-ledger workflow.

For a first local video session, the agent runs `python -S scripts/quickstart.py --browser` (add `--smoke` to verify a demo render). Missing system prerequisites are reported explicitly. Read [style and feedback contract](skills/creative-director/references/feedback-loop.md).

For a film, start with `studio.py plan "BRIEF"`. Use the returned route and the viewer's local style profile. Open the three-film HTML gallery returned by the render. See [Film review](docs/FILM_REVIEW.md) for spoken selects, moving openings, feedback and editable ShotCraft scenes.

1. Read `AGENTS.md` and `skills/creative-director/SKILL.md`. Choose video, website or ui-motion. Narrow revisions reuse the existing brief and tools.
2. Inspect the project and supplied references. Reuse known answers; ask missing material questions. Show two or three distinct directions with concrete scene/section placements when undecided. Do not treat silence as approval.
3. Run `python -S studio.py skills plan --mode MODE`. Prepare missing sources with `skills setup --mode MODE`, then `skills check --mode MODE`. Source preparation does not install or test upstream runtimes.
4. For websites, preserve the target project's stack. Read website, anti-slop and humanizer modules. Check the actual page and existing project tests; no video job or renderer is needed.
5. For films, install Python 3.11+, Node 22+ with npm, FFmpeg/ffprobe. Run `python -S studio.py setup`, then `python -S studio.py doctor`. Setup installs locked Node dependencies, not system runtimes. Doctor is offline and does not inspect accounts.
6. Try `python -S studio.py demo --format 9:16 --render` for HyperFrames. For the current README film, prepare the optional engine as in `docs/KINETIC_FILM.md`, then run `python -S studio.py kinetic demo --render --res 720 --samples 2`. Both use supplied materials, not paid generation. First render may need Chromium.
7. For original films, use `studio.py new`, fill real intake/research/storyboard and follow `docs/PRODUCTION.md`. HyperFrames is the local HTML renderer. Native Hypermotion requires verified desktop/CLI and a short export test; see `docs/HYPERMOTION.md`. Never silently substitute a requested engine.
8. For an existing storyboard, consider `python -S studio.py director plan JOB --profile explainer|demo|launch` and `director qa`. Read `docs/DIRECTOR_SUITE.md`: optional Argo/Explainroo/Huashu handoffs are not themselves renders. Measured word cues can produce SRT, and point feedback is a pending change request, not a finished edit.
9. Review actual frames and audio or the running website. New video sources require a new render receipt. Probe, review and package the same file. A successful encoder is not creative approval.

Typography-led launch or teaser: `studio.py route kinetic-launch`, `skills/kinetic-launch/SKILL.md`.
Use `kinetic prepare JOB` and `render-kinetic JOB`; the optional engine has its own motion checks and
16:9 composition contract. Do not silently substitute HyperFrames or claim UI polish covers its 3D layers.

Walking presenter, kinetic captions and text behind the subject: `studio.py route kinetic-walk-talk`,
`skills/kinetic-walk-talk/SKILL.md` and `docs/KINETIC_WALK_TALK.md`. Create a 9:16 job with
`--kind kinetic-walk-talk`, then use `walk-talk prepare JOB --mode footage|recording|ai`.
`walk-talk compose JOB` builds HyperFrames sources from registered footage and real text timings.

Use `studio.py resume JOB` for incomplete film stages. Films stay in `output/jobs/<id>/`; websites stay in their target project. Never fabricate answers, rights, connectivity or review.

Portable installation: `docs/AGENT_SETUP.md`. All 38 upstream sources: `scripts/bootstrap_library.py`; the full collection is optional for the first render and focused skill paths. Use `python -S studio.py styles list` and `python -S studio.py unslop-story` for Opus 5.5 video styles and Before->After UI transformation stories.

Coded animation where each motion needs its own curve (`/ruch`): `skills/ruch/SKILL.md`, `python -S studio.py ruch curves|density|lint`, warm-up example `examples/ruch/`.

Openers, promos and coded explainers: read `skills/creative-director/references/motion-not-slides.md`, draft the style brief with `python -S studio.py directions brief --for "..."` and run `python -S studio.py motion lint FILE.html` before `polish`.

Built-in motion presets (19, including the 2026 trend pack: liquid-glass, retro-film, grunge-street, audio-reactive, split-stack-captions, glitch-cut; see `skills/creative-director/references/trends-2026.md`): `python -S studio.py motion presets` or `python -S studio.py motion presets grainy-gradient`. From the repository root run `python3 -m http.server 8000` and open `http://localhost:8000/examples/motion-styles/`. Select a style and seek with the slider or `window.seek(seconds)`; these are canvas examples, not HyperFrames compositions or approved productions. See `examples/motion-styles/README.md`.

For an editing consultation, run `python -S studio.py directions session --for "temat filmu" --mode footage` (also `product`, `explainer`) and follow [Editing partner](skills/creative-director/references/editor-session.md). This prepares choices; it does not render or approve a film.

Instagram/Reels: read `skills/creative-director/references/reels-director.md` and run `python -S studio.py reels list` or `python -S studio.py reels plan "20 s rolka o produkcie"`. For an authorized registered reference, use `python -S studio.py reels inspect JOB --asset ASSET_ID --authorized-for-analysis` and inspect its measured contact sheet before saving observations. This is an editorial plan, not an approved render. Keep the existing job and evidence gates.

GSAP Motion Craft: `python -S studio.py gsap list` and `python -S studio.py gsap demo --render`. Read `skills/creative-director/references/gsap-motion-craft.md`; selected official guidance is bundled locally with its MIT license. Keep the existing HyperFrames/FFmpeg gates.

Local effect bank: `python -S studio.py prompts list/find/show` — 30 HyperFrames recipes, full text in `references/hyperframes-prompts.md`. Use `show ID` for the shared deterministic capture contract; these are not pre-rendered effects.
