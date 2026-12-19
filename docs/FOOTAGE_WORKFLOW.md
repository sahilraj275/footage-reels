# Footage selection, providers, manual fallback and resume

This extends `REAL_WORLD_CINEMATIC`. Its weights, acceptance threshold, rejection
rules and evidence requirements are unchanged. The order is the existing library
first, then **Pixabay API → Coverr API → manual Pexels**, for each missing shot.
No Pexels API, scraper, external AI service or new dependency is used.

## Phone-style sourcing preference (user,2026-12-08)

Both agents search for footage that feels personally filmed on a phone. Translate
the song into concrete everyday viewpoints and query combinations such as
"rooftop sunset clouds wires", "pink clouds neighbourhood roofs", "moon tree
branches balcony", or "rain car window passenger view" when they fit the song.
Beautiful clouds should retain an ordinary observer's context. These examples
are not a fixed shot sequence; vary the locations and subjects with the song.
Review actual source frames and motion for natural light, plausible exposure,
casual personal framing and gentle real movement. Avoid glossy tourism/postcard
stock; do not infer phone capture from a title or thumbnail, or add artificial
shake. Apply config/PROJECT.json selection.phone_style_sourcing alongside the
unchanged provider order, source mix, eligibility gates and strongest-shot opener.

Indian locations (user,2026-12-08): combine the shot's physical subject/viewpoint
with India or a supported Indian city in searches, then verify the resulting clip's
own location metadata. A query match or an Indian photographer is insufficient.
Record country evidence and its source URL in the shortlist; mark unresolved
country claims unverified and keep searching. See VISUAL_STYLE and shared
selection.phone_style_sourcing.country_preference. Preserve saved approved projects.

## New-reel source mix (approved 2026-12-06)

Inspect the library first, but reuse only **2-3 matching shots** for a new reel.
Source the remaining shots fresh through Pixabay, then Coverr, then manual Pexels.
If fewer than two library shots genuinely fit, reuse fewer; never force a weak match
or lower the unchanged quality threshold. This replaces unlimited library-first filling.
The executable limit and preferred minimum live in config/PROJECT.json selection.source_mix.

After comparing library fits across the story, mark the chosen two or three shots
`"source_preference": "library"` and every remaining shot `"source_preference": "online"`
in visual_brief.json before creating the immutable plan. With fewer/no suitable matches,
allocate fewer/no library slots. Omitted/auto preferences deterministically reserve up
to the configured maximum in timeline order; explicitly planning the strongest fits is preferred.

Initialization freezes the allocated shot IDs and all project-start library source IDs,
MD5s and available SHA256s in progress.json source_mix. A repeat of an existing clip
counts as another library shot, rather than another distinct asset. Online slots reject
pre-existing source IDs/bytes even if found through an API, renamed or supplied manually.
Newly acquired footage remains new relative to that frozen inventory on resume.
Actual visual review and the full-sequence gate remain mandatory for every source.

For online-only slots, a real library audit may truthfully record library_sufficient=true
and explain in gap_reason that the planned source allocation requires fresh online footage.
The pipeline permits that policy gap without pretending no matching clip exists. Required
sheet/candidate observations still apply. The render handoff rechecks source allocation.

Projects already saved under earlier rules retain their frozen selections. The delivered
Baarish Mein Phir reel keeps its six library sources; do not reopen/re-render it merely
to apply the new rule. Both agents must use the saved source_mix/configuration on resume.

## User-downloaded Pinterest collection (2026-12-11)

The user confirmed the three Dil Ibaadat clips came from Pinterest and requested
an ongoing reusable collection. `library/pinterest/` contains clear-named clip links,
`catalog.json`, `catalog.csv` and a local visual contact sheet. The collection records
native sizes, full durations, SHA256/MD5, descriptive scene/mood tags, approval and
delivery usage history. Original approved-library paths and source IDs stay intact.

`engine/pinterest_library.py` registers already archived clips and refreshes the
collection; `engine/build_library.py` retains these tags and delivery uses during
normal rebuilds. The existing library candidate search also sees the Pinterest
metadata. Inspect these clips when they fit a future lyric/mood; do not force reuse.
Existing source-mix, consecutive-reel, actual review and quality gates still apply.
The earlier reel's native-resolution and quiet-hook exceptions remain scoped to it.

