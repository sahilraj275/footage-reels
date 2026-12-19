# Existing video generation contract

Project-local approved exception, 2026-12-12: `input/WoBhiApne_Reference_20261212` follows the user's new reference and subsequent approval to make the final and sync. Its `composition.json`1.0.0, `layout_authorization.json`, reviewed `layout_adapter.py` and `validation_baseline.json`1.0.1 bind the central1080x1080 panel at y420, black bars/title card, Times New Roman36/40px, mending-heart, fixed-box word reveals, restrained warm film burns and held closing phrase. The title is readable from framezero. Raw standard hook results remain recorded; the deliberately approved graphic intro is checked by strict title/layout tests and the unchanged18brightness/30contrast/25colour/3percent-motion thresholds on the first actual footage panel. Other visual gates remain active. This is not a shared threshold change or permission for future projects. Existing grade, fixed watermark, source mix and upload settings remain unchanged. Exact approved general-library fire1080 and Pinterest rain720 sources are recorded; no immediately previous-reel reuse. Original reference PCM and extracted audio match byte-for-byte; full679811samples/14.162721s retained. Inflated source-container14.277415s metadata does not indicate missing samples.

Executable settings: [VIDEO_GENERATION.json](../config/VIDEO_GENERATION.json).
Protected implementations/fonts/export hashes: [generation_baseline.json](../config/generation_baseline.json).
This consolidates the working workflow without redesigning it. Changing established
typography, transitions, animation, audio, grade, composition or render/export settings
requires explicit user approval.

## Intake and lyrics synchronization

Keep the complete user audio at input/<Song>/song.mp3. Use:

```powershell
python engine/transcribe_clip.py input/<Song>/song.mp3 input/<Song>/whisper.json
python engine/snap_onsets.py input/<Song>/song.mp3 <candidate-times>
```

The existing faster-whisper Hindi/Urdu workflow is available. Flag uncertain sung
words; never invent the recording singer/version, credits, captions or publishing
details. Urdu comes from the reference when available, otherwise from the sung lyric;
Punjabi uses Shahmukhi. Roman display words are the actual sung words.

Use --levels around line breaks: dip then rise helps find the cut; ASR starts can be
about 0.3s early. For a song-specific reference, inspect scene changes with ffmpeg
`select='gt(scene,0.3)'` and multiple frames per shot. Record type, angle and text mode;
copy its cuts within about 0.2s of the applicable sung lines. Do not apply another
song's cuts universally. Preserve verified timing on resume. SEO spellings can use
seo_suggest.py/SEEDS; recording credits remain unknown until confirmed.

Write the lyric/story table and shot plan, then use [FOOTAGE_WORKFLOW](FOOTAGE_WORKFLOW.md).
A reference means the same kind of scene/perspective, not the same source clip.
Hash/probe sources; never match by sorted filename order. Pexels can have two streams:
read/map the first video stream, regardless of filename or a larger second stream.

## Typography, transitions and animation

Retired for new reels (user,2026-12-19): this house ghost-caps typography is catalog
style L1 and is no longer offered. The rules below stay only so existing house renderers
and delivered reels reproduce exactly. New reels pick a style from the catalog below.

- First half: word pairs. Big grey semi-transparent Bebas Neue Roman caps, about
  40–66% width per sung word, each with its own large Urdu Nastaliq word overlapping
  a corner diagonally. Arrange in empty areas; a phrase may stay together (KIS above
  right, TARAH below left).
- Second half: fixed small Urdu phrase with big grey Roman word changes on onsets,
  slight horizontal jitter. Urdu runs readably through the ghost word's middle and
  is drawn above it, as in the accepted template.
- Background-responsive colour: dark ghost/black Urdu on bright sky, light ghost/white
  Urdu on dark areas. Preserve saved phrase-mode white Urdu, force colours and other
  accepted per-renderer exceptions. No dark band. Use the darkest suitable empty area,
  not road trails or lamps. Preserve fixed watermark space.
- Text pops from about 40% opacity with slight scale; accepted rise is about 0.12s.
  Do not introduce blank text-less frames via a fade from zero.
- Hard cuts on sung lines, generally one clip per line. Preserve saved word positions,
  timing, per-shot gamma/SAT and gentle push values; do not normalize reel differences.
- Last ~0.36s fades current words out and frame-zero words/opening phrase in (accepted
  incoming portion 0.20s). Full opening Urdu line reads at frame zero and returns for
  the loop. Retain audio continuously through the seam.

