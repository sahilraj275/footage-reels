"""Deliver checked current upload under standing automatic delivery authorization."""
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
    if report['hook_exit_code'] != 0:
        approval = read_json(P / 'hook_delivery_authorization.json')
        assert approval.get('approved') is True and approval['video_sha256'] == report['sha256']
        assert approval['hook_output'] == report['hook_output'], 'Current exact hook resolution required'
    for command in ['prepare', 'sync']:
        subprocess.run([sys.executable, str(ROOT / 'engine/deliver_mulaqaat_four_shots.py'), command], cwd=ROOT, check=True)
    selected = {s['sha256'] for s in read_json(P / 'source_library_preservation.json')['files']}
    ApprovedFootageLibrary().record_use(P.name, 'delivery:MulaqaatHoNaHo_NightMemories:2026-12-11', selected)
    subprocess.run([sys.executable, str(ROOT / 'engine/build_library.py')], cwd=ROOT, check=True)
    subprocess.run([sys.executable, str(P / 'verify_and_plan_cleanup.py')], cwd=ROOT, check=True)
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(P / 'recycle_verified.ps1')], cwd=ROOT, check=True)
    print('DELIVERY_LIBRARY_AND_SCOPED_CLEANUP_COMPLETE', flush=True)
