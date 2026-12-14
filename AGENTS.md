# Footage Reels — canonical shared project instructions

This file governs both Codex and Claude Code. CLAUDE.md imports it with `@AGENTS.md`;
never maintain a second copy of the rules. The shared files and saved project state
are authoritative project knowledge; private agent memory is not a substitute.

This is C:/footage-reels, separate from C:/music and its illustrated alfaaz reels.
Keep assets, notes and deliveries apart. No teal/wine branding, illustrated couple,
AI-generated backgrounds, font H or teal masters belong here unless explicitly requested.

## Default trigger and workflow for new Footage Reels

When the user says “make a reel on this” or requests a new footage reel in equivalent words, automatically prepare the combined review in C:/footage-reels, then stop for the user’s approval before rendering the reel. It applies in fresh chats and with any existing main renderer. Read docs/SIGNATURE_INTRO.md. Do not require opening Studio. Follow explicit overrides, including a chosen hook, a different template or no intro. A creative preference alone does not approve the final render. Leave completed reels intact unless asked to change them.

1. **Understand the recording.** Listen to the actual selected interval. Check the sung lyrics, poetry or shayari against the recording and saved transcript. Identify the speaker's emotion, the relatable situation and the visual story. Use the supplied media as source material. If the recording or passage is genuinely missing, ask for it.
2. **Write five fresh hooks.** Review library/hook_history with python engine/render_intro.py --history. Use your own language reasoning without external AI APIs. Write five distinct, natural Roman Hindi or Urdu hooks of 4–9 words each. Use a familiar everyday detail, an emotional question, a relatable statement, an unspoken feeling, a confession, a realization or occasional POV. Let the opening set up a thought the main passage answers. Avoid direct lyric repetition, generic lines, forced slang, excessive poetry and reused ideas. Never draw from a fixed bank or example jobs.
3. **Score and recommend.** Use the rubric below. Recommend the highest-scoring eligible hook unless the user chooses one. A recommendation is provisional until the user approves the combined preview. End with exactly one emotionally appropriate emoji and highlight exactly one meaningful word using the existing yellow script. Check readability at the preset size. Rephrase an overlong candidate. Save the source, selected passage, meaning, stable reel_id, five candidates, scores and accents with the job. Tell the user the chosen hook and briefly explain its connection to the content.
4. **Preserve Intezaar.** Use the protected preset unchanged. Only the hook wording, highlighted word and final emoji vary. Keep its saved audio and effects, black background, white serif and yellow handwritten typography, font sizes, centred placement, original reveal timing, light leaks and film burns. The final burn starts at frame 101 (3.367 s). The title holds through frame 116. Never generate a replacement design or new intro music by default.
5. **Prepare the combined review.** Follow the mandatory approval procedure below. Only the preview assets may be generated before user approval.
6. **After approval, edit the main reel.** Follow the existing footage selection, source, approval and resume rules below. Prefer natural phone-style footage that fits the emotion, with the strongest suitable shot first. Match cuts to musical beats and phrases, apply the established cinematic grade, and sync readable lyrics to the actual recording. Keep main footage and lyric timing relative to the main song.
7. **Combine once.** Use engine/render_intro.py with a signature job, or use main_reel to prepend the signature to an existing house renderer's completed edit. Avoid a second intro on resume. The intro alone occupies the first 117 frames at 30 fps. Its audio ends and the independent main recording begins at exactly 3.900 s (sample 187200 at 48 kHz). No stretch, gap or overlap by default.
8. **Verify and deliver.** Review the title, emoji, highlight, film burn, cut, first footage frame, lyric timing, overall visuals and audio independence. Use engine/verify_intro.py for clips jobs or engine/verify_signature.py for attached edits. Retain the renderer's successful hook history and receipt. Follow the project QA and delivery rules below for the combined 1080 × 1920, 30 fps upload, covers and captions. Distinguish Drive-folder verification from confirmed cloud upload.

### Mandatory combined preview and user approval

For every new reel, both Codex and Claude Code must present the following together in **one chat response** before starting any full render, including a main-only intermediate, background render or queued final build. Show the actual media inline or link directly to the local previews. The user does not need to open Studio.

