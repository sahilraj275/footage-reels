# Intro Studio 2

New projects open with **Intezaar / Main song**. Choose your recording and clips, set your hook and keep **Intro seconds** on **auto**. Use **Transition** to check the opening and the first lyrics. Enter seconds to lock a particular duration. The separate-soundtrack original, warm 2.0 variant and no-intro mode remain selectable. See [Signature workflow](SIGNATURE_INTRO.md) for automatic hook selection, history and manual overrides.

Run the supplied Open Intro Studio.cmd launcher, or use these commands in PowerShell.

    Set-Location C:\footage-reels
    python engine/intro_studio.py

Studio starts with example settings. On a fresh checkout, select your own clips and song. The example media, imported reels and personal hook history stay local. The Intezaar preset includes its own audio and preview. Choose Open job to load any supplied .job.json. Jobs resolve relative paths from C:\footage-reels. Template files resolve inside their own folders. The launcher opens the installed project.

## Make a reel

1. Choose a thumbnail at left, or No intro. Preview opens the template and its saved sound in your default player. Intezaar is protected and uses the original isolated shutter, film and whoosh. Any reference you import separately retains its mixed soundtrack unless you replace that audio.
2. In Picture, browse for clips. Separate paths with | to reorder. Main duration excludes the intro. The footage fills 9:16, with embedded audio muted. Choose a grade or off. For advanced trimming, set file, in (seconds), x and y (0 to 1) on each clip in the job. Use fit set to contain to preserve the whole image with bars.
3. In Sound & beats, choose the main recording and start time, then set fades and select a beat if desired. Choosing a new song clears the previous timing grid and lyrics. Review the times after changing the song start or crossfade.
4. In Lyrics, import a timed file, type lyrics and choose Align lyrics, or use [] to omit lyrics.
5. Transition plays the intro plus up to three seconds of main footage. Quick preview renders the whole edit at 360 × 640. Both use the actual two-source mix. Draft colour approximates the house look and skips expensive spatial effects. Previews stay in .cache/intro-previews.
6. Export MP4 to an unused name. Studio writes a log, reusable .job.json and .render.json receipt beside the video. The full export uses 1080 × 1920, 30 fps, BT.709, two-pass H.264 with a 9 Mbps target and 48 kHz stereo AAC. Studio adds no watermark by default. Marks already in input footage remain visible.

## Import and manage a template

Choose Import reference MP4. The detector ranks sustained picture changes during the first 30 seconds and discounts short flashes. The suggested end is the first excluded frame at 30 fps. Check both images. Choose another candidate, use the frame buttons or type any time inside the video and click Check cut. A flash, continuous shot, unusual opening or gradual dissolve may require manual adjustment.

Name the template, optionally replace the opening audio and save. The library retains a complete byte-for-byte copy of the MP4 for future adjustments, plus its own intro.wav, thumbnail, preview and template.json. Silent sources need a replacement audio file. The original video is decoded directly for final rendering. Imported text, animation, colour and transitions are embedded pixels. No editable layers or unmixed music stems are recovered. Nonvertical reference frames are fitted with bars to preserve typography.

Edit reopens the trim controls for imports. For editable title templates, duplicate the preset, change title, duration or audio on Picture, then click Edit to save to that copy. Rename keeps the ID unchanged. Duplicate copies the entire asset folder. Delete moves the folder to C:\footage-reels\.intro-archive. For recovery move the archived folder back under templates with its original ID if that ID is free, then Refresh. Keep complete folders when backing up. The archive also holds previous revisions of edited presets.

## Sound and beats

Gains are linear. Use 1 for original level and 0 to mute. Enter pairs separated by / for the intro and song gain and each track's fade-in and fade-out. The normal zero-overlap splice uses short ramps. Hard cut clears both inner ramps and overlap. A positive crossfade starts the song early and replaces the inner ramps with complementary linear fades. The main recording never stretches. Insufficient media fails with a message instead of silently padding. For legacy intentional intro padding, use audio.allow_padding set to true in JSON.

Find beats analyses the selected song locally, starting at Song start. Choose a beat in absolute song seconds from the dropdown or type a time. This overrides Song start. With a 0.4 s beat and 0.18 s crossfade, song playback begins at source 0.22 s and reaches 0.4 s at the picture cut. Clear removes the override. Use Apply grid after changing the step or crossfade. Review the cut list, especially on quiet or changing-tempo tracks.

Manual cut and lyric times are seconds relative to song playback, including any crossfade. Avoid cut markers inside the overlap. Cuts round to the nearest 30 fps frame. Each interval advances to the next clip, cycling from the selected trims. An empty list in the interface divides time evenly unless automatic or BPM mode is configured. In JSON, beats takes precedence. Omit it and set auto_beats to true with beats_per_cut, or supply bpm and optional first_beat. transition_beat sets the absolute source beat. song_in selects the ordinary source start.

## Lyrics

Use UTF-8 LRC or SRT with timestamps relative to the full song. Studio clips the cues to your playback interval. It estimates word timing within each line using word lengths. Standard LRC line timestamps are supported. Embedded karaoke syllable timing is ignored. Shift timing moves all cues. Edit the JSON directly to adjust individual words or lines.

For local alignment enter plain text with one phrase per line. Choose Align lyrics and enter hi, ur or en, or leave language blank. With an empty editor the cached faster-whisper base model attempts transcription. Supplied words are distributed over the detected vocal word times in order. Skipped words, long held notes, backing voices and transliterations can affect the result. Check all automatic timings by ear. Choose a local font that supports the script.

    [
      {"text":"Jab chali sard","on":[0,0.38,1.36],"end":3},
      {"text":"hawa","on":[2.04],"end":3,"x":0.62,"y":0.5,"color":"#ffdf16"}
    ]

One onset per space-separated word. The global font file, size, normalized x/y and colour are defaults. Lines can override those settings and specify gap, fade and wrap (characters). Longer text wraps and a shadow improves contrast.

## Command line and maintenance

    python engine/render_intro.py --list
    python engine/render_intro.py config/intro_sample.json --transition --out output/check.mp4
    python engine/render_intro.py config/intro_sample.json --draft --out output/draft.mp4
    python engine/render_intro.py config/intro_sample.json --out output/demo_UPLOAD.mp4
    python engine/verify_intro.py output/demo_UPLOAD.mp4
    python engine/tests/test_intro.py
    python engine/tests/test_studio.py
    python engine/check_project.py

The verifier needs the adjacent receipt, source audio and installed template. The full two-pass export uses about 187 MB of temporary disk per second to reuse composited frames. The cache is removed after rendering. Dependencies include FFmpeg/ffprobe, Python, Tk, Pillow, OpenCV, NumPy, SciPy and optional local faster-whisper weights. CPU grading can take several minutes. Nothing is sent to a publishing service.

Intezaar retains the existing word masks, burn plates and timing. Use intro.text and intro.styles keyed by zero-based word index for custom typography. Replaced letters use local serif and script fonts. To restore only its filtered reference sound, run python engine/intro/intezaar_sfx.py PATH_TO_ORIGINAL_61172. To also rebuild the plates and masks, use python engine/intro/extract.py PATH_TO_ORIGINAL_61172. These rebuilds overwrite the corresponding bundled assets. The new MP4 importer is independent of those two reference-specific utilities.