Fonts: input/fonts/BebasNeue-Regular.ttf and NotoNastaliqUrdu.ttf. Urdu shaping uses
engine/html_text.py and headless Edge from PowerShell, not Git Bash. Never replace
it with unshaped Pillow Urdu. If PNG generation fails, diagnose/retry using current
environment permissions; do not weaken typography.

## Fixed watermark and grade

Page watermark: **© @scenebysahil**, Segoe UI Regular 32px, warm white (248,247,243),
38% opacity, light 12% shadow, centre (540,1470). engine/watermark.py is shared. It
never moves vertically or fades at cuts/lyrics/loop. Reserve lyric space around it.
Singer/source credits are separate. The old moving/bold 70% draft and illustrated
reel style were superseded; do not restore them.

House grade stays engine/looks.py -> moody_cinema: deeper contrast, teal shadows,
amber highlights, matte blacks, purple-to-blue, halation, bloom, vignette and grain.
Source atmosphere/palette varies by song; this is not permission to replace the grade.
Use compare_looks.py moody_cinema with the relevant --renderer for clip comparisons.
Clipped whites cannot be recovered: reject those sources. Preserve saved gamma/SAT.

## Rendering and reproducibility

Future reels are **upload-only** (user,2026-12-09: "from now on only render the
upload version"). Produce one `<Song>_UPLOAD.mp4`, directly from the approved
composition, using the existing two-pass x264 9Mbps delivery settings. Pass1 writes
statistics to a null sink; pass2 writes the only video. Reset deterministic frame
generation/seed for each pass. Do not render a separate high-bitrate master, FINAL
copy, or intermediate video for a later upload conversion. Phone stills, pass logs,
two covers and the caption pack remain part of the workflow. Run encoded technical,
audio, hook and visual QA on the sole UPLOAD file; delivery copies its exact bytes
to Desktop/Drive without another encode. Existing delivered files and projects with
frozen older configuration remain preserved; this instruction authorizes no cleanup.

Output: **1080x1920, 30fps**, frames = **ceil(full audio duration × 30)**. Full source
audio, start to end, no trim/fade or introduced delay. Existing masters use libx264,
CRF 15, slow preset, yuv420p, BT.709 and AAC 256k. The four older renderers omit
faststart; the two newer renderers enable it. Shared configuration records these
existing overrides for historical projects. Grain uses fixed seed 7.
Preserve each renderer's saved thread settings and effects (push 0.07 vs accepted
newer 0.045, per-shot adjustments, text layout). These are not interchangeable defaults.

The legacy composition reference is engine/render_phirse.py. For a future reel,
adapt its encoding stage to the upload-only contract before binding; its CRF15
master command is historical and is not the new output policy. Set the new song's
P/OUT/name, SHOTS (start, filename, source in-point, speed, crop centre, gamma) and
GROUPS to its verified plan. Do not rewrite unrelated style logic. Streaming examples
in render_terebadle/render_wohbaharein avoid long raw buffers on this 7GB machine;
older buffer-based renderers stay protected. Static six-field SHOTS work with the
handoff; legacy five-field/dynamic/custom-crop decoders need a reviewed adapter.

Inspect phone-size stills before the final upload render, for example:

```powershell
python engine/render_<song>.py --stills "0.3,1.2,5,11,16,20"
python engine/footage_fetch.py bind-renderer Song --renderer engine/render_song.py
python engine/footage_fetch.py resume Song
```

Show pitch/picks, stills and render at useful review stages. Every shot must be
APPROVED and the actual full-sequence review must pass before the authorized automatic
background render. Missing/unverified/rejected clips never produce a final placeholder
video. Incomplete previews require an explicit request.

footage/configuration/ freezes configuration versions/content hashes. footage/render.json
pins renderer/audio and records source parameters, font/runtime metadata; render_inputs.json
records ordered clip IDs/SHA256, exact trims/speed/crops, frame count, settings and seed.
Reuse these on agent switch. Explicit overrides or tampered snapshots block; never
reset approved footage to apply new defaults. Approved configuration migration must
retain the selected sources and be recorded in IMPLEMENTATION_STATUS.

For an explicitly requested repeat render, retain the approved state/configuration,
set a distinct revision output path inside the same project output folder in the
existing render binding, then resume. Never erase progress or reselect footage to
force a rerender. Existing completed/running jobs otherwise remain idempotent.