Record Pinterest as user-confirmed source platform. Until actual pin URLs or original
creator/country/licence evidence are supplied, those details remain unverified.
Do not infer India, a recording device, ownership or a Pexels licence from Pinterest.
Collection metadata belongs in Git; video bytes and preview images remain local.

Archive-only imports are separate from shot approval. Use
`python engine/pinterest_library.py archive --source <download.mp4> --title "Scene" --tags "night,moon"`
for user-requested storage. These entries are `ARCHIVED_UNREVIEWED`, with no score,
approval or usage claim, and are discoverable as main-library candidates. Existing
approved entries/history remain untouched. Refresh verifies both reviewed and
unreviewed archives; later main-library rebuilds retain the candidate paths.
Native resolution, possible-composite/exposure cautions and unknown provenance stay
in the catalog. Production still requires all normal source/sequence gates.
Paged `contact_sheet_01.jpg`, `contact_sheet_02.jpg`, etc. cover the collection;
`contact_sheet.jpg` remains the first-page shortcut. Archive-only copying retains
Downloads originals unless cleanup for that batch is separately authorized.

## Plan before searching

Read/listen and record the actual song analysis: meaning, lyrical context, emotional
progression, musical intensity, nostalgia, romantic/melancholic atmosphere and a
one-line story. Do not pretend a keyword table understood the song. Intake and cut
refinement are in VIDEO_GENERATION; do not redo them on resume.

Create input/<Song>/visual_brief.json with title, full duration, previous_reel (the
immediately preceding delivered catalog reel name), analysis and ordered shots.

Opening-hook review (user,2026-12-08): before fixing that order, compare actual
candidate openings, choose the strongest eligible visual moment for frame0and
record the source/in-point and why it works with the lyric. Follow the editorial
criteria in config/PROJECT.json selection.opening_hook_review and VISUAL_STYLE;
this supplements unchanged score/quality gates and does not auto-approve footage.

Each shot supplies unique ID, exact start/end, lyrics, emotional_intent, physical
scene, lighting, palette, perspective, movement, lyric_region and 3–5 concrete
search_queries. The planner computes required_duration and stable shot fingerprint.
A minimal shot looks like:

```json
{
  "id": "S01", "start": 0.0, "end": 3.5,
  "lyrics": "the verified sung line", "emotional_intent": "quiet longing",
  "scene": "rain on an apartment window", "lighting": "blue hour",
  "palette": "natural cool rain and warm distant lamps",
  "perspective": "inside looking through glass", "movement": "stationary",
  "lyric_region": [0.08, 0.12, 0.92, 0.60],
  "search_queries": ["rain apartment window", "window rain evening", "rain glass home"]
}
```

This scene/palette is an example, not a default for every song. Timelines cover the
whole audio without gaps; reserve the fixed watermark area. Derive alternative
queries from this shot's search_subject/search_location, scene, light and perspective
if desired. Use concise real objects/locations/light/viewpoints, not abstract sadness,
heartbreak, galaxies or fantasy. Shared search limits/abstract restrictions are in
config/PROJECT.json; prohibited content patterns live in the visual profile.

```powershell
python engine/footage_intelligence.py plan input/Song/visual_brief.json --out input/Song/shot_plan.json
```

Reference scenes/cuts belong to that song; keep a mood arc instead of literal lyric
illustrations. Write pitch.txt with time/line/meaning/shot, story, library selections,
gaps, query variations and source credits. Used, shortlisted and candidate library
clips are eligible for examination; old query names may be wrong, so trust frames.

## Start and resume

Use the existing validated plan; do not regenerate lyrics or timings on resume:

```powershell
python engine/footage_fetch.py init Song --plan input/Song/shot_plan.json
python engine/footage_fetch.py resume Song
python engine/footage_fetch.py status Song
```

