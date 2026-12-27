# MXTM Motion Studio | Mandate 003

Open index.html via HTTPS (or `python -m http.server 8080` locally). Select a production variant, preview the live Canvas timeline, jump between chapters, select music, and render video on-device. Download the separately verified pipeline-produced MP4 if your device cannot encode MP4. WebM is a clearly labeled on-device fallback. No third-party runtime CDN, login or telemetry.

## Reproduction

- Python 3.12, FFmpeg (including libx264), Pillow, Playwright and pinned Chromium headless shell.
- Install tools with `pip install -r requirements.txt` then `python -m playwright install chromium --only-shell`.
- Supply approved media in the repo root matching manifest.json paths (presenter.mp4 and/or presenter.jpg, narration.mp3, music.mp3).
- `python registry.py --verify` validates pinned public-safe registry bytes without modifying them.
- `python render.py --check-only` checks mobile viewports, frame determinism/motion, chapter navigation, browser encoding capability.
- `python render.py` renders actual timeline frames through the same browser renderer and encodes 360x640 H.264 MP4, mixes narration and continuous music, probes and decodes output.
- The pipeline refuses to overwrite a previously rendered master. Preserve it and use a versioned copy when revising.
- `python render.py --variant alternate` produces optional Gold edition master.
- Device render uses real-time MediaRecorder; it must remain foregrounded. No synthetic facial motion or identity substitution is claimed.

## Asset registry
registry.json tracks stable logical asset IDs with version-specific SHA-256, source description, file size, approval status, visibility and scoped permissions. Pending assets have no public path or file hash. Only publicly approved assets and safe metadata may be deployed. Private originals remain outside this repository.

## Registry operations
Default `python registry.py --verify` is read-only. Register an exact new asset hash using `python registry.py register ID PATH SHA256 --provenance DESCRIPTION --permissions SCOPE`; it remains pending. An authorized operator must explicitly approve the specific ID/version/hash and scope: `python registry.py approve ID VERSION SHA256 --author NAME --scope SCOPE --visibility "public demo"`. Bind a unique new production ID using `python registry.py bind PRODUCTION_ID MANIFEST_PATH`. Previous production records are never replaced. Superseded exact references remain verifiable in their preserved archive; automatic new bindings reject pending, rejected, superseded or non-public assets.

The Motion-Studio-Baseline-v1.zip archive is an immutable technical comparison snapshot (not an approved public master). The first release master fixes title clipping and low contrast. The browser-produced MP4 is validated, but uses VP9/Opus on the tested headless device; choose the verified H.264/AAC master for broader playback.

`python -m unittest test_registry.py -v` verifies six version/lineage/security cases. `python test_device_export.py` exercises the generated on-device download in a mobile viewport (requires ~42 seconds). On this cloud, official Playwright binary CDN denied downloads, so the test used @sparticuz/chromium 158.0.1 from npm, isolated and never shipped. Set CHROMIUM_EXECUTABLE to the alternate binary.