Score ties use ascending candidate ID. Fixed inputs/settings support reproducibility;
byte-identical encoding across different codec builds/hardware is not promised.
Runtime/font drift must be revalidated. Existing renderers are not rewritten merely
to consume the declarative configuration; the handoff validates them against it.

One heavy render at a time, including C:/music. Check Python/ffmpeg processes;
chroma-mcp is memory infrastructure, not a render. Run full renders in the background.
The Ryzen 5 5500U/integrated GPU/about 7GB RAM machine needs bounded frame memory.

## Encoded QA and delivery

FINISHED_QA_REQUIRED is not a publishable verdict. Verify dimensions/fps/ceil frame
count, full audio and zero delay, complete decode, hook_check.py, encoded frames at
all cuts ±0.05s and T–0.3s/loop seam, watermark and phone readability. The historical
Phir Se colourfulness-21 hook warning was accepted for that reel, not a lower global
standard. Hook targets include movement in the first second and colourfulness at
least 25; preserve documented reel-specific accepted exceptions. Do not trim the
user audio to chase an engagement target. Show the master and save actual QA; do not claim checks that did not run.

Standing user authorization (2026-12-08: "always sync to drive after build"):
after every new final build passes source, encoded visual and technical QA, prepare
the upload package and sync it automatically for both agents. Do not ask again.
This supersedes the earlier per-reel delivery request requirement; it does not
authorize publication; cleanup follows the standing cleanup rule below. If the Drive mount is unavailable, retain the
local package and report the sync blocker honestly. Adapt the existing deliverer,
preserving full audio. For upload-only projects package the already-checked UPLOAD
file without conversion or a second video copy. Existing frozen projects are not
retroactively rewritten; a future requested rebuild uses an export-only migration
to this policy while retaining approved sources, trims and style. Upload: two-pass x264 9Mbps,
12M maxrate, 18M buffer, GOP 60, slow/film/high/4.2, yuv420p/BT.709, plus two covers.
Newer accepted deliverers copy checked AAC packets; deliver_phirse encodes AAC 256k/
48kHz. Preserve the relevant saved policy rather than silently homogenizing deliveries.

Deliver to C:/Users/shahi/OneDrive/Desktop/Footage Reels/<Reel> and mirror to
H:/My Drive/Footage Reels, never Teal Reels. Follow existing robocopy, SHA256-check
both destinations. User preference2026-12-07: sync and verification run in the
background; no Explorer, browser, tray clicks or focus changes unless explicitly
requested. Use scoped robocopy and SHA256 checks, then report verified copies.
Only claim cloud upload completion when reliable background evidence confirms it;
otherwise distinguish copied-to-Drive from cloud completion without taking over
the screen. This supersedes earlier routine interactive upload verification.
Retain receipts and accepted-revision backups;
intermediates follow the standing cleanup rule below.

After delivery run build_library.py: it preserves old paths/catalog entries and scans
both old source folders and footage/pixabay, footage/coverr, footage/manual, including
candidates. New provider metadata matches MD5. Record actual selected uses via record-use
and update PROJECT_HISTORY/IMPLEMENTATION_STATUS. Never delete library footage.

Standing scoped cleanup authorization (user,2026-12-10): after downloads/builds,
keep space tidy by recycling redundant project Downloads media and unused temporary
render/pass files after source preservation and verified delivery. Preserve final
UPLOAD/covers/Captions, library footage and reproducibility/QA receipts; never delete
unmatched/personal Downloads or active inputs. Do not empty the Recycle Bin.
Automatic each time (user,2026-12-19): right after a verified Desktop/Drive delivery, without asking,
recycle superseded/faulty builds, untagged pre-retag renders, main-edit intermediates, review
previews/stills/montages and SHA256-matched Downloads song/reference files; keep the final UPLOAD,
its render/QA receipts and delivery manifest; write input/<Song>/cleanup_receipt.json.
For cleanup outside this scope, ask first. After successful library preservation, recycle only requested
output and MD5-matched Downloads sources; never unrelated Downloads or permanent rm.
Use the existing PowerShell Microsoft.VisualBasic.FileIO.FileSystem.DeleteFile with
OnlyErrorDialogs and SendToRecycleBin. Verify resolved targets before recursive file
operations and follow actual tool permissions, not stale sandbox assumptions.

## Approved Kya Yeh Mumkin Hai typography revision (2026-12-10)

