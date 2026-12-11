"""Sync the six prepared watermark revisions ONLY after the user's delivery instruction.

Back up replaced files inside this workspace, then copy each upload and two covers
to the existing Desktop/Drive reel folders and verify SHA256. No cleanup.
"""
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import watermark

from watermark_reels import OUT, ROOT, DESKTOP, REELS, sha

DRIVE = Path(r"H:\My Drive\Footage Reels")


def main():
    manifest = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
    expected = {r[0] for r in REELS}
    records = {Path(r["video"]).parent.name: r for r in manifest["reels"]}
    assert set(records) == expected, "All six checked revisions are required"
    assert DRIVE.is_dir(), "Google Drive is unavailable"
    files = []
    for name in expected:
        record = records[name]
        source = Path(record["video"])
        assert source.resolve().is_relative_to(OUT.resolve())
        assert sha(source) == record["sha256"] and record["audio_unchanged"] and record["decode_passed"]
        assert all(record["watermark"][key] == value for key, value in watermark.style().items()), "Watermark style changed"
        assert record["timing"]["start_and_duration_unchanged"], "Verify stream timing before delivery"
        covers = sorted(source.parent.glob("*_cover*.jpg"))
        assert len(covers) == 2
        for target_root in (DESKTOP, DRIVE):
            current = target_root / name / source.name
            assert current.is_file()
            assert sha(current) in (record["audio_source_sha256"], record["sha256"]), f"Delivery changed since preparation: {current}"
        files.extend((name, f) for f in [source, *covers])
    backup = ROOT / "output/WatermarkOriginals" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    receipt = []
    for name, source in files:
        digest = sha(source)
        for label, target_root in (("desktop", DESKTOP), ("drive", DRIVE)):
            target = target_root / name / source.name
            assert target.resolve().is_relative_to(target_root.resolve())
            if target.is_file() and sha(target) == digest:
                continue
            if target.is_file():
                old = backup / label / name / source.name
                old.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, old)
                assert sha(old) == sha(target)
            target.parent.mkdir(parents=True, exist_ok=True)
            pending = target.with_name(target.stem + ".watermark-pending" + target.suffix)
            shutil.copy2(source, pending)
            assert sha(pending) == digest
            pending.replace(target)
            assert sha(target) == digest
        receipt.append(dict(reel=name, file=source.name, sha256=digest))
        print(name, source.name, "Desktop + Drive SHA256 match", flush=True)
    (OUT / "delivery_manifest.json").write_text(json.dumps(dict(backup=str(backup), files=receipt), indent=2) + "\n", encoding="utf-8")
    print("Delivered six watermarked reels and twelve covers. Originals backed up at", backup)


if __name__ == "__main__":
    main()
