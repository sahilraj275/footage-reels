# Footage Reels

Shared footage-based lyric reel project for @scenebysahil. This repository contains
the implemented sourcing/review pipeline, renderers, protected configuration,
project instructions, reel plans, source manifests, QA and delivery receipts.

Read [AGENTS.md](AGENTS.md) before working on the project. The current handoff is
[docs/IMPLEMENTATION_STATUS.md](docs/IMPLEMENTATION_STATUS.md), and completed work
is recorded in [docs/PROJECT_HISTORY.md](docs/PROJECT_HISTORY.md).

## Signature reels with Codex and Claude Code

Start a chat in this repository and say “make a reel on this” with a recording. Both assistants use [the shared workflow and scoring rubric](AGENTS.md) through the project instructions. [CLAUDE.md](CLAUDE.md) imports those instructions. See [the signature workflow](docs/SIGNATURE_INTRO.md) and [Studio guide](docs/INTRO_STUDIO.md).

For chats started outside this checkout, add the following scoped instruction to your own Codex or Claude Code user instructions, adjusting the path to your local checkout.

> For new footage reel requests, including “make a reel on this”, use C:/footage-reels unless I specify another project. Read C:/footage-reels/AGENTS.md first. Follow its complete workflow and weighted rubric automatically, including five contextual hooks and the Intezaar signature. Respect explicit overrides. Do not require opening Studio.

New reels default to **Intezaar / Main song** (`intezaar-song`). The song starts on the first frame. The original title animation adapts to a clean shot boundary, lyric or beat near 2.83 seconds. Both assistants propose five original hooks inspired by conversational song replies, dedications and audience prompts, then wait for approval of the transition and shots together. The local song and footage for the Studio sample are placeholders. Select your own media before previewing on a fresh checkout.

The [classic Intezaar preview](templates/intezaar/preview.mp4), filtered audio and visual assets are included. Supply your own main media. Personal history, reel exports and other imported templates remain local. Studio uses the existing Windows Python and FFmpeg setup with Tk, Pillow, NumPy, OpenCV, SciPy, the local Windows fonts and headless Edge for colour emoji. Local lyric alignment also needs cached faster-whisper weights.

## Project documentation

- [Visual identity and source review](docs/VISUAL_STYLE.md)
- [Footage selection and saved-state workflow](docs/FOOTAGE_WORKFLOW.md)
- [Typography, audio, rendering, QA and delivery](docs/VIDEO_GENERATION.md)
- [Caption packs and credit handling](docs/CAPTIONS_SEO.md)
- [Shared configuration map](config/PROJECT.json)

## Working environment

The existing environment is Windows/PowerShell with Python, FFmpeg/FFprobe and
the installed Python dependencies used by the engine. Urdu shaping uses headless
Edge and the saved fonts; preserve the protected implementation and configuration.
This project is separate from `C:/music`.

Start with:

```powershell
python engine/check_project.py
python engine/footage_fetch.py status <Song>
```

Read a reel's saved recipe and project-local resume instructions before running it.
Some explicitly authorized exceptions require a project-local evaluator or launcher.
Do not restart completed projects, reset approvals or render simply to sync files.

## Version control and media

Git tracks code, documentation, settings, fonts/licenses, source/lyric plans,
configuration snapshots, review metadata, library indexes, QA and delivery receipts.
It excludes `.env`, provider/runtime caches, browser profiles, audio, footage,
images and temporary render files. Source media and completed upload packages remain
in the verified local library and the established Desktop/Drive folders.

A fresh clone needs the corresponding media restored before media-dependent checks
or renders can succeed. Saved manifests retain the original local paths and hashes;
Git alone is not a backup of the video/audio bytes. Never commit API keys or signed
provider URLs. Never change protected visual/audio/export settings during Git setup.
