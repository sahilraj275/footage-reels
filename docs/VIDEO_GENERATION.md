# Existing video generation contract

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
authorize cleanup or publication. If the Drive mount is unavailable, retain the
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
Retain masters,
receipts and accepted-revision backups until cleanup is authorized.

After delivery run build_library.py: it preserves old paths/catalog entries and scans
both old source folders and footage/pixabay, footage/coverr, footage/manual, including
candidates. New provider metadata matches MD5. Record actual selected uses via record-use
and update PROJECT_HISTORY/IMPLEMENTATION_STATUS. Never delete library footage.

Standing scoped cleanup authorization (user,2026-12-10): after downloads/builds,
keep space tidy by recycling redundant project Downloads media and unused temporary
render/pass files after source preservation and verified delivery. Preserve final
UPLOAD/covers/Captions, library footage and reproducibility/QA receipts; never delete
unmatched/personal Downloads or active inputs. Do not empty the Recycle Bin.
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