`init` writes library scouts and blank gap audits in `input/Song/footage/`. Actually
inspect the relevant library sheets and promising clip intervals, then fill each
`library_audits/<shot-id>.json` using the same audit fields described in
`VISUAL_STYLE.md`. Never manufacture an inspection record. `run` and `resume`
are equivalent and advance only unfinished work. Missing library audits block that
shot's online search and are explicitly reported.

To reuse a library clip:

```powershell
python engine/footage_fetch.py use-library Song --shot S01 --library-id pixabay:263333 --in-point 2.0
```

New approved-library clips are considered within the allocated library slots. A prior
score is historical: a new shot still requires fresh review of its interval, crop,
meaning and lyric space. The previous-reel exclusion remains. Publication counts
reduce retrieval priority for frequently used footage; an intentional repeat must
still pass the sequence review.

## What the user does for a missing shot

Open `input/Song/footage/reports/missing_footage.html`. This is one consolidated
report, with actual missing shot numbers, lyrics, exact timeline/duration, scene,
lighting, palette, perspective, motion, resolution requirements, three optimized
queries, clickable Pexels **search** links, filenames and provider failure reasons.
It never invents individual Pexels video URLs.

1. Find and download suitable real footage using those links.
2. Put it in `input/Song/footage/manual/` as the requested `shot_04.mp4`, etc.
3. Paste its actual Pexels video page URL into the corresponding row of `sources.csv`.
   Creator is optional if unknown; no name is invented. The other columns are filled.
4. Tell the agent the clips are ready, or run `resume Song`.

No API registration, technical metadata entry or query rewriting is required of the
user. Source URLs must be real `https://www.pexels.com/video/.../` links supplied by
the user. The manifest is local input, not something the software fetches or scrapes.

Manual files are detected by the expected shot filename, hashed, probed using the
first video stream, checked for duration/native crop resolution, and put through
the same visual evidence and scoring gates as API footage. A video named 1080p can
still fail actual probing. Unsuitable manual files remain rejected and appear in
the report with the reason; replace them and resume. Successful shots stay intact.

## Visual review remains mandatory

Each shortlisted candidate gets `footage/reviews/<shot-id>/<candidate-id>/` containing
`candidate.json`, `evidence.json`, `frames.jpg`, `motion.jpg` and a review template.
Actually inspect the five context/crop samples, ordered motion bursts and full
interval if uncertainty remains. Fill **review.json**, not the template, only after
inspection. Use the rubric in [VISUAL_STYLE](VISUAL_STYLE.md); the actual review fields remain in the generated template.

```powershell
python engine/footage_fetch.py inspect Song --shot S01 --candidate-id coverr:EXISTING_ID --in-point 2.0
python engine/footage_fetch.py resume Song
```

`inspect` can change the intended source in-point, speed or normalized crop. Changed
evidence invalidates the old review. Before approving or preserving an approved
shot, the runner reads current review/evidence files and validates their hashes;
changing or revoking a review cannot leave a stale cached approval active.

A verified candidate scoring at least 80 and passing every hard gate can fulfill a
shot. The best reviewed candidate in the current pool wins. API ordering, likes,
metadata-only scores and a non-AI flag cannot approve content. If reviews are still
missing/uncertain, the shot is `AWAITING_VISUAL_VERIFICATION`; it is not silently
declared a provider failure. After rejected candidates and the bounded query budget
are exhausted, the runner advances to the next provider automatically. Technical
provider errors are logged separately from successful empty/unsuitable searches.

## Layout and state

```text
input/Song/shot_plan.json              existing immutable plan
input/Song/footage/
  progress.json                       atomic per-shot state, selections and attempts
  pixabay/                            unverified API downloads
  coverr/                             unverified API downloads
  manual/shot_04.mp4                   user downloads, exact expected names
  manual/sources.csv                  supplied original URLs and creator names
  library_reports/, library_audits/    actual library-first review records
  reviews/<shot>/<candidate>/          evidence, review and decision
  sequence_review.json                actual whole-sequence editorial review
  render.json                         pinned existing renderer/audio/shot contract
  reports/                            consolidated HTML/TXT/JSON, decisions and render log
library/approved/
  <category>/*.mp4                     preserved approved media
  index.json                          provenance, licence, mood, scores and usage
.cache/footage/providers.sqlite3       shared private API cache, quota/cooldown ledger
```