For `input/NewSong_Relaxed_Dgt5o`, user selected the original red Roman
RGB180/8/8 at0.90, cap size210, with smaller64px warm-white Urdu and finer
strokes (0.35original alpha +0.65eroded alpha). Font faces, onsets, positions,
animation, sources, grade and output settings retain their saved composition.
User then explicitly requested rendering and syncing. Owning runtime config:
`typography_override_red_small_urdu_final.json` version4.0.1; scoped validation
baseline: `typography_validation_red_small_urdu_final.json`, alongside the frozen
source/config snapshot. Wine variants were rejected. This is the current reel
revision, not an automatic shared-default or existing-delivery replacement.

## Approved three-clip Dil Ibaadat typography (2026-12-11)

For `input/NewSong_ThreeClips_DfHl9`, the user's new sunset screenshot authorizes
heavy wide Roman caps with small white connected handwritten Roman phrases at
opposing corners. Project-local `typography_override.json`1.0.0 and
`validation_baseline.json` own this exception: Archivo Black and Allison with OFL
licenses, compact upper lyric band and discreet edge definition. Actual dark-shot
phone checks rejected dark-on-dark fill; existing background-responsive light-ghost
policy uses warm grey168/158/144 at0.76 beneath white script for this reel.
Urdu is replaced only in this requested reel. Existing grade, transitions, motion,
audio, watermark and upload settings remain protected. The user separately approved
the three exact lower-resolution source files after disclosure; the hash-bound
`source_resolution_exception.json` governs their upscaling, not a shared relaxation.
User-supplied source provenance remains unverified rather than assigned stock URLs.

## Kitni Ajeeb word synchronization (2026-12-11)

For `input/KitniAjeeb_DaKy0`, the user requested the same typography with text
appearing as the lyrics go. Preserve the accepted Archivo Black caps and fine
white Allison; each phrase begins with its currently spoken initial word in caps,
then displays its keyword on that word's onset. Small right-hand context words
remain masked until their individual onsets; left context repeats only words
already spoken. The existing opacity pop and closing loop remain. This is a
project-specific timing instruction, not a retrofit of completed reels.
`synchronization_override.json`, `lyrics_layout.json`, `word_alignment.json`,
the pinned renderer and `validation_baseline.json` own the implementation.
Prompt-free Hindi/Urdu timestamps and saved vocal-band rises support the timing;
mask/onset and pass-reset tests complement actual composed and encoded review.

## On-screen lyric style catalog (2026-12-18, updated 2026-12-19)

Active styles for new reels: **L2, L3, L5, L5a and L8**. Choose one per reel to fit the song and shots,
show it in the combined review preview, and record the choice in the project. Adding
a style here does not change the shared default, completed reels or saved snapshots.
The `© @scenebysahil` watermark and Intezaar intro title stay the same with every style.

| ID | Style | Look and sync | Owner / first use |
| --- | --- | --- | --- |
| L2 | Dark caps + fine Urdu phrase | Large dark Bebas (about 230 px) behind one small thin white Urdu phrase (58 px) through its middle. | `input/NewSong_Clouds_Dgfqt/typography_reference.json` |
| L3 | Red caps + small white Urdu | Bebas RGB 180/8/8 at 0.90 with 58 px thinned warm-white Urdu across the middle. | Saiyaara, `input/NewSong_Everyday_DfTX4` |
| L5 | Heavy caps + white handwriting | Archivo Black caps 34/27/25 at 0.90 (night: 168/158/144 at 0.76) with small white Allison phrases at opposite corners. No Urdu. | Dil Ibaadat, `input/NewSong_ThreeClips_DfHl9`, sections above |
| L5a | L5 word-synced | L5 with each keyword and context word revealed on its own sung onset. | Kitni Ajeeb, section above |
| L8 | Cascade word-by-word (bilingual staircase) | Small serif Roman + Naskh Urdu words stepping down-right, white then yellow, each word hard-on at its sung onset; see below. **Production-proven, user-praised.** | Na Aaunga Kabhi, `input/NaAaungaKabhi_DfgicF` (delivered 2026-12-19); reference `references/cascade_lyrics_20261218` |

(L7 is the Intezaar intro title, which is not a lyric style; see SIGNATURE_INTRO.)

Retired 2026-12-19 (user: "remove L1, L4 and L6, we dont need them anymore"). These are not offered
for new reels. Their delivered reels, project overrides, renderers and history stay unchanged for
exact rebuilds, and the IDs are not reused.

