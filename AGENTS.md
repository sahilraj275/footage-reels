# Footage Reels — canonical shared project instructions

This file governs both Codex and Claude Code. CLAUDE.md imports it with `@AGENTS.md`;
never maintain a second copy of the rules. The shared files and saved project state
are authoritative project knowledge; private agent memory is not a substitute.

This is C:/footage-reels, separate from C:/music and its illustrated alfaaz reels.
Keep assets, notes and deliveries apart. No teal/wine branding, illustrated couple,
AI-generated backgrounds, font H or teal masters belong here unless explicitly requested.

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
- For new reels, inspect the library first and reuse only 2-3 shots when they fit;
  source the remaining shots fresh through Pixabay -> Coverr -> manual Pexels.
  The source-mix limit in config/PROJECT.json is enforced by saved shot allocation
  and the project-start library inventory. Never exceed the configured reuse limit
  or force unsuitable reused clips. Existing approved projects retain
  their saved selections. The old positional-query fetch recipes are retired.
- Never fabricate visual inspection, reviewer observations, source URLs, singer/version,
  captions or publishing details. Unavailable/uncertain visual review remains unverified.
- The latest approved workflow authorizes automatic background rendering after every
  shot is APPROVED and the actual sequence review passes. Missing footage never renders
  as a final video. An incomplete preview requires an explicit request.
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
