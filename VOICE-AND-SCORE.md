# Sound provenance and regeneration

The 42-second neutral film uses original text, a new Kokoro narration from the established Pirate First voice profile and an original procedural instrumental score. The presenter likeness is not fabricated: the approved exact visual asset remains pending recovery. The voice is synthetic narration, not a new recording by the owner.

- Voice: Kokoro ONNX wrapper 0.4.9; model release model-files-v1.0; int8 model, am_michael, speed 1.2 and en-us. Full original narration duration 41.541s, five measured scene segments in narration-cues.json. The model/voice-bank files are not included or required for browser rendering.
- Score: original oscillator synthesis, no external samples, no borrowed melody, seed 203. 60-second source; cropped at 42 seconds per film, no voice-triggered volume changes. The studio's user-facing music setting is a constant gain.
- Native FFmpeg 7.1.6 compiled for Linux used for MP3 audio and H.264/AAC master; no executable redistributed.

To regenerate audio intentionally for a **new production version**, use a separate working directory (do not overwrite an approved asset), `pip install kokoro-onnx==0.4.9 numpy==2.3.5 scipy==1.17.0` and a local FFmpeg installation. Obtain model files from the official repository release and verify their SHA256 values in PROVENANCE.json. Run `python generate_narration.py --model /path/to/verified-model.onnx --voices /path/to/verified-voices.bin` and `python generate_score.py`. Different inference/runtime versions can produce different bytes; newly produced bytes must receive a new immutable registry version and explicit approval. Browser users only download the small precomputed audio assets.

This film is a technical neutral specimen, not the approved presenter-based flagship LITCORE production.
