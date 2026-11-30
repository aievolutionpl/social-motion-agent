# Video and motion trends, late 2026

Use this when a brief says "make it current", "trending", "TikTok/Reels style" or leaves the look open. A trend is a starting vocabulary, not a direction by itself: pick one that fits the subject and audience, then take palette, type and imagery from the brand brief. Most of the source material below comes from tool vendors and design blogs, so treat it as a directional signal, not performance data. Never tell a client that a trend "performs better" without their own analytics.

## Trend → preset map

Each preset is a deterministic Canvas demo in `examples/motion-styles/` (`?style=SLUG&t=SECONDS`). `python -S studio.py motion presets SLUG` returns its palette, parameters and a `trend` block with `use_for` and `avoid`.

| Trend | Preset | What it looks like | Good for | Watch out |
| --- | --- | --- | --- | --- |
| Bold minimalism + liquid glass | `liquid-glass` | blurred, magnifying glass panels over a living gradient field, specular sheen, one orbiting lens | app/SaaS launches, UI reveals, premium tech | Glass needs moving content behind it or it reads as a flat blur. Check contrast of text on glass. |
| Retro film / cinematic opener | `retro-film` | 24 fps gate weave and flicker, light-leak sweep, dust, sprockets, serif title card, timecode | lifestyle, travel, brand story, music | Choose two or three artifacts. Quantize jitter to the film fps, not the render fps. |
| Grunge street opener / cutout craft | `grunge-street` | xerox paper, stencil word slammed on each beat, tape, spray splats, stop-motion jitter at 12 fps | fashion, streetwear, music, events | At most two full-field color snaps per second. Cuts land on a measured beat, not a guessed one. |
| Audio-reactive / beat-sync | `audio-reactive` | radial spectrum, kick rings and a pulsing word driven by a kick/snare/hat envelope | music drops, audiograms, DJ/event promos | The preset uses a synthetic envelope. A real film must analyse the actual track (beat grid, onsets) before you call it synced. |
| Stacked split-screen + word-by-word captions | `split-stack-captions` | 9:16 frame: story/speaker on top, a satisfying retention loop below, karaoke-highlighted captions on the seam, 1.8 s hook, progress bar | podcast clips, talking head, UGC, education | Captions need measured word timestamps. Keep them out of the platform's right-side buttons and bottom caption area. |
| Glitch / high-energy transitions | `glitch-cut` | band displacement, chromatic fringe, mosh blocks and scanlines that mask a hard cut between scenes | tech launch, gaming, drop reveals, hook transitions | Use it on one or two reveals, not every cut. Keep flashes below three per second. |

Trends already covered by the existing presets:

- Mixed-media collage → `cartoon-collage`, `decollage-time-layers`, `flat-pop`
- Typography-led motion → `poster-color-block`, `brutalist-mono`, plus the `kinetic-launch` route
- Video-essay / documentary realism → `visual-journalism`
- Grain and texture as warmth → `grainy-gradient`, `riso-print`

## Format rules that hold across platforms

1. **Design vertical first.** Compose for 9:16, then derive 1:1 and 16:9. Do not crop a landscape master and hope.
2. **The hook is the first 1–2 s.** It needs a moving image *and* on-screen text. Silence-safe: most viewers start muted.
3. **Captions are part of the design.** Word-level highlight, 2–3 words per group, heavy stroke or pill for contrast. Timings come from transcription with word timestamps (see Director Suite), never guessed.
4. **Retention loop.** Change something visible every 1.5–3 s (cut, push, caption change, b-roll). An ending that loops back into the opening earns rewatches.
5. **Package per platform.** TikTok tolerates more on-screen text, Reels favours cleaner frames, Shorts rewards a tight question → answer. Respect each platform's safe zones.
6. **Commit to one look.** Keep an aesthetic for a run of posts so the audience learns it. Switching every video dilutes recognition.

## How to use this in a job

1. Run `python -S studio.py directions brief --for "SUBJECT"` and pick 2–3 candidates. Add one trend preset as an option only when it fits the subject.
2. Show the candidates with the lab link (`examples/motion-styles/?style=SLUG`) and a concrete scene placement for each ("glitch-cut masks the cut from problem to product at 0:04").
3. Build the selected effect in the real HyperFrames/GSAP composition with the brand's assets. The Canvas preset is a reference for timing and structure. It is not a renderer.
4. Inspect the actual export: frames, captions in safe zones, audio sync with a measured beat grid.

## Sources

- [11 Editing Aesthetics Dominating Short-Form in 2026 — OpusClip](https://www.opus.pro/blog/editing-aesthetics-dominating-short-form-2026) (vendor)
- [Video and Motion Creative Trends 2026 — Graphic Design Junction](https://graphicdesignjunction.com/2026/01/video-and-motion-creative-trends-2026/)
- [Latest CapCut editing trends — CapCut](https://www.capcut.com/help/latest-capcut-editing-trends) (vendor)

All six presets are original Canvas implementations. No code, footage or artwork from these sources is included.
