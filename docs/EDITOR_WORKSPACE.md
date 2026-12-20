# Editor workspace

For the three-film gallery, spoken selects, profile ratings and moving openings see [Film review](FILM_REVIEW.md).

Local tools support the editing conversation. They use existing jobs, registered assets and renderers. Python standard library + FFmpeg/ffprobe are required; HTML review needs a browser. No account or paid provider is required.

Use `JOB` below as the existing `output/jobs/<id>` path. Register files first with `studio.py asset-add --help`; originals are copied into the job and source/rights remain in assets.json.

## 1. Media inventory

```bash
python -S studio.py editor inventory JOB
```

Produces a versioned HTML contact gallery and JSON with dimensions, duration, FPS, audio presence, SHA, sampled frames, detected visual scene boundaries and silence events. Invalid media are reported individually. Scene boundaries are candidate edit ranges, not a claim that a shot is good, sharp or semantically relevant. The agent inspects samples and listens to footage before making selections. Audio presence does not imply speech. Long media may exceed the five-minute per-command timeout; split or inspect selected assets separately rather than claiming analysis completed.

## 2. Three visual directions

```bash
python -S studio.py editor directions JOB
```

Creates three SVG styleframes and a comparison gallery at job aspect ratio: editorial, kinetic and diagram. Uses the job title and saved palette where present. These are initial composition studies, not generated product imagery or finished scene designs. The agent adapts imagery, font and story to the brief and shows the user the alternatives. No automatic selection or approval occurs. Build the chosen motion sample through the normal renderer.

## 3. Project preference memory

Write `JOB/source/preferences-update.json`:

```json
{"values":{"palette":["#fff8ee","#182a35","#d54b31"],"font":"brand font","pace":"calm opening, fast middle","keep":"large product details","avoid":"glitch transitions","style":"editorial"},"evidence":"Actual user instruction or feedback"}
```

```bash
python -S studio.py editor preferences JOB --source source/preferences-update.json
python -S studio.py editor preferences JOB
```

Values merge, previous values and evidence remain in history. Scope is this job only; no global client memory is read. The agent reads these preferences before later scenes and revisions. The gallery applies palette automatically; the remaining preferences are creative guidance, not automatic font installation or pacing implementation.

## 5. Editable plan connected to rendering

```bash
python -S studio.py editor plan JOB
python -S studio.py editor plan JOB --source source/proposed-timeline.json
python -S studio.py render-assembly JOB
```

The plan is the existing timeline.json, not a second competing timeline. Example:

```json
{"clips":[{"asset_id":"REGISTERED_ID","in_sec":1,"duration_sec":4,"fit":"cover","keep_audio":true}],"audio":{"voice":null,"music":null,"music_gain":0.12}}
```

Use real IDs and enough clips to match job.duration_sec. Application validates finite values, registered sources, available picture, source ranges, fit and total duration, then backs up the old timeline. Changing duration is explicit in job.json; no hidden retiming of narration. Existing renderer supports cuts, contain/cover and voice/music; this command does not add arbitrary layered effects or caption tracks. Render evidence becomes stale when timeline changes, through the existing fingerprint mechanism.

## 8. Version-specific review

```bash
python -S studio.py editor review JOB --render renders/current.mp4 --previous renders/older.mp4
```

Open the returned page using a local HTTP server scoped to JOB, e.g. `python -m http.server 8765 --bind 127.0.0.1 --directory JOB`. The page shows both videos, supports frame-position/time comments and saves them to browser storage keyed by render SHA. Export JSON for durable transfer. Place the downloaded file inside JOB, then:

```bash
python -S studio.py editor feedback-import JOB --source source/feedback.json
```

Import validates the render hash, duration and normalized coordinates. Imported comments are open requests, never automatically applied edits or human acceptance. The agent reads the saved notes, implements agreed changes and renders a new version. Comparison uses separate player controls. Local storage is not a server database; export before switching devices. The review page has no remote dependencies or write API.

## 9. Export QA

```bash
python -S studio.py editor qa JOB --render renders/current.mp4
```