Existing `library/catalog.csv`, theme sheets and original video paths stay intact.
The approved index augments catalog scouting. Its categories cover moon/sky, sunset,
rain/windows, drives, streets, roofs, travel, warm lights, nature and everyday moments.
It records original provider/ID/URL, creator data that is available, licence and
attribution, duration/orientation, mood/tags, historical verification/score, approvals
and published uses. Manual approvals get independent copies, so replacing a manual
file cannot mutate preserved library footage. Other immutable downloads can use
verified hard links. There is no deletion or cleanup step.

Approving a source is not publishing it. After an actual delivery/publication:

```powershell
python engine/footage_fetch.py record-use Song --publication-id YOUR_ACTUAL_POST_OR_DELIVERY_ID
```

This records only the project's currently selected hashes. The existing post-delivery
library updater now also scans footage/pixabay, footage/coverr and footage/manual,
including rejected/candidate downloads that must be preserved. It associates new
provider metadata by MD5 and retains Coverr IDs; original catalog paths and videos
stay safe. This additional approved index is never removed by it.

Persistent statuses are `PENDING`, `SEARCHING_PIXABAY`, `SEARCHING_COVERR`,
`AWAITING_VISUAL_VERIFICATION`, `APPROVED`, `MISSING_FOOTAGE`,
`MANUAL_FOOTAGE_RECEIVED`, and `REJECTED`. Each external operation saves progress
before/after it. OS locks are released on process exit, so stale lock files do not
block restart. Cached API results survive restarts; successful shots, searches and
downloads are reused. The CLI shows counts by provider, rejected/missing/reviewing
shots and completion percentage. JSON and HTML carry the persistent details.

## API settings and security

[provider_settings.json](../engine/footage/provider_settings.json) controls query attempts (default 3/provider),
results (30), shortlisted downloads (2/search), request/download timeouts, bounded
retries/backoff, download size and shared quotas. Keys come from process environment
first; existing project-local `.env` remains supported without printing/exporting it:

- `PIXABAY_KEY` (existing), or `PIXABAY_API_KEY`.
- `COVERR_API_KEY`.

No key values belong in CLI arguments, progress, reports, logs or commits. SQLite
cache and project progress containing signed media URLs are git-ignored. Public
decisions redact credentials and signed URL query fields. Keep both agents on this
adapter to share local request accounting; the provider's server limits also apply
to other clients that do not use this ledger.