| ID | Retired style | Last owners |
| --- | --- | --- |
| L1 | House ghost caps + Nastaliq Urdu word pairs (house default typography in `config/VIDEO_GENERATION.json`) | Early house reels |
| L4 | Red Bebas caps + larger white Urdu | Tu Bhi Tadpe, Jab Chali Sard Hawa, Mohabbat Ki Raahon, Tum Se Hi, Kya Yeh Mumkin Hai, Mohabbat Si Zamana |
| L6 | Gold handwritten quote (quote reels) | Your Path, Give It Your All |

### L8 Cascade word-by-word (reference 2026-12-18)

User: take only how the reference reel's on-screen lyrics look and sync, nothing
else, and add it to the list for future videos. Measured spec, timeline and limits:
`references/cascade_lyrics_20261218/review.json`. Shots, grade, audio and cuts in
that reel are not approved for reuse.

- Layout: one small word per line in a diagonal staircase stepping down and right
  (about 82 px down and 70–120 px right per word at 1080x1920). Each new word starts
  around the right half of the previous word. The stack starts left of centre at about
  27–40% frame height in open sky or mist.
- Size and type: regular-weight classic book serif, about 68–76 px at 1080 (ascender
  to baseline about 50 px). Urdu is Naskh-style at matching visual size, not Nastaliq.
  Flat fill; no outline, band, glow or shadow.
- Scripts: each word appears once, in either Roman or Urdu, roughly alternating
  (keh / کر / alwida). Never the same word in both scripts.
- Colour: words 1–2 of each line white (251/253/254); word 3 onward yellow
  (242/209/22) for the payoff half of the line.
- Sync: one sung line per shot. The cut and the first word land together on the
  line's first sung onset. Every later word switches on fully in one frame at its own
  onset: no fade, pop, scale, slide or jitter. Words accumulate, stay still and clear
  together at the next cut. A line that continues into the next shot is rebuilt word
  by word; its continuation starts a second staircase to the right.
- Production: exact reference fonts are unidentified; the approved build uses Times
  New Roman for both scripts (see below). Show the preview for approval on each new
  reel. Do not use the retired L1 opacity pop with L8.

### L8 production recipe (proven on Na Aaunga Kabhi, 2026-12-19)

User approved the review and the delivered reel ("it was great work"); L8 is a
ready-to-use catalog style for both agents. It is chosen per reel, not a silent
default. Working implementation to copy for the next L8 reel:
`input/NaAaungaKabhi_DfgicF/make_l8_preview.py` (review preview),
`render_main.py` (main edit), `l8_layout.json` (all words, scripts, colours, onsets,
stack positions) and `final.json` (signature main_reel).

- Exact values: `C:/Windows/Fonts/times.ttf` 72 px for Roman and Urdu, rendered as
  Edge-shaped sprites through engine/html_text.py; white 251/253/254, yellow
  242/209/22; line step 82 px; next word starts at 0.55 of the previous word's sprite
  width (0.5 for 6-word lines), clamped 60 px from the right edge.
- Placement: choose each stack's top-left (`x`, `y`) per shot in open sky or dark
  space above the subject, roughly x 150–250 and y 470–640 at 1080x1920. Keep it
  clear of the sun, lamps and the watermark.
- Words and colours: Urdu spellings from the ur ASR, corrected where needed (e.g.
  ضائع for zaaya). Alternate the scripts per word. Words 1–2 of each line are white
  and the rest yellow.
- Timing: take word starts from the dual hi/ur ASR, snap them with
  engine/snap_onsets.py, and keep the ASR time where the snap jumps back to the previous
  word. Cuts go on line onsets. Pin each shot's first word to its cut frame at full
  precision (`round(frame/30, 6)`); 4-decimal rounding showed the word one frame late.
- Title: with the Intezaar title, words sung before the reveal appear complete on
  the reveal frame. The main edit starts at frame 0 with shot 1 held on its approved
  first source frame under the title, so the visible trim is unchanged.
- Long lines: when a line runs longer than its shot plan, a second staircase may sit
  to the right. A text-only reset inside a shot is allowed only with explicit approval
  (approved once at 9.55 s in this reel).
- Pipeline: house moody_cinema (seed 7) and the fixed watermark, CRF15 BT.709 main
  intermediate, `engine/render_intro.py` main_reel UPLOAD with the reveal locked,
  lossless h264_metadata BT.709 retag (decoded MD5 identical), encoded QA that checks
  every cut frame, delivery, then automatic cleanup.