Decodes the full export, compares dimensions/duration with the job, checks required audio and reports black/frozen intervals, volume statistics, integrated LUFS and measured true peak. Exit 1 means a technical mismatch; decode errors also fail. Report is bound to SHA. Black/freeze events are review candidates: deliberate holds and black transitions may be correct. This does not establish text clipping, caption readability or subjective quality; those remain explicit visual/audio checks. Existing probe/review/pack gates still apply.

## Frame and audio review

```bash
python -S studio.py editor dailies JOB --render renders/current.mp4
```

Use an actual export. Open the returned `review_page` with the same local server as for `editor review`. Buttons jump half a second before each flagged event. Play the passage, check it at normal speed and leave a comment on the affected frame. The report in `notes/` includes the render SHA-256 and never marks the version approved.

- **Cadence.** FFmpeg measures luma changes at 160 × 90 and checks presentation timestamps. Six or more successive runs of two to four nearly identical frames suggest repeated motion, for example a 24 fps segment inside 60 fps. Ranges start at zero and exclude the end frame. Still holds break the pattern. Deliberate animation on twos can trigger it. A moving overlay can hide it. Use `editor qa` for longer freezes.
- **Audio.** The first audio stream is measured in 5 ms windows. A rise of at least 9 dB over the recent 40 ms median reaching −36 dBFS or louder is a candidate, with an 80 ms interval between detections. The closest candidate within half a second is compared with each visual hit. Positive `delta_frames` means audio arrived later. A difference greater than two frames or no nearby attack produces a review cue. Speech and noise can produce similar changes. These measurements cannot establish music beats, lip sync or artistic intent.
- **Limits.** Hard-cut candidates come from FFmpeg `scdet` at threshold 12. Fades and small changes can be missed. Variable or unverified frame timing skips cadence and frame-based audio comparison. Missing audio is reported separately. Keep using the normal probe, technical QA and approval steps.

To check a particular action, copy the render's `sha256` into `JOB/notes/hits.json`. List the actual visual frames counted from the first picture. These markers replace scene detection for the comparison. Keeping annotations under `notes/` preserves render provenance.

```json
{"render_sha256":"REPLACE_WITH_RENDER_SHA256","hits":[{"frame":30,"label":"Logo lands"},{"frame":72,"label":"Cut to demo"}]}
```

```bash
python -S studio.py editor dailies JOB --render renders/current.mp4 --source notes/hits.json
```

For a synthetic example with an attack six frames after a cut, use an existing test job. Replace JOB with its path and choose a fresh filename.

```bash
ffmpeg -n -f lavfi -i "color=black:s=320x180:r=30:d=1[a];color=white:s=320x180:r=30:d=1[b];[a][b]concat=n=2:v=1:a=0" -f lavfi -i "sine=d=0.05,adelay=1200:all=1,apad=whole_dur=2" -r 30 -c:v libx264 -c:a aac JOB/previews/offset.mp4
python -S studio.py editor dailies JOB --render previews/offset.mp4
```

## OpenTimelineIO handoff

```bash
python -S studio.py editor otio JOB
```

This reads the current assembly `timeline.json` and validates registered media hashes and usable stream durations. It writes a new `notes/assembly-*.otio` with a picture track and optional camera audio, voice and looped music. Picture boundaries are rounded cumulatively at the job rate. Muted camera spans become gaps. Media with unverifiable durations should be remuxed and registered before export.

Keep the OTIO file in `notes/` and the referenced files in the sibling `assets/` directory. Only transfer files you may share. Check the receiving editor's OTIO support and relink if needed. Inspect still durations, cuts and audio offsets. Fit and music gain are metadata. Rebuild sizing, effects, graphics, ducking and loudness in the destination. This exports an edit decision from clips, without converting HTML scenes or embedding media.

The [VFX tool list](https://x.com/Y0urDumble/status/2134381434077098235) and [motion workflow](https://x.com/i/article/2132138475935744000) inspired these local tools. The interchange format is [OpenTimelineIO](https://github.com/AcademySoftwareFoundation/OpenTimelineIO). The Python core requires no OTIO package.
