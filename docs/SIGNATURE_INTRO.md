# Intezaar signature workflow

## New reel default • original visuals with main song

Set `"template": "intezaar-song"` for new jobs. Studio opens config/intro_sample_song.json. Keep **Intro seconds** on **auto** to let the cut follow the footage and song. Enter a numeric duration or set `intro.duration` in JSON to lock timing. Use explicit IDs to replay older settings. Untagged legacy hook shortlists and jobs requesting separate intro audio keep the original preset when no template is specified.

### Hook and review

Follow the reference-inspired hook section of AGENTS.md. Save `signature.reply` and five contextual candidates with text, accent, style, score and breakdown. Use a question the song answers when the lyric fits. Check both lines as a conversation and vary the approach across reels. Run `python engine/render_intro.py JOB.json --transition --out REVIEW.mp4`. Save the measured `job.reveal.frame` in the approval record and compare it with the final render receipt. Keep local songs, hook history and review exports out of Git.

The planner uses 85 frames as a starting point and searches frames 72–108 at 30 fps. On an unsigned main_reel it checks the shot list or detects picture changes. It ranks suitable shot boundaries against lyric cues, detected beats and distance from the target. Without a suitable boundary it considers a phrase, beat or the original target. Short-remnant protection still runs afterward. The original title animation and film burns scale together. The song plays once without a splice.

For clips, enter footage-relative timestamps using the nominal 85-frame reveal in auto mode. The renderer adjusts clip duration, later cut markers and timed lyrics to preserve their song positions. Leave enough source for a slightly earlier reveal. For an explicit beat inside the window, the renderer adjusts the reveal while keeping the selected song start. Outside the window, the traditional seek-to-beat behaviour applies. Review the actual cut in the transition preview and check job.reveal in the render receipt. If the automatic choice misses the musical phrase, choose the correct duration and recheck the transition before approval.

### First shot after the title

For new clip jobs set beat markers and timed text relative to the reveal. Choose a musical first cut at or after 0.8 seconds of visible footage. The planner moves a shorter opening to 24 frames if there is room and preserves later markers. If the source is too short or the next marker is too close, revise the trim or choose a later beat before presenting the review. The shortened shot should never be hidden under the title.

On an existing main_reel the renderer checks for a cut less than 12 frames after the reveal. It uses the house shot manifest when available and checks for visual changes otherwise. For an early cut it prefers matching verified source footage from just before the incoming trim. Up to two unavailable frames can use a repeat of the first clean frame. Without a usable source the incoming frame fades in over the short interval. Check for early baked captions in that fallback and use a clean source when needed. Detection is heuristic for unindexed footage. Inspect the rendered transition and read job.opening_fix in the receipt. No recording offsets or later lyric timings are changed.

The job keys opening_min_frames (new clips) and opening_guard_frames (existing edits and visual QA) override the respective preset values. Set the relevant value to zero only for a deliberate exception.

## Intezaar 2.0 • song-first option

Choose **Intezaar 2.0 / Song first** in Studio or set `"template": "intezaar-v2"`. The original `intezaar` remains available and is still the default for existing jobs. The 2.0 preset uses one continuous recording without an intro track or crossfade. Leave the intro audio blank and crossfade at zero. The library demo uses a local recording. Select your own song and replace the demo title for each job.

* For clips, `song_in` is the first audible source second. The default intro runs for 2.8 s. Set `intro.duration` to the measured lead-in in seconds (minimum 1 s, rounded to 30 fps). An optional absolute `transition_beat` sets the picture cue and backs up the audio start by that duration. Select a later cue if there is insufficient lead-in. Main duration, lyric cues and cut times are relative to the footage reveal. Import subtitles after choosing that cue. Keep the song long enough for both sections.
* For an existing unsigned house edit, set `main_reel` to the original MP4. The title covers its opening picture and captions until the reveal. The recording plays from zero. The next five frames fade in. The remaining timeline stays in place. This mode re-encodes picture and sound and does not extend the edit. Use classic Intezaar to prepend a separate intro and preserve every main frame.
* Listen to the lead-in and answer. Save the sung answer as `signature.reply`. Write five candidates and add a `style` to each from `lyric_reply`, `conversation`, `dedication`, `audience`, or `confession`. Prefer an everyday question whose answer lands in the first revealed line. Use natural language over forced variety. Apply the existing rubric and history checks. Manual text and accent still take priority.
* Run `python engine/render_intro.py JOB.json --transition --out REVIEW.mp4` to preview the title and up to six seconds of footage. Set `review_hd` to true for a 1080p transition preview. Use `--hook-preview JOB.json` for only the hook. Review output is never added to history. Verify with `python engine/verify_intro.py REVIEW.mp4`. Use the usual full render only after approval.

## Original Intezaar

This section describes the legacy separate-soundtrack option only. It is integrated with the existing Studio renderer. No separate Studio session, external AI endpoint or new design is needed.

## Creating a reel in conversation

