# Phase II technical intelligence

Verified on 2026-12-27 UTC. This is a browser-first, zero-mandatory-service workflow; no external video-generation request was made and no credits spent. Candidate versions are not claims of integration.

## Selected practices

- **Native Canvas 2D**: one deterministic scene clock, each camera/layer's offsets calculated from normalized shot time, not a cumulative `requestAnimationFrame` delta. Use separately approved foreground/midground/background plates at shallow depth; a single image may be cropped and tracked but not represented as true articulated character motion. Overscan source edges, bound offsets and scale, preserve a static floor plane, feather genuine cutout alpha if present. `drawImage` supports bitmap, video, and canvas sources. https://developer.mozilla.org/en-US/docs/Web/API/CanvasRenderingContext2D/drawImage
- **Local import**: user-chosen File objects via file input; check type, size, decode and duration; keep imported references session-local by default, warn before setting a persistence or publication destination. Revoke object URLs on replacement or unload. No upload is implied by import. https://developer.mozilla.org/en-US/docs/Web/API/File_API/Using_files_from_web_applications
- **Playback/render**: continue the Phase I Canvas timeline and native MediaRecorder path. `captureStream` requires origin-clean input and produces real-time media; probe `isTypeSupported`, collect chunks, check output MIME and playback, and offer the verified pipeline MP4 if local MP4 encoding fails. Never relabel WebM as MP4. WebCodecs is optional, secure-context and device dependent; probe config, enforce backpressure and close frames. MP4 needs muxing in addition to encoded chunks. https://developer.mozilla.org/en-US/docs/Web/API/HTMLCanvasElement/captureStream ; https://developer.mozilla.org/en-US/docs/Web/API/MediaRecorder/isTypeSupported_static ; https://developer.mozilla.org/en-US/docs/Web/API/WebCodecs_API/Using_the_WebCodecs_API ; https://developer.mozilla.org/en-US/docs/Web/API/VideoEncoder/isConfigSupported_static
- **Offline reproducibility**: retain baseline's pinned local FFmpeg/Chromium pipeline as machine fallback. FFmpeg license depends on build options (mainly LGPL, GPL for selected optional parts); no redistribution of a bundled binary is required. https://ffmpeg.org/legal.html

## Google Flow: optional, manual handoff only

Official instructions describe image references/ingredients or start/end frames on both desktop and Android. Open a project; select Video, choose Frames or Ingredients, select the approved image from local files, add the corresponding shot prompt, review the chosen aspect/duration and available options, then generate only under separate authorization. The output is externally generated footage, not a browser-native render; inspect it for identity, continuity, seams and motion, and import only an approved output as a local file. No account recovery, credential reset, credit purchase, API integration or automatic upload in this phase. Do not send private repository assets to any external model without owner approval. A plain reference or a reference with segmentation can improve consistency, but is not an assurance of likeness.

- Desktop: https://support.google.com/flow/answer/16353334?hl=en-0
- Android: https://support.google.com/flow/answer/16353334?co=GENIE.Platform%3DAndroid&hl=en-GB

## Public repository candidates (read-only)

| Candidate | Verified license/version | Decision and reason |
|---|---|---|
| [Three.js](https://github.com/mrdoob/three.js) | MIT; r188 latest release metadata on Dec 21 | Optional for real 3D, unnecessary for bounded 2.5D layered shots; avoid downloading whole repo or WebGPU-only requirements. |
| [Mediabunny](https://github.com/Vanilagy/mediabunny) | MPL-2.0; v1.66.8 Dec 15 | Optional for future container muxing; pure TypeScript, tree-shakable; file-level MPL compliance. Native MediaRecorder and CLI suffice now. |
| [Anime.js](https://github.com/juliangarnier/anime) | MIT; v5.1.0 Dec 16 | Defer; native eased time sampling is smaller and deterministic. |
| [Motion](https://github.com/motiondivision/motion) | MIT; active Dec 26 | Defer; UI animation library, not needed to render frames. |
| [Remotion](https://www.remotion.dev/docs/client-side-rendering) | Custom license; v4.0.551 Dec 21 | Defer; browser renderer useful, free for individuals/teams up to 3 but client-side renders send telemetry and legal terms apply. https://www.remotion.dev/pricing |
| [GSAP](https://gsap.com/standard-license/) | Custom no-charge license | Defer; competitive visual-animation-builder restrictions. |
| [FFmpeg WASM](https://github.com/ffmpegwasm/ffmpeg.wasm) | MIT wrapper, v0.13.0; FFmpeg core terms separate | Defer; larger browser memory/download burden vs available local CLI. |
| [Whisper](https://github.com/openai/whisper) | MIT; v20250625 | Defer; existing verified voice cues obviate runtime model. |

No new dependency is required. If a future component is adopted, record the exact artifact/version/content hash, license notice, source URL and integration status in the public-safe provenance ledger, review advisory/feed status, pin dependencies and avoid runtime CDNs. Do not publish tokens, private asset paths, raw exports or unreviewed media. No claim of exhaustive vulnerability screening or artistic/identity validation is made for catalog-only candidates.
