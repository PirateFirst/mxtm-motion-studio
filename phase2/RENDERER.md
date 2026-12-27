# Phase II mobile parallax proof

The accepted Phase I master and original compressed AAC soundtrack are unchanged. The proof substitutes a newly rendered picture track only. It does not use GPT-generated images, Google Flow footage, a synthetic presenter, or new music. It is a procedural visual development specimen, not the publication-approved film.

## Source and reproduction

- `plan.json`: five camera cues from the Phase I narration, covering 42 seconds with a 41.541-second narration source. Output 360 × 640, 24 fps.
- `renderer.js`: Canvas renderer shared by the preview and deterministic proof. Invoke `window.MXTMPhase2Renderer.draw(ctx, timeSeconds, plan, assets)`. The asset map contains decoded element objects by stable identifier.
- `render_proof.py`: local Chromium/Playwright, Pillow and FFmpeg. It refuses to overwrite an existing output. It asserts plan shots contain no imported media; the standalone command cannot silently pick up private browser data.
- `test_renderer.py`: synthetic fixture negative checks for pending, rejected, and missing images, plus accurate attribution for an approved single-plane image movement. The fixture is a color rectangle; it is not a generated portrait.
- The Phase I master must be present one directory up as `Motion-Studio-Demo.mp4`. The render selects its existing AAC stream with stream copy.

From this directory:

```sh
CHROMIUM_EXECUTABLE=/path/to/chromium python render_proof.py --check-only
CHROMIUM_EXECUTABLE=/path/to/chromium python render_proof.py --name MXTM-Mandate-003-Phase-II-Parallax-Proof-review
CHROMIUM_EXECUTABLE=/path/to/chromium python test_renderer.py
```

Browser exports may use a device-supported codec and play the local narration and score assets. They are not promised to reproduce the deterministic MP4 hash.

## Spatial treatment

Every procedural shot draws fixed scenery in four separately translated, scaled and mildly rolled depth planes: distant architecture, midground, hero objects, and foreground frame. The Type, Camera, Light, Voice, and Music lanes are drawn into the center scene; editorial headings remain separately positioned and are not subjected to camera drift. The script cards open onto film, the timeline advances across channels, and the archive lights cross from lesson to technique. The close brings the atelier compass into view.

Image imports can receive an explicitly labeled single-plane camera move, **not** a true depth map. A clip is labeled an approved clip only after the director binds an approved exact version and an actual video frame is available. Missing or undecodable material falls back safely.

The first two contrast passes are retained as superseded visual iterations. The third lifts central midtones, adds a sunlit window and amber beams in the opener, and leaves editorial foreground readability intact. The contact sheet samples decoded H.264 footage, not a separate screenshot comp.

## Approved Phase I compass checkpoint

The separate four-second `MXTM-Phase-I-Compass-Parallax-Checkpoint-v2.mp4` is silent editorial B-roll under the pre-existing “A single timeline conducts…” narration, not a substitute for the full Proof v3 master. It uses the exact accepted Phase I frame at 20.000 seconds. `compass_parallax.py` derives a source-sky repair, a hand-matted center star, and a brass dial plane; editorial typography remains fixed. The camera travels laterally with visibly different near, mid, and far translation rates, never sliding the text or entire frame flat. The subtle rim support and atmosphere are newly drawn corrections; no centerpiece/presenter asset was invented. The report `compass-parallax-checkpoint-v2-qa.json` pins the accepted master, exact frame pixels, released glyph code, derivative hash, and verified format.

This is an isolated technical demonstration only; any incorporation into a new publishable film requires the owner’s creative approval. The repeatable render path requires Pillow, NumPy, FFmpeg, and the unchanged Phase I master. It refuses to overwrite its output.
