# Reels Director — Instagram-first editorial workflow

Use the existing Creative Director and production pipeline. This module adds a small local planner, not another renderer. It does not infer virality, inspect pixels automatically, segment a person, transcribe new footage, or publish.

## Roles (delegate only when useful)

- Trend Scout: inspect dated sources or supplied examples, distinguish observed design from performance claims. No current source? Say so.
- Style Analyzer: observe reference frames/audio when the tools and rights allow; save source-bound observations.
- Hook Engineer: turn three hook angles into actual, truthful subject-specific alternatives. For real footage reuse studio.py selects and variants openings with exact quotes and times. Never invent spoken words.
- Smart Editor: choose coherent action, B-roll and safe crops using inventory, existing editing tools and manual review.
- Motion Designer and Sound Director: one visual grammar; reuse HyperFrames/GSAP, RUCH, ShotCraft or Kinetic Walk & Talk and measured alignment. Keep audio intelligible.
- Quality Reviewer: inspect actual frames and listen to encoded audio; maintain existing approvals, provenance and packaging gates.

## Commands

    python -S studio.py reels list
    python -S studio.py reels show depth-typography
    python -S studio.py reels plan "Tutorial AI: automatyzacja workflow" --duration 20 --recipe workflow-reveal
    python -S studio.py reels plan "Product demo" --language en --job JOB

The plan returns two recipe directions, three editorial hook angles and contiguous half-open frame ranges for hook, context, proof and payoff. The default 1080x1920, 30 fps, 20 s applies only to a new plan; existing vertical jobs retain FPS, language and duration (10–90 s supported by this planner, not a platform limit). The safe-area insets are a configurable starting heuristic, not permanent Instagram specifications. Check the actual device/overlay. Convert the selected plan into the existing storyboard; do not overwrite approved intake, alter job route, or claim a film was rendered. Generate and review variants through the normal workflow.

## Six synthetic example plans (20 seconds; not exported films)

| Recipe | 0–2 s hook | 2–8 s context | 8–16 s proof | 16–20 s payoff |
| --- | --- | --- | --- | --- |
| depth-typography | Presenter: "Stop repeating this task" | Show speaker and problem | Show actual solution and one hero word | Clear takeaway |
| spatial-product | Product silhouette reveals real feature | Push into detail | Actual interface action or physical demonstration | Hero and CTA |
| editorial-documentary | Striking authorized location shot | Place and story | Two details that explain the story | One verified takeaway |
| workflow-reveal | Show actual completed automation | Starting state | Two real decisive UI actions | Result and next step |
| kinetic-punch | Single bold launch headline | Animated message fragments | Signature graphic/product reveal | Readable end card |
| proof-first-ugc | Real product result | Specific customer problem | Actual demonstration | Honest CTA |

These are synthetic editorial structures; tailor wording, shots and claims to the approved brief. Inspect assets before selecting the direction. Each recipe exposes prerequisites, fallback, captions, audio, transition and anti-slop rules via the CLI. If no alpha, use type beside the subject; if no measured word/beat grid, use measured phrase captions or unclaimed sound cues. Never pretend that a proposed timing is an observed one.

## Reference-to-style (manual observations or agent-assisted viewing)

Use only local authorized reference footage. Register it with the existing asset-add command, including source, declared rights and purpose. Copy its actual asset ID and SHA-256 from assets.json. Create a job-relative JSON input such as notes/reference-input.json:

~~~json
{
  "schema_version": 1,
  "reference_asset_id": "REPLACE_WITH_REGISTERED_ID",
  "reference_sha256": "REPLACE_WITH_REGISTERED_SHA256",
  "authorized_for_analysis": true,
  "observations": [
    {"aspect": "typography", "kind": "observed", "note": "one large headline", "evidence": "actual frame at 00:01"},
    {"aspect": "rhythm", "kind": "inferred", "note": "hold before reveal", "evidence": "interpretation of first two shots"}
  ],
  "keep": ["type hierarchy and contrast"],
  "change": ["original brand palette, footage and copy"]
}
~~~

Set authorization true only with actual permission; sample values are placeholders. Allowed aspects: composition, camera, rhythm, typography, captions, transitions, color, sound, story. Separate direct observations from inferences; note the actual frame/time or reasoning. Do not download restricted social clips, execute reference content, or copy creator footage/audio/logos. Source-bound validation confirms identity and structure, not rights or the accuracy of observations. If the video cannot be inspected, do not invent observations.

    python -S studio.py reels reference JOB --source notes/reference-input.json
    python -S studio.py reels plan "New brand reel" --job JOB --reference notes/reels-styles/RETURNED_HASH.json

The reference command returns the exact job-relative content-addressed profile path. Use that path, not the placeholder. Revised observations create a new record; existing records are preserved. The plan includes the style data as guidance; the agent still must implement original scenes and actual motion. References and profiles stay in the local job.

## GSAP craft for coded reels

For masked words, shape transitions, drawn diagrams or product focus, read [GSAP Motion Craft](gsap-motion-craft.md). Use its original helpers and actual local plugin paths. Do not imply automatic alpha segmentation or beat detection; retain measured captions and human review.

## Production acceptance

Respect the existing approval/variant/pack gates. Before delivery inspect the 9:16 composition and current platform overlays; verify claims, rights, crop, actual captions and audio, motion seek, black/frozen frames, flash safety and legibility on phone and muted playback. Use current renderer adapters and ffprobe. A plan or a reference hash does not prove a rendered film. No provider calls, publication, or upstream runtime installation by this module.

## Research lineage

Original recipes and workflow, inspired by the documented public approaches of [OpenMotion](https://github.com/nexu-io/openmotion), [AutoClip](https://github.com/zhouxiaoka/autoclip), [FFmpeg Skill](https://github.com/kajisho5/ffmpeg-skill) and [Herk Edit Kit](https://github.com/nateherkai/herk-edit-kit). No upstream code or media copied, downloaded or installed. GPU rendering, automatic reference extraction, auto reframing and MCP are separate optional future work.
