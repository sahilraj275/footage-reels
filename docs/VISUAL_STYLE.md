# REAL_WORLD_CINEMATIC visual standard

Executable authority: [REAL_WORLD_CINEMATIC.json](../engine/footage/profiles/REAL_WORLD_CINEMATIC.json).
This document interprets that configuration. Search/review mechanics are owned by
[FOOTAGE_WORKFLOW](FOOTAGE_WORKFLOW.md); typography and grading by
[VIDEO_GENERATION](VIDEO_GENERATION.md). A prose edit does not change executable rules.

## Identity, subjects and storytelling

Backgrounds must look naturally filmed by a human with a phone/camera: authentic,
intimate, nostalgic, peaceful, atmospheric and emotionally expressive. Prefer natural
light/colours, plausible exposure imperfections, restrained composition, sharp native
footage, stationary framing, gentle handheld drift or smooth passenger travel. Ordinary
environmental details should connect a scene to someone's life. Cinematic does not
mean an excessively polished commercial shoot.

Standing phone-style preference (user,2026-12-08): "the shots shoul be feel like a
person have taken from phone"; later asked to save this for both agents. Apply it
to future footage searches. Choose a believable personal viewpoint: someone on
a street, rooftop or balcony looking at beautiful clouds, wires, birds, ordinary
roofs, trees or a small moon; or a real view through a home/car/train/bus window.
Keep aesthetically pleasing composition, natural exposure and real environmental
movement, with still framing or gentle genuine handheld breathing. A landscape
must feel observed by a person rather than staged as a glossy travel postcard.
Do not manufacture camera shake. Phone-like appearance is the criterion; actual
phone capture is unverified unless the source supplies recording-device evidence.
Existing resolution, lyric readability and full motion-review requirements apply.
The six-shot Tera Mera Rishta reel is the saved selection example; its explicit
single-sunset time-compression exception does not permit future time-lapses.

Indian setting preference (user,2026-12-08): future searches default to everyday
India-based scenes. For the current Saiyaara shortlist this replaces all four
earlier candidates, which lacked supported Indian locations. Prefer recognisable local life when it fits the song:
Indian Railways, neighbourhood lanes, chai stalls, local markets and real passenger
views. Keep the same intimate, naturally filmed phone-like appearance and readable
lyric space. Record concrete source location/India-specific metadata; creator
nationality, generic South Asian appearance or a search keyword alone is insufficient.
Do not claim an exact city without source support. This is an editorial location
requirement, not a new scoring weight or a reset of existing approved projects.