1. Check the actual selected interval, its audio, approved lyric text, transcription and any poetry or shayari source. Resolve differences against the recording. Identify what the speaker is feeling and the small real-life situation that conveys it. Read the existing hook history with python engine/render_intro.py --history.
2. Use your own language reasoning to write five fresh, distinct hooks in conversational Roman Hindi or Urdu for this passage. Aim for 4–9 words each. A specific everyday detail, a question the listener might ask privately, a direct statement or an occasional POV line can work. Avoid literal lyric excerpts, self-conscious poetry, forced slang, filler, near repeats and generic lines. Never sample from the example or test jobs.
3. Finish each hook with one appropriate emoji. Name exactly one meaningful word to receive the existing yellow script. Use the Hook scoring criteria in AGENTS.md. Store the points for lyrics, relatability, curiosity, language and readability in breakdown and their sum out of 100 in score. Resolve ties by lyric connection, then relatability, and list the preferred tied choice first. Document the strongest reason in the meaning field. If the user chose a hook, preserve the wording and supply the accent and a suitable final emoji unless the user specifies them.
4. Save the selected passage, source, meaning, unique reel_id and all five scored options in the reel's job. The renderer checks the candidates against previous reels, rejects copied passage text and uses the highest-scoring eligible hook. An explicit manual hook takes priority. For an oversized hook rephrase the text without changing the fixed type size. Keep a job's reel_id stable on rerender. Inspect the rendered opening, cut and main section. Do not add the intro twice.
5. Follow **Mandatory combined preview and user approval** in AGENTS.md. In one response, show all five scored hooks with a recommendation, the actual playable intro with audio and the 4–5 selected Pinterest shots with thumbnails, motion previews, proposed order, timing and lyrics. Ask for approval and wait. Generate only review assets at this stage. Save the pending review. If the user changes anything, refresh the relevant previews and present the whole revised set again.
6. After explicit approval of the current review and the usual technical checks, use the normal main edit and verification workflow. Keep original sources, trims, lyrics, main song, brand and render settings intact. Inspect the first main frame at 3.900 s. Main lyric and footage cue times are relative to that cut. Opening text checks apply to the title, and footage checks apply to the main edit. A production delivery must use the verified combined export. Test reels stay local.

## Job formats

For this separate-soundtrack workflow explicitly select intezaar. Add a signature object to the existing song, clips, duration and lyrics. The template is resolved before composition. Use a clean signature job without intro overrides, replacement opening audio or a crossfade. Main music gain and tail fade are independent. For existing completed edits or outputs from other house renderers, use main_reel in place of clips and song. Its embedded soundtrack is the main recording. This path accepts a 1080 × 1920 H.264 30 fps edit with aligned audio. It copies the main video, joins the intro and encodes the combined AAC. It preserves the full picture and pads the fractional final audio frame if necessary.

See engine/tests/test_signature.py for a synthetic job structure. Local production shortlists and history stay outside Git. For each new reel, write new content in input/<reel>/signature.json. Save UTF-8 JSON. A signature block has the following fields.

- reel_id is the stable project or song-cut identifier. source identifies the lyric evidence. passage quotes the selected section locally. meaning records its interpretation.
- candidates contains five objects with text including the emoji, accent naming the word without punctuation, and numeric score. The words can occupy different positions. The profile keeps its 60 px serif and 72 px script, centred line, original gaps and four animation cues. Extra words share existing cues. The emoji enters with the last cue. Original masks remain available for the original title. Replacement wording uses the existing preset's configured local fonts.
- signature.manual is an optional object with text and accent. It overrides the ranking, including when the user expressly wants a repeat. Manual wording can be outside 4–9 words if it fits. A user-specified hook can also be passed as intro.text with its final emoji and intro.accent.
- For another template, set template to its ID and omit signature. For no intro, set template to "none" in a clips job, or use the original main edit directly. No other production renderer is changed.

## Commands

Run from C:\footage-reels with new output filenames.

    python engine/render_intro.py --history
    python engine/render_intro.py --hook-preview input/<reel>/signature.json --out output/<reel>/title-review.mp4
Stop here and present the combined review. Run the following commands only after approval.

    python engine/render_intro.py input/<reel>/signature.json --out output/<reel>/with-intro_UPLOAD.mp4
    python engine/verify_signature.py output/<reel>/with-intro_UPLOAD.mp4

Use engine/verify_intro.py for normal clips jobs and engine/verify_signature.py for main_reel jobs. For existing house videos the verifier checks every decoded main frame, intro background, placement metadata and both audio intervals. Keep the .render.json receipt beside the MP4. Used hooks are recorded only after a successful full render in library/hook_history, one JSON record per reel and normalized hook. The comparison ignores punctuation, case and emoji and screens similar wording. Semantic repetition still needs a human or assistant review. A draft does not consume a hook.

Studio opens on the configured preset. On Picture, type a title with one final emoji and use Yellow word to choose the emphasis. The field can be left blank for a local word choice. The original title, plain legacy titles, other templates, no intro, audio controls and reference import remain available. The desktop form does not infer the meaning of lyrics or call a language service. Contextual authoring takes place in the Codex or Claude Code conversation. If a job has no signature and no title override it uses the saved template text.

## Verification and maintenance

Run python engine/tests/test_signature.py, python engine/tests/test_intro.py, python engine/tests/test_studio.py and python engine/check_project.py. The signature baseline stores SHA-256 hashes of the original preset, masks, film plates, thumbnail, intro.wav and preview. Preserve those files. For color emoji, the existing local html_text renderer uses the Windows Segoe UI Emoji font and a disposable headless browser profile. Its cache is under .cache/intro-emoji. Check unfamiliar or newer emoji on the rendered frame.
