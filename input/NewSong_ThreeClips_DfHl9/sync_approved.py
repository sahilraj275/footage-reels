"""Deliver the existing exact video after the user's explicit 'sync it'."""
from pathlib import Path
import ctypes, subprocess, sys
P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / 'engine'))
from footage.config import read_json, write_json, file_hash
from footage.approved_library import ApprovedFootageLibrary

if __name__ == '__main__':
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    out = ROOT / 'output' / P.name
    report = read_json(out / 'qa_upload/report.json')
    assert file_hash(report['video']) == report['sha256']
    assert report['technical_status'] == report['manual_status'] == 'PASSED'
    write_json(P / 'hook_delivery_authorization.json', dict(
        version='1.0.0', approved=True, date='2026-12-11',
        user_answer='sync it',
        context='After the finished video and explicit keep/revise request disclosed quiet opening contrast, colour and motion warnings, user requested sync.',
        video_sha256=report['sha256'], hook_output=report['hook_output'],
        scope='Existing exact video only; no global threshold or source/render changes'))
    for command in ['prepare', 'sync']:
        subprocess.run([sys.executable, str(ROOT / 'engine/deliver_dil_ibaadat_three_clips.py'), command], cwd=ROOT, check=True)
    selected = {s['sha256'] for s in read_json(P / 'source_library_preservation.json')['files']}
    ApprovedFootageLibrary().record_use(P.name, 'delivery:DilIbaadat_MujheDhoonde:2026-12-11', selected)
    subprocess.run([sys.executable, str(ROOT / 'engine/build_library.py')], cwd=ROOT, check=True)
    print('DELIVERY_AND_LIBRARY_UPDATE_COMPLETE', flush=True)