Pixabay uses film-only search and 24-hour response caching. Its documented limit is
100 requests/60 seconds and its rate headers are honored. Requests are constrained
to real planned shots rather than bulk library harvesting.
[Pixabay API docs](https://pixabay.com/api/docs/)

Coverr uses `x-api-key`, explicit free/non-AI filters and portrait preference before
allowing landscape results. It uses the returned preview/download URLs without
rewriting them, refreshes expired media URLs, and downloads via `mp4_download`, which
records the download without an extra stats call. URL caches expire before UTC
midnight; local quota defaults to the user's 50 requests/hour. API provenance and
licence fields are retained. The review report includes the official clickable
Coverr logo; it does not add branding to video frames.
[Coverr video docs](https://api.coverr.co/docs/videos),
[authentication](https://api.coverr.co/docs/auth/),
[attribution](https://api.coverr.co/docs/),
[quota](https://api.coverr.co/docs/start/)

Only free filmed library content is eligible. Premium/watermarked and AI media are
rejected, including flags discovered when URLs are refreshed. The current licence
permits incorporation of stock into projects and prohibits standalone raw-file
redistribution/bulk downloading. The local library is private working storage.
[Coverr licence](https://coverr.co/license)

Identical concurrent queries use a shared per-query OS lock and recheck the cache,
so two agents do not spend duplicate API requests. A busy query leaves the shot
searching for the next resume rather than treating it as a quality failure.

HTTP 429 sets a shared cooldown using Retry-After/rate-reset data; it does not cause
a long sleep or rapid retries. Authentication/access failures immediately permit
fallback. Transient API network/5xx failures get limited retries. Download failures
are recorded as technical failures; incomplete `.part` files are never approved.
Actual media probing is mandatory even if provider metadata overstates resolution.

## Rendering handoff

The generation/render/QA/delivery contract is owned by [VIDEO_GENERATION](VIDEO_GENERATION.md).
Bind the already-authored matching renderer, inspect actual sequence evidence, then
resume. Every shot must be APPROVED and the sequence review must pass. There is no
additional permission prompt for the already-authorized automatic master render;
delivery and cleanup retain their separate authorization requirements.

The legacy internal sequence-success label `ready_for_user_clip_approval` feeds the
already-authorized handoff; it is not a request for another permission question.
Older saved plan status prose is historical metadata, not a replacement for the
current shared rules. Do not rewrite a saved plan just to modernize that label.

## Tests and limits

```powershell
python -m unittest discover -s engine/tests -v
python -m compileall -q engine/footage engine/footage_fetch.py
```

Tests cover both automated providers, no-results vs technical failures, manual report
links, supplied-file probing and rejection, partial success preservation, restarts,
revoked reviews, cached searches, shared quotas, reuse without re-download, and
render-start/idempotency gates. Vision records in tests are explicitly fixtures,
not claimed real footage evaluations. A real dual-stream MP4 validates first-stream
probing. Live metadata and small ranged media probes are documented separately in
`reports/provider_architecture/`.

The code cannot certify real-world provenance or perform model vision without an
actual human/available vision-agent review. Sparse frames may miss brief defects.
Creator names can be absent from API metadata; known IDs are retained and missing
names stay unknown. Licence conditions should be rechecked when sourcing/publishing.
All existing quality gates apply to manually downloaded clips as well.

## Frozen configuration and agent handoff

Run `python engine/check_project.py` before dependent work; use --project Song for a
saved-state check. The shared project manifest maps the existing visual profile and
provider settings, generation settings and approved reference registry. Do not create
an agent-specific preset.

The first load freezes semantic configuration hashes/versions under
input/Song/footage/configuration/. Resume uses that snapshot, including custom bounded
search budgets, instead of the next agent's current defaults. Explicit mismatching
--profile/--settings overrides, tampering or changed plan/profile stop without resetting
selected footage or searches. Existing matching legacy state is adopted with a note:
earlier unrecorded custom settings cannot be inferred from private conversation.

progress.json records snapshot ID, exact plan hash, ordered shots, source/provider IDs,
reviews and selections. Review evidence records source hashes, in-points/speed/crops;
render.json and render_inputs.json add the rendering contract, full configuration,
font/runtime versions and seed. Configuration updates need version/decision records
and an approved migration; never erase state to make validation pass.

Use deterministic score-descending/ID-ascending sorting, including equal-score winners
and equal-priority library candidates. Already-approved saved selections are not
re-ranked on restart. Keep unknown singer/credit/publishing details unknown. Record
agent-independent next actions and blockers in IMPLEMENTATION_STATUS and the song's
files, with no API keys, signed tokens or private-memory dependency.

Duration validation implementation correction (2026-12-07): explicit reviewed source options are checked as source_in + output_duration * speed against actual native duration, both in metadata materialization and ranking. Default searches still require full duration at speed1. Existing native evidence validation remains unchanged; no looping, source truncation, resolution or visual threshold exception is introduced. Regression tests cover slower valid coverage, source offsets, faster overrun and invalid options.
# Scoped library-only reel — 2026-12-11

For `input/NewGhazal_DgxdL` only, the user explicitly requested “6-8 shots from
the library … and make a final video.” Its frozen project policy version
`2026-12-11.ghazal-library8.1` therefore allocates eight library slots, with a
preferred minimum of six. `source_mix_override.json` records the original shared
snapshot, changed keys and authorization. Global source mixing remains maximum
three. The existing snapshot, allocation and sequence validators enforce this
local version; provider priority, visual acceptance threshold and scoring stay
unchanged. The exact eight native 720p portrait sources have a project-local byte/shot
bound upscale authorization; provenance/country remain unverified. Revised opening
evidence and the superseded interval/binding are retained under `footage/revisions`.
