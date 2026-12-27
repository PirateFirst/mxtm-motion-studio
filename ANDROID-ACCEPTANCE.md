# Android acceptance
1. Open the HTTPS studio URL, wait for the assets to validate, and select "Mandate 003 · The Atelier".
2. Tap Preview to begin local scene rendering and narration. Tap a chapter to seek or Restart to go back to the beginning.
3. Keep original music checked for continuous scoring. The approved presenter is intentionally not present: a neutral animated compass is used.
4. Tap "Generate video on this device" to exercise the browser recorder. Keep the tab foregrounded until completion; device capability, codec support, battery and thermal conditions vary. It downloads MP4 or an explicitly labeled WebM fallback.
5. For broad MP4 compatibility tap "Download verified MP4". The 360 × 640 H.264/AAC candidate master is 42 seconds and 2,038,819 bytes. Its SHA-256 is f30bafe6bbdf45a2a16b46c190141c8f090b0398b69edf6acf7b28185a674e32.
6. Open the downloaded file using the phone's video player. Both audio and video streams should run for the full 42 seconds.

Automated Chromium viewport checks at 360, 390, 430 and 1280 px passed. The independent 390 px touch/mobile emulation exercised selection, live playback advancement, exact download and full decoding. The actual browser recorder generated a 41.99-second 360 × 640 MP4 with VP9/Opus; the generated file fully decoded in FFmpeg. The pre-generated H.264/AAC master is the recommended compatibility download. Actual physical Android hardware/browser acceptance remains for the owner.

The public build has no private dependencies, external inference, tracking, credential fields or persistent server. Browser verification cross-checks exact file hashes, approvals, visibility and lifecycle; the build-time Python registry also enforces these and must pass before a new public asset is incorporated. This technical proof is not approval of subjective quality or the final presenter-based production.
