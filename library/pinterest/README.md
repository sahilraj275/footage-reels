# Pinterest footage collection

This collection began with three user-confirmed Pinterest downloads on2026-12-11;
new archived Pinterest clips are added through the same workflow. They remain
available for fitting future reels. Their original Pinterest
pin URLs, original creators, locations and licences have not been supplied.

Open `contact_sheet_01.jpg`, `contact_sheet_02.jpg`, etc. for the full visual index
(`contact_sheet.jpg` is the first-page shortcut), `clips/` for the videos, or
[catalog.csv](catalog.csv) / [catalog.json](catalog.json) for searchable metadata.
Clip files are verified links or copies of the existing archived library bytes;
the original library paths, source IDs and usage history remain intact.

The collection is integrated into the approved library and main `library/catalog.csv`.
Tags cover the scene, light, mood and lyric space. The main library builder preserves
Pinterest tags and recorded delivery uses on later rebuilds.

Future reuse still needs a fitting lyric/mood, actual interval/motion/readability
review and the existing source-mix rules. Native resolutions are recorded honestly;
the earlier reel's lower-resolution and quiet-hook exceptions do not automatically
apply to another reel. Pinterest provenance does not establish an Indian location.

To register another **already archived and reviewed** Pinterest download:

```powershell
python engine/pinterest_library.py add --sha256 <archived-sha256> --title "Scene name" --tags "night,moon,quiet"
python engine/pinterest_library.py refresh --contact-sheet
```

Supply `--pin-url https://www.pinterest.com/pin/<id>/` when the actual pin is known.
For archive-only storage of a new download:

```powershell
python engine/pinterest_library.py archive --source "C:/Users/shahi/Downloads/clip.mp4" --title "Scene name" --tags "night,moon"
python engine/pinterest_library.py refresh --contact-sheet
```

Archive-only clips are marked `ARCHIVED_UNREVIEWED`, with no production approval or
usage claim. Their native resolution and review cautions remain visible. Inspect
the actual proposed interval, authenticity, crop and lyrics before approving use.
Original Downloads are retained during an archive-only import.
Videos and preview images stay local and are excluded from GitHub; metadata is tracked.
