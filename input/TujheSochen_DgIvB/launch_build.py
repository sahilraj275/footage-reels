"""Resume exact approved edit in background, then run encoded technical QA."""
from pathlib import Path
import ctypes, subprocess, sys
P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path[:0] = [str(ROOT / 'engine'), str(P)]
from footage.config import read_json, file_hash, load_profile, write_json
from footage.ranking import sequence_check
from footage.render_handoff import heavy_render_running
from footage.shared_project import render_input_manifest, validate_repository
import authorized_review

if __name__ == '__main__':
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    assert not validate_repository()['errors']
    assert not heavy_render_running(), 'Another heavy render is active'
    authorized_review.install()
    state = read_json(P / 'footage/progress.json')
    plan = read_json(P / 'shot_plan.json')
    rows = [state['shots'][s['id']]['selected'] for s in plan['shots']]
    result = sequence_check(plan, rows, load_profile(), read_json(P / 'footage/sequence_review.json'))
    assert not result['errors'], result['errors']
    binding = read_json(P / 'footage/render.json')
    assert binding['renderer_sha256'] == file_hash(binding['renderer'])
    baseline = read_json(P / 'validation_baseline.json')
    assert baseline['renderer_sha256'] == file_hash(binding['renderer'])
    assert baseline['config_sha256'] == file_hash(P / 'typography_override.json')
    assert baseline['source_authorization_sha256'] == file_hash(P / 'source_authorization.json')
    assert baseline['synchronization_override_sha256'] == file_hash(P / 'synchronization_override.json')
    assert baseline['enhancement_sha256'] == file_hash(P / 'enhancement.json')
    render_input_manifest(P, plan, state, binding)
    if Path(binding['output']).exists():
        print('Existing sole UPLOAD retained; running QA without rendering again.', flush=True)
        subprocess.run([sys.executable, str(ROOT / 'engine/qa_tujhe_sochen.py')], cwd=ROOT, check=True)
        sys.exit(0)
    state['render'].update(status='RUNNING', output=binding['output'])
    write_json(P / 'footage/progress.json', state)
    subprocess.run([sys.executable, binding['renderer'], '--out', binding['output']], cwd=ROOT, check=True)
    state['render']['status'] = 'FINISHED_QA_REQUIRED'
    write_json(P / 'footage/progress.json', state)
    subprocess.run([sys.executable, str(ROOT / 'engine/qa_tujhe_sochen.py')], cwd=ROOT, check=True)