- **Five hooks.** Number all five fresh options, show their scores out of 100 and clearly mark the recommended hook. Briefly explain why it fits the selected passage. Show the user’s own choice if supplied.
- **Playable intro preview.** Generate the actual 3.900-second Intezaar preview with the proposed wording, yellow word, single final emoji, original audio, animations and burn. Use the --hook-preview command in docs/SIGNATURE_INTRO.md. A description, still or stock preset preview cannot substitute for this clip. If the user explicitly changes or disables the intro, show the chosen alternative or mark the intro omitted.
- **Four or five selected Pinterest shots.** Inspect actual footage from library/pinterest and recent reel usage. Select 4–5 distinct, emotionally relevant shots that support readable lyrics, with the strongest first. Show numbered thumbnails and playable previews of the selected intervals in order. Include each shot’s ID, native dimensions, orientation, proposed trim, reel timing and corresponding lyric or caption. A numbered contact sheet and linked preview montage are acceptable. If too few suitable shots exist, explain the shortfall and ask how to proceed. Do not silently substitute other sources.
- **Approval request.** Ask the user to approve the hook, intro and ordered shots together or name changes by number. Stop and wait. Only explicit approval of this complete version permits full rendering. Silence, a request to make a reel, approval of one item, technical checks or previous reel approvals do not count.

Save the review version, hook choices, preview paths, song interval, shot IDs, trims, order, lyric mapping and pending status in the reel project. On changes, retain unaffected work, refresh affected previews, show the complete updated set together and wait again. Record explicit approval against that version before rendering. On resume, reuse a recorded approval only for the identical reviewed version. Keep all source, quality and delivery checks.

### Hook scoring criteria

Award points directly up to each maximum. Sum the five components once for the candidate's numeric score out of 100. Record the component scores in each new candidate's breakdown object and the sum in score. These are editorial judgments, not measured retention statistics.

| Criterion | Weight | What earns full credit |
|---|---:|---|
| Connection with the actual lyrics | 35% | The precise meaning of this passage makes the hook pay off. |
| Emotional relatability | 25% | A viewer can recognize a specific feeling or experience of their own. |
| Curiosity and viewer retention potential | 20% | The opening gives a genuine reason to stay for the next line. |
| Natural conversational language | 10% | The line sounds like something a person would actually say. |
| Brevity and readability | 10% | The line is easy to read at the fixed font size and timing. |

Exclude repeats and near-duplicates, copied lyrics and hooks that fail the layout check. Replace weak or ineligible options with fresh ones. Break ties by stronger lyric connection, then relatability. Preserve the user's manual choice. This rubric applies only to hook writing. Existing footage scores and approval thresholds remain unchanged.

## Agent operating rules

0. **Background work (user,2026-12-07):** keep the laptop usable. Use background
   commands for copying, Drive sync, rendering and file/hash checks. Do not open,
   focus, click or type in desktop/browser windows unless the user explicitly asks
   for screen control. Routine sync = existing Drive mount + scoped robocopy +
   SHA256 verification; never spend minutes on Explorer/browser verification.
   Distinguish verified Drive-folder copies from confirmed cloud upload. If cloud
   completion cannot be checked without UI, report that honestly and keep screen
   control off. This user preference supersedes older UI-verification procedures.

1. Read the relevant shared documentation below before generating or modifying videos.
2. Follow the existing visual identity and executable configuration; check the shared references.
3. Use the implemented footage pipeline and its saved state, rather than inventing another workflow.
4. Never silently change provider priority, acceptance thresholds, scoring or visual quality standards.
5. Never change established typography, transitions, animations, audio, grade or render/export settings without explicit user approval. Authorization already given in the current task need not be requested again.
6. Preserve completed work when switching agents. Resume approved shots, IDs, source bytes, trims, crops and configuration snapshots; do not reselect footage for the same saved project.
7. When the user approves a project-rule change, update the owning documentation, executable configuration/version and validation baseline together. CLAUDE.md remains only an import.
8. Record significant implementation decisions, verification, known issues and pending work in docs/IMPLEMENTATION_STATUS.md. Record deliveries and reel-specific lessons in docs/PROJECT_HISTORY.md.
9. Never depend on instructions, approvals or facts stored only in a prior AI conversation. Persist the necessary evidence and state in this workspace.
10. Leave either agent able to resume without another explanation: record the active project, paths, state, open questions, next action and any blocker in shared documentation and the project files.

Quote shots (user,2026-12-07): aesthetic composition plus easily readable quote; reserve clear dark space away from bright lamps/busy texture and inspect the composed phone preview. See docs/VISUAL_STYLE.md.

Caption delivery (user,2026-12-08): each reel's caption pack belongs in a `Captions` folder inside its existing Desktop/Drive video folder, with `Instagram_Reels.txt` and `YouTube_Shorts.txt`. Keep footage metadata under @scenebysahil, preserve verified original-song vs unverified recording credits, and follow docs/CAPTIONS_SEO.md. Copy/verify only the caption files when that is the requested update.