Night-mood warm-light shots (user,2026-12-09: "search only for these type of beautiful
shot taken by a person phone"; asked to save as the shot type to search for). Model:
the Tu Bhi Tadpe reference/reel (input/TuBhiTadpe, delivered selection). Search for
dark, quiet, personally observed scenes lit by ONE warm source: bonfire with sparks,
street lamp in night rain seen from a balcony/window, lamp glowing through leaves or
flowers, fairy/string lights on palms, roofs or cafe canopies, a lit night street
with trees and autos, and a calm sunset over water with a lone boat as the closer.
Prefer native 9:16, still framing or slow genuine movement, deep shadows and a clear
mid-frame band for red Roman + white Urdu lyrics. Avoid flat daylight, busy crowds,
drone/tourism gloss, close-up product-style fire or bokeh-only fillers. Dark shots
still need clean exposure; darken a bright sky per shot only enough for white Urdu to
read. The India default above still applies: record country evidence for each clip.

Read the lyrics/meaning and listen to the recording first. Record context, emotional
progression, musical intensity, nostalgia, romantic/melancholic atmosphere and a
one-line story. Connect physical places, lighting and perspectives into an emotional
arc; do not illustrate every lyric literally or recycle a fixed subject list.

Examples, not a restrictive list: moon behind wires/roofs/trees; sunset past buildings;
natural clouds above a neighbourhood; blue-hour streetlights; quiet roads/wet streets;
rain through house/car windows; passenger night drives; train/bus windows; balconies;
warm outdoor lamps/real tables; ocean waves, beaches and mountains from a human vantage;
trees in wind, evening birds and quiet everyday human experiences.

Select source atmosphere and palette for the individual song. The existing
moody_cinema render grade is protected; source selection does not replace it or
impose identical source colours on every song. Openers need movement and readable
lyrics; darkness alone is not intimacy.

Strongest-shot-first feedback (user,2026-12-08): "we have to use our best shots
... it works as a hook so people cant swipe". Compare the available sources and
their actual opening intervals before fixing the order. Frame0gets the strongest
composition that fits the lyric/story, shows natural movement immediately and
leaves readable lyric space at phone size. Save a short comparison and chosen
source/in-point in the project. This is an editorial review requirement, not a
new numeric ranking weight or a guarantee that viewers will not swipe. Keep all
existing authenticity, native resolution, full motion and sequence gates.

Quote-shot feedback (2026-12-07): choose aesthetically composed footage with a clear, dark text area. The full supplied quote must read easily at phone size, separated from lamps, reflections and busy textures. Inspect actual text-over-shot phone previews; darkness by itself is insufficient. Preserve the requested lettering style; scale/place it for readability.

Nature lyric reels (user,2026-12-07): prefer wide human-filmed ground or identifiable passenger travel views, clouds, green mountains and valleys with a Kashmir-like feel. People may be small within the landscape. Reserve broad clear sky or distant scenery for readable lyrics. Avoid close-up flowers/leaves and busy foreground fillers; use actual moving filmed footage, not still-image or synthetic travel montages. Do not claim a Kashmir location without source evidence.

## Shared reference interpretation

Consult [references/manifest.json](../references/manifest.json), the
[primary video](../references/real_world_cinematic/reference.mp4) and
[overview](../references/real_world_cinematic/overview.jpg). Their hash identifies
the same approved reference used by the visual profile. The old input path remains
a compatibility alias for identical bytes. The registry also preserves the available
Aashiq Dil song-specific shot/cut reference; its cuts are not universal.

| Reference interval | Scene | Reusable principle |
| --- | --- | --- |
| 0–3.5s | Moon below wires above a rough roof | Environmental context and quiet sky ground the subject |
| 3.5–5.9s | Orange sun, branches and birds | Ordinary silhouettes and natural haze feel personal |
| 5.9–8.2s | Cloud/sun above streetlight and trees | Ground-level details connect sky to everyday life |
| 8.2–10.1667s | Small moon above residential roof | Imperfect architecture and negative space create intimacy |
| 10.1667–16.3s | Lamp under a corrugated courtyard roof | Practical light, foliage and low-light texture feel inhabited |
| 16.3–20.7333s | Road through a car windshield | Dashboard and windshield establish a real passenger viewpoint |

Borrow perspective and restraint, not the original clips, exact colours or the same
moon/lamp/road sequence for every song. Judge zoomed moon scale contextually; this
reference does not authorize implausible/composited moons. Uncertainty blocks approval.
The benchmark's compressed 720p, embedded lyrics and creator handle are benchmark-only,
never acceptable source attributes. Reference video is not production source footage.

[Calibration](../reports/footage_intelligence/reference_calibration.json) records the
prior actual frame/motion inspection and its limits. It is not provenance certification
or classifier training. Never claim a new inspection just because calibration exists.

## Strict rejection

Reject AI flags or suspected synthesis; CGI/3D; animation/motion graphics; galaxies,
planets, nebulae, spacecraft, outer-space/Milky Way astro imagery and detached telescope
moons; implausible giant/composited moons; fantasy/surreal environments; artificial
particles/VFX; unrealistic textures or lighting; corporate promotions, studio/isolated
product subjects and excessively polished commercial stock. Black-background subjects,
macro product looks and glossy CGI-like scenes fail the personal-footage aesthetic.

Reject drones/aerials, time-lapses/hyperlapses, shaky or distracting motion, watermarks,
logos, embedded text, distracting readable signs, large clipped highlights, weak source
detail and unusable crop. A reviewed crop may avoid an ordinary sign elsewhere in a
real shot; never crop away a watermark to manufacture an eligible source. Religious
building/sign issues in historical sources require a suitable interval/crop or another
clip. No Pinterest/TikTok reposts.

Keyword matches never override rejection. Broad **moon, sky, stars, lunar** tags alone
are allowed: evaluate context and actual frames. Non-AI-labelled footage is not
necessarily authentic, personal, relevant or sufficiently composed.

## Verification and framing

Inspect five representative full-context frames and five proposed 9:16 crops across
the exact interval, plus three ordered six-frame motion bursts. Check object/scale
plausibility, natural light, temporal coherence, composition, perspective, imperfections,
synthetic appearance, emotional fit, signs, highlights and the planned lyric region.
Preview the full interval when samples leave doubt. Image metrics are review hints,
not an AI/authenticity or readability verdict.

Require native 9:16 crop width at least 1080 (1080x1920). Portrait is preferred;
landscape normally needs real 4K. Probe actual bytes and the first video stream;
filenames/API estimates can lie. Duration must cover the saved in-point and source
time at the saved speed. No silent loop/truncation fills a gap. Negative space must
remain usable across the interval and reserve the fixed watermark area at y=1470/1920.

Source-link presentation correction (user,2026-12-08): label native orientation and
dimensions on shotlists. A4Klandscape crop possibility must be disclosed rather than
presented as portrait footage. The Tu Mera Naam Le revision explicitly requires
native9:16sources; store this in its visual brief. General crop eligibility above
is unchanged for other projects where landscape is accepted. Source-page dimensions
support a shortlist; actual downloaded-byte probing is still required for approval.

An identified human or available vision-capable agent records actual observations,
checks, component scores, confidence/authenticity, inspected frame IDs and motion
review. Never fabricate inspection. Without vision or with uncertain authenticity,
mark unverified and require manual review. No paid AI service without approval.
Hashes bind source, shot, interval, speed, crop and evidence; changes need revalidation.

## Scoring and sequence acceptance

| Visual component | Maximum |
| --- | ---: |
| Real-world authenticity | 35 |
| Reference aesthetic similarity | 25 |
| Emotional relevance | 15 |
| Composition and lyric readability | 15 |
| Vertical framing and motion | 10 |

Initial acceptance: **80/100**. Strict violations reject at any score. Profile anchors
explain component scoring. Scores are editorial judgments, not model probabilities.
Likes, API position and keyword retrieval priority never establish a visual score.
Unverified candidates have no invented score; visually evaluated rejects retain reasons
and component scores. Never lower the threshold to avoid a missing shot.

Review the complete selected sequence for atmosphere, temperature compatibility,
emotion/story progression, connections, quality, repetition and lyric framing. Resolve
exposure/temperature jumps, quality drops and repeats with specific editorial reasons
or replacements. A high-scoring clip can still break the sequence. An intentional loop
return needs a story reason. Never repeat a source in consecutive reels; prefer fresh
equivalents over frequently used clips. Saved approved selections are reused on resume,
not re-ranked merely because another agent takes over.

Metadata eligibility, visual eligibility, sequence approval, encoded QA and publication
are distinct recorded stages. No irrelevant placeholder or artificial fallback fills a gap.

New-reel reuse is limited by the source allocation in FOOTAGE_WORKFLOW.md and
config/PROJECT.json; visual eligibility alone does not override the reuse allocation
or cap. Existing approved project snapshots remain authoritative.

## Relaxed sunset reference (user, 2026-12-10)

User requested shots like the newest downloaded reference to feel relaxed and
pleasing to the eyes and encourage viewers to stay. Supplementary reference:
`references/relaxed_phone_20261210/reference.mp4`; inspection evidence and limits
in that folder's `review.json`, `overview.jpg` and `motion.jpg`. Prefer glowing
layered sunset clouds, small birds flying or perched against open sky, calm water
and sunlit reflections, soft treeline/roof/utility-wire silhouettes, and personally
observed foreground details such as a railing. Seek compatible warm source light
and simple compositions with broad breathing room. Immediate gentle bird/water
motion can make a calm opener engaging; compare actual source openings as usual.
The reference's sky-and-bird opener is a useful composition example.

Apply this as an additional shot-selection direction suited to the song, alongside
India evidence and the phone-feel preference. Keep lyrics easily readable at phone
size; do not copy the reference's tiny embedded text or place ours over bright sun.
This approval changes no protected typography, render grade, timing, animation,
quality thresholds or export settings. It provides no guarantee against scrolling.
The reference is a repost with unverified capture device/location/authenticity/speed
and is never production media. Its sampled motion is not a substitute for reviewing
full candidate intervals. Prior approved projects and the cancelled TumSeHi state
remain intact.

## Song mood and night-shot choice (user, 2026-12-10)

Song-mood choice (user,2026-12-10): sometimes use calm night/dusk shots for sad or heartbreak songs and ghazals. Choose the shot atmosphere after listening to the recording and reading the lyrics; relaxed sunset footage remains an option when it fits. Night scenes should retain the personal phone feel, gentle natural movement, clean exposure and readable lyric space. Use the existing warm-light night examples in VISUAL_STYLE.
This is a flexible song-specific selection preference, not a requirement that every
ghazal or sad song use only night footage. India evidence, source review, existing
quality thresholds and protected typography/grade/render settings still apply.

## Muh Zabani visible creator mark: exact delivered-video exception (2026-12-13)

After full-size cover inspection disclosed the small original calligraphic creator mark at the bottom of the closing road shot, the user chose "sync it" in direct reply to keeping that marked video or replacing the shot. This explicitly accepts the existing `input/MuhZubani_Da5z8` video SHA256 `4b99a902d9e25015a987af44f2924935dd30ab1c8c153f687c1178d1eb516733`, with the mark visible. No source cropping, mark removal or new render is authorized by this choice. `visible_creator_mark_authorization.json`, `source_authorization.json`1.2.0, local review adapter/configuration and `validation_baseline.json`1.2.0 pin this exception to the exact source/video/renderer/composition bytes. Original failed source/manual-QA evidence remains saved. The source remains flagged as watermarked and ineligible for normal future selection; shared no-watermark gates and numeric thresholds are unchanged.
