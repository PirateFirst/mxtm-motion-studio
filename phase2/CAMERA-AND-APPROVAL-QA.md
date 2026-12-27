# Phase II · Creative release gates and asset lineage

**Current slate:** directing package only. It does not claim to have generated a GPT start frame, rendered a Flow clip, approved a fallback, or released a film. A renderer may produce a synthetic internal proof independently; label its actual source per shot and never call it Flow footage.

## Authorization checkpoints

| Step | Entry condition | Record before continuing |
|---|---|---|
| Create a GPT starting frame | Owner explicitly authorizes generation for the exact shot or named batch. S01 presentation is not consent; a one-frame yes does not extend to S02–S05, variations, or retries. | Exact authorized activity and scope, owner decision reference, prompt version, frame SHA-256, dimensions, source/provider. |
| Start Google Flow | Use the reviewed exact starting frame for its stated role, only via the authorized workflow and budget. A still's generation or aesthetic acceptance does not by itself authorize an upload, extra spend, retries, or stylized alternatives. | Approval scope, input tuple (frame + prompt + model/config), clip SHA-256, measured dimensions and duration, version, any provider limitations. |
| Use a fallback | Document why Flow footage is unavailable for that shot. Use render-authored depth layers for the synthetic proof, or a separately approved plate for a cinematic parallax fallback; do not silently reuse the GPT start frame. | Method, approved plate hash if used, editable layer/source hashes, version, reason and selection status. |
| Add an avatar | Exact approved canonical identity version plus authorized usage and reference eligibility; no fallback face or talking presenter. | Avatar source hash, matte/source dependencies, track boundaries, crop and lip-sync/proportion checks. Leave unselected until those gates pass. |
| Select or publish | Selection and publication are distinct. A request to generate or review a shot does not authorize publication. Never select rejected/superseded material by default. | In/out handles, role, timeline revision, QA outcome, exact asset-version hashes, approval references and artifact/destination if published. |

## Creative rubric (per shot)

Score **0** (fails), **1** (functional internal proof) or **2** (reviewer can see the requirement on the phone output). Publication standard: every row is 2. Mark actual results, not intent. Rework or route to an explicitly labeled fallback if a clip fails a hard gate.

| Check | Score 2 evidence |
|---|---|
| Script-to-picture | Action demonstrates the precise cue: a tool works, a sequence becomes a usable scene, instruments share a timing event, failure and improvement coexist, then the same atelier is resolved. It still makes narrative sense muted. |
| Composition | Focal subject reads quickly at 360 px width, frame is native-feeling 9:16, and editorial safe zones and lower captions do not obscure the action. Dark areas retain detail. |
| Camera and continuity | Camera feels physical; no sliding floor or perspective snap. Anchor objects maintain consistent orientation and materials, and the specified color/shape match cut is recognizable. A slide and a zoom are not interchangeable. |
| Motion and anatomy | Subject animation reflects a real task. Hands are proportionate, tools do not warp, instruments stay anchored, and nothing visibly loops for the sake of stretching provider duration. |
| Editorial timing | Existing narration is intact. Visual reveal fits the cue; decisive action is not hidden behind a transition; no invented word timings. Final typography is stable through the sign-off and legible over motion. |
| Source honesty | Clip mechanism, actual dimensions and fallback status match the ledger. A parallax proof is not advertised as Flow or cinematic acceptance. No generated sound is silently mixed into the accepted narration track. |

**Hard gates:** no presenter/identity substitute; no overlay/logos baked into generated source; no unapproved asset; no unresolved rights, access, spend, or selection flags; no published claim based on a checker alone. Compare adjoining outgoing/incoming frames and play the whole master on a phone. If an avatar is authorized later, inspect mouth visibility, spoken-phoneme sync and natural head/hand gestures at several points; also hold framing far enough to avoid uncanny close-up and do not lower the acceptance bar for uncanny motion. References and exact approved components must not be replaced by a merely similar face.

## Lineage contract

The plan pins local Phase I narration, transcript and cue file hashes. A versioned asset record should provide:

- Stable asset ID **and** immutable version hash for input, derivative and render, together with path or provider media ID; do not infer remote commit identity from a local copy.
- Source origin, actual role, provider/model/config if generated, exact prompt text or prompt-file SHA-256; list each immediate dependency by its exact hash.
- Original audio hash, source cue hash, plan hash, composition revision, footage refs and trim/retime, fallback refs, avatar/matte if used, typography references, renderer configuration and output SHA-256. Preserve the voice and transcript unchanged in any cut advertised as the approved take.
- Explicit status for generated, reviewable, accepted, rejected and superseded versions. Preserve history; prohibit automatic selection of inactive versions. Record credit/spend and any upload or approval boundaries rather than assuming them from public documentation.
- Separate acceptance record for actual picture quality and Android playback, including player/device coverage and what was not tested.

Matching a local file hash is evidence of those exact bytes. It is not proof of owner approval, publication, creator rights, or of a corresponding remote commit.