Automatic Drive delivery (user,2026-12-08): always package and sync each newly built final video to the established Desktop/Footage Reels and Drive/Footage Reels folders after source, encoded visual and technical QA. This is standing delivery authorization for both agents; no repeat permission question. Use background copying and SHA256 verification and distinguish Drive-folder copying from confirmed cloud upload. Report a missing/unavailable Drive mount honestly and retain the completed local package for retry. No cleanup is authorized by this rule.

Upload-only output (user,2026-12-09: "from now on only render the upload version"):
for future reels, produce and deliver only one video, the established 1080x1920,
30fps, 9Mbps two-pass UPLOAD. Do not create a separate CRF15/high-bitrate master
or FINAL copy. Pass1 may write statistics and a null sink; pass2 writes the sole
UPLOAD video directly from the approved composition. QA that file, then copy it
unchanged with the two covers and Captions pack. Preserve all visual/audio rules.
Existing delivered files and frozen states remain intact; future requested rebuilds
use an export-only migration preserving approved sources and style. No deletion authorized.
See docs/VIDEO_GENERATION.md and config/VIDEO_GENERATION.json.

Shotlist orientation (user feedback,2026-12-08): disclose each linked source's native dimensions and orientation. A landscape source is not a portrait clip merely because it can be cropped. For a portrait-only request, shortlist native9:16sources and verify source-page dimensions or actual file probes; preview stills do not establish full motion approval. Current Tu Mera Naam Le shotlist is portrait-only.

Strongest shot first (user,2026-12-08): the opening shot is the visual hook. Compare the actual candidate openings and put the best composed, emotionally fitting, immediately moving shot at frame0, with readable lyrics. Do not save the best shot for later or assume the first search result is the opener. Record the comparison and selected source interval; aim to reduce swiping without promising it. See VISUAL_STYLE and config/PROJECT.json selection.opening_hook_review.

Nature lyric reels (user,2026-12-07): wide human-filmed ground/passenger views of clouds, green mountains/valleys and small people in landscape; clear space for lyrics. No close-up flower/leaf fillers or static/synthetic travel montages. See VISUAL_STYLE.

Phone-style shot searches (user,2026-12-08; standing rule for both agents): search for shots that feel like an ordinary person filmed them on a phone. Prefer personal street/roof/balcony/window/passenger viewpoints, beautiful clouds above everyday roofs/wires/trees, natural light and gentle genuine handheld movement or still framing. Avoid glossy tourism/postcard compositions and excessively polished stock. Review actual footage, not just thumbnails; never add shake to fake this feel or claim a phone recording device without evidence. See VISUAL_STYLE and FOOTAGE_WORKFLOW. The selected rooftop sunset's time-compression exception remains specific to its approved reel.

Night-mood shot type (user,2026-12-09; standing search preference): search for beautiful
phone-feel night/dusk scenes lit by one warm light: bonfire sparks, rain under a street lamp
from a balcony, lamp through leaves/flowers, fairy lights, lit night street with trees,
lone boat at sunset. Native 9:16, still/slow, dark mid-frame lyric band. Model reel:
input/TuBhiTadpe. See VISUAL_STYLE.

Indian settings (user,2026-12-08: "the shots should be indian"): use India-based everyday footage by default, alongside the phone-style preference. For each shortlisted clip record source-page location, India-specific description/tags or other concrete country evidence. A creator being Indian or a scene merely looking South Asian does not establish India. Keep the source country unverified until supported; do not substitute foreign locations. Explicit user choices still govern saved projects; do not reopen completed reels.

Relaxed sunset shots (user,2026-12-10): use the new reference for pleasing, calm
shot selection: glowing clouds, small birds, calm water and everyday tree/roof/wire
silhouettes with open readable lyric space. Compare actual gentle-motion openings.
See docs/VISUAL_STYLE.md and references/relaxed_phone_20261210/review.json.
This is a shot preference; protected style/settings and India evidence still apply.

Song-mood choice (user,2026-12-10): sometimes use calm night/dusk shots for sad or heartbreak songs and ghazals. Choose the shot atmosphere after listening to the recording and reading the lyrics; relaxed sunset footage remains an option when it fits. Night scenes should retain the personal phone feel, gentle natural movement, clean exposure and readable lyric space. Use the existing warm-light night examples in VISUAL_STYLE.

