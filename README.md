# Footage Reels

Shared footage-based lyric reel project for @scenebysahil. This repository contains
the implemented sourcing/review pipeline, renderers, protected configuration,
project instructions, reel plans, source manifests, QA and delivery receipts.

Read [AGENTS.md](AGENTS.md) before working on the project. The current handoff is
[docs/IMPLEMENTATION_STATUS.md](docs/IMPLEMENTATION_STATUS.md), and completed work
is recorded in [docs/PROJECT_HISTORY.md](docs/PROJECT_HISTORY.md).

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