Storage cleanup (user,2026-12-10): after new downloads/builds, keep space tidy for both agents. Once sources are archived and MD5/SHA256 verified in library and the final delivery is verified, recycle redundant project Downloads media and genuinely unused temporary render/pass files. Preserve library footage, source manifests/configuration/receipts, unrelated or unmatched Downloads, and the final upload/covers/Captions. Do not permanently delete or empty the Recycle Bin. A file still needed by active work is not unnecessary.

## Read and execute from these sources

| Work | Owning documentation | Executable authority |
| --- | --- | --- |
| Visual identity, reference interpretation, rejection and scoring | [VISUAL_STYLE](docs/VISUAL_STYLE.md) | [visual profile](engine/footage/profiles/REAL_WORLD_CINEMATIC.json) |
| Library, providers, searches, review, manual fallback and resume | [FOOTAGE_WORKFLOW](docs/FOOTAGE_WORKFLOW.md) | [provider settings](engine/footage/provider_settings.json), implemented provider workflow |
| Typography, timing, animation, audio, grade, render, QA and delivery | [VIDEO_GENERATION](docs/VIDEO_GENERATION.md) | [generation settings](config/VIDEO_GENERATION.json), protected existing renderers |
| Current work, decisions, tests and known limits | [IMPLEMENTATION_STATUS](docs/IMPLEMENTATION_STATUS.md) | persisted project state and receipts |
| Delivered reels, accepted exceptions and source lessons | [PROJECT_HISTORY](docs/PROJECT_HISTORY.md) | original manifests/masters/delivery receipts |

[config/PROJECT.json](config/PROJECT.json) maps the shared documents/configurations,
versions, search/manual rules, stable tie-breaking and persistence locations.
[references/manifest.json](references/manifest.json) identifies approved reference
bytes and their limited scope. Consult the primary reference and relevant song
reference before planning/evaluating footage. A reference is not production source media.

## Starting or resuming work

- Run `python engine/check_project.py`; resolve reported drift before dependent work.
- Read IMPLEMENTATION_STATUS and the song's intake/pitch, shot plan, source manifests and
  `footage/progress.json`, `footage/configuration/manifest.json`, reviews and render
  binding if present. `python engine/footage_fetch.py status <Song>` shows saved status.
- For a new validated plan use `python engine/footage_fetch.py init <Song> --plan input/<Song>/shot_plan.json`, then `resume <Song>`.
- The requested 4–5 Pinterest shots take precedence over the generic 2–3 library
  shot limit for this workflow. Record the user-directed source mix in the new
  reel’s local policy and source_mix_override.json using the documented project
  snapshot procedure in docs/FOOTAGE_WORKFLOW.md. Keep shared settings, validation,
  provenance and existing approved projects intact. For other workflows retain the
  usual source mix and provider order. Never force unsuitable footage.
- Never fabricate visual inspection, reviewer observations, source URLs, singer/version,
  captions or publishing details. Unavailable/uncertain visual review remains unverified.
- Only after the user approves the combined preview and all shot and sequence
  checks pass may background rendering begin. Technical APPROVED status alone
  never authorizes a full render. Missing footage blocks the final build.
- Delivery after a new final build is authorized by the standing automatic Drive rule above. Ask before cleanup. Never
  delete library footage or unrelated Downloads. Preserve source candidates until the
  library updater has archived them (MD5-check each Downloads clip is in library/ first: build_library.py skips
  input/<Song>/downloads/, so file such clips under input/<Song>/pexels/ and rerun it); use the recycle-bin procedure in VIDEO_GENERATION.
- One heavy render at a time, including C:/music. Check processes and run full renders
  in the background. Use PowerShell for Edge-based Urdu shaping; never replace it with
  unshaped Pillow Urdu. Follow the current tool environment's permission requirements;
  do not assume the historical unelevated sandbox still describes this session.
- Never print, commit or copy API keys/signed tokens into instructions, reports or chat.
  Both agents use the same environment/project .env and shared cache/quota ledger.
- Write instructions, docs and configuration as UTF-8 without BOM. Prefer an editor
  or apply_patch; do not use PowerShell 5.1 Set-Content. If piping code into Python,
  ensure UTF-8 transport so Urdu and copyright symbols cannot become question marks.

## Current project state

Read IMPLEMENTATION_STATUS and PROJECT_HISTORY for active work, completed reels,
open details and exact next actions. An existing draft folder or storyboard is not
new authorization to search, render or replace footage.

Historical instruction snapshots are non-active audit .txt files under reports/.
Compatibility guides under engine/ link to the owning docs; do not put duplicate rules there.
