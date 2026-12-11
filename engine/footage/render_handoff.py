"""Gate and launch an EXISTING renderer without changing any of its code/settings."""
import ast
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

from .config import ROOT,file_hash,fingerprint,read_json,write_json
from .locking import file_lock
from .source_mix import validate_source_mix
from .ranking import sequence_check
from .shared_project import cli_configurations,ensure_snapshot,read_snapshot,validate_renderer_parameters,runtime_versions,render_input_manifest,validate_repository,validate_pipeline_configuration,configuration


def path_literal(node,project):
    if isinstance(node,ast.Constant) and isinstance(node.value,str):return node.value
    if isinstance(node,ast.Name) and node.id=='ROOT':return str(ROOT)
    if isinstance(node,ast.BinOp) and isinstance(node.op,ast.Div):return str(Path(path_literal(node.left,project))/path_literal(node.right,project))
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='join':
        return os.path.join(*(path_literal(n,project) for n in node.args))
    raise ValueError('Renderer P must be a static path rooted in this project')


def inspect_renderer(project,plan,renderer):
    project=Path(project).resolve();renderer=Path(renderer).resolve()
    if not renderer.is_relative_to(ROOT/'engine') or renderer.suffix!='.py':raise ValueError('Bind an existing renderer under engine/')
    tree=ast.parse(renderer.read_text(encoding='utf-8-sig'));assignments={}
    for node in tree.body:
        if isinstance(node,ast.Assign):
            for target in node.targets:
                if isinstance(target,ast.Name):assignments[target.id]=node.value
    if 'SHOTS' not in assignments or 'P' not in assignments:raise ValueError('Renderer needs its established static SHOTS and P contract')
    if any('CROP' in name.upper() for name in assignments):
        raise ValueError('Declared custom crop maps need an explicit reviewed renderer adapter')
    if Path(path_literal(assignments['P'],project)).resolve()!=project:raise ValueError('Renderer belongs to a different song/project')
    try:shots=ast.literal_eval(assignments['SHOTS'])
    except (ValueError,TypeError):raise ValueError('Dynamic SHOTS need an explicit adapter; renderer was not changed') from None
    if len(shots)!=len(plan['shots']):raise ValueError('Renderer shot count differs from the existing plan')
    for planned,spec in zip(plan['shots'],shots):
        if len(spec)!=6 or abs(float(spec[0])-planned['start'])>.001:raise ValueError('Renderer SHOTS timeline/tuple contract differs from plan')
        if Path(spec[1]).name!=spec[1]:raise ValueError('Renderer clip names must be plain filenames')
    return renderer,[list(spec) for spec in shots]


def bind_renderer(project,plan,renderer):
    check=validate_repository()
    if check['errors']:raise ValueError('Shared generation contract failed: '+'; '.join(check['errors']))
    project=Path(project).resolve();renderer,shots=inspect_renderer(project,plan,renderer)
    if not (project/'song.mp3').exists():raise ValueError('Existing user song.mp3 is required before binding a renderer')
    contract=dict(renderer=str(renderer),renderer_sha256=file_hash(renderer),plan_fingerprint=fingerprint(plan),
        project=str(project),audio_sha256=file_hash(project/'song.mp3'),shots=shots,
        output=str(ROOT/'output'/project.name/(project.name+'_render.mp4')))
    profile,providers=cli_configurations(project);snapshot=ensure_snapshot(project,profile,providers)
    generation=read_snapshot(project)[1]['generation']
    if generation.get('output_policy',{}).get('mode')=='upload_only':
        contract['output']=str(ROOT/'output'/project.name/(project.name+'_UPLOAD.mp4'))
    contract['shared']=dict(configuration_snapshot_id=snapshot['snapshot_id'],configuration_version=snapshot['configuration_version'],
        parameters=validate_renderer_parameters(renderer,generation,enforce_output_policy=True),runtime=runtime_versions())
    write_json(project/'footage/render.json',contract)
    return contract


def source_options(contract,index,info):
    spec=contract['shots'][index];w,h=info['width'],info['height']
    cw=min(w,round(h*9/16));ch=min(h,round(cw*16/9));x=int(min(max(spec[4]*w-cw/2,0),w-cw))
    return dict(in_point=spec[2],speed=spec[3],crop=[x/w,0,(x+cw)/w,ch/h])


def heavy_render_running():
    if os.name!='nt':return False
    query='Get-CimInstance Win32_Process -Filter "name=\'python.exe\' or name=\'ffmpeg.exe\'" | Select-Object ProcessId,Name,CommandLine | ConvertTo-Json -Compress'
    result=subprocess.run(['powershell','-NoProfile','-Command',query],capture_output=True,text=True,creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:raise ValueError('Could not check for an existing heavy render')
    import json,re
    processes=json.loads(result.stdout or '[]');processes=[processes] if isinstance(processes,dict) else processes
    return any(p['Name'].lower()=='ffmpeg.exe' or re.search(r'(?:^|[\\/])render_[^\s\"]+\.py',p.get('CommandLine') or '') for p in processes)


def renderer_process_running(pid,renderer):
    if os.name=='nt':
        import json
        result=subprocess.run(['powershell','-NoProfile','-Command',
            f'Get-CimInstance Win32_Process -Filter "ProcessId={int(pid)}" | Select-Object CommandLine | ConvertTo-Json -Compress'],
            capture_output=True,text=True,creationflags=subprocess.CREATE_NO_WINDOW)
        if result.returncode:raise ValueError('Cannot inspect the background renderer process')
        process=json.loads(result.stdout or 'null')
        return bool(process and str(renderer).lower() in (process.get('CommandLine') or '').lower())
    try:os.kill(pid,0);return True
    except ProcessLookupError:return False


class RenderHandoff:
    def __init__(self,launcher=None,busy_check=None,process_check=None):
        self.launcher=launcher or self.launch;self.busy_check=busy_check or heavy_render_running
        self.process_check=process_check or renderer_process_running

    def launch(self,command,log):
        Path(log).parent.mkdir(parents=True,exist_ok=True)
        with Path(log).open('ab') as output:
            process=subprocess.Popen(command,cwd=ROOT,stdout=output,stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
        return process.pid

    def continue_if_ready(self,project,plan,state,profile):
        validate_pipeline_configuration(profile,configuration('providers'))
        frozen=read_snapshot(project)
        validate_source_mix(plan,state,frozen[1]['project'] if frozen else {})
        project=Path(project);render=state.setdefault('render',dict(status='NOT_STARTED'))
        if any(s['status']!='APPROVED' for s in state['shots'].values()):
            render.update(status='BLOCKED_MISSING_APPROVALS');return render
        rows=[state['shots'][s['id']]['selected'] for s in plan['shots']]
        review_path=project/'footage/sequence_review.json'
        sequence=sequence_check(plan,rows,profile,read_json(review_path) if review_path.exists() else None)
        write_json(project/'footage/reports/sequence.json',sequence)
        if sequence['status']!='ready_for_user_clip_approval':
            render.update(status='AWAITING_SEQUENCE_REVIEW');return render
        contract_path=project/'footage/render.json'
        if not contract_path.exists():render.update(status='AWAITING_EXISTING_RENDERER_CONFIGURATION');return render
        contract=read_json(contract_path)
        renderer,actual_shots=inspect_renderer(project,plan,contract['renderer'])
        if actual_shots!=contract['shots']:raise ValueError('Renderer SHOTS differ from cached handoff contract')
        if not Path(contract['output']).resolve().is_relative_to(ROOT/'output'/project.name):
            raise ValueError('Render output must remain in the project output folder')
        if (contract['plan_fingerprint']!=fingerprint(plan) or contract['renderer_sha256']!=file_hash(contract['renderer'])
                or contract['audio_sha256']!=file_hash(project/'song.mp3')):
            raise ValueError('Renderer, audio or plan changed after renderer binding')
        # Additive shared metadata must not invalidate an already-running legacy job.
        selection_id=fingerprint(dict(sequence_id=sequence['sequence_id'],contract={k:v for k,v in contract.items() if k!='shared'}))
        if render.get('selection_id')==selection_id:
            if render.get('status')=='RUNNING':
                if self.process_check(render['pid'],contract['renderer']):return render
                render['status']='FINISHED_QA_REQUIRED' if Path(render['output']).exists() else 'FAILED_RENDER'
                return render
            if render.get('status') in ('FINISHED_QA_REQUIRED','FAILED_RENDER'):return render
        for index,(shot,row) in enumerate(zip(plan['shots'],rows)):
            options=source_options(contract,index,row['evidence']['source_info']);evidence=row['evidence']
            if abs(options['in_point']-evidence['in_point'])>.001 or abs(options['speed']-evidence['speed'])>.001 or any(abs(a-b)>.002 for a,b in zip(options['crop'],evidence['crop'])):
                raise ValueError('Reviewed interval/crop differs from existing renderer: '+shot['id'])
        inputs=render_input_manifest(project,plan,state,contract)
        check=validate_repository()
        if check['errors']:raise ValueError('Shared generation contract failed: '+'; '.join(check['errors']))
        if 'shared' not in contract:
            contract['shared']=dict(configuration_snapshot_id=inputs['configuration_snapshot_id'],configuration_version=inputs['configuration_version'],
                parameters=inputs['parameters'],runtime=inputs['runtime'],legacy_binding_adopted=True)
            write_json(contract_path,contract)
        render['render_inputs_id']=inputs['render_inputs_id']
        with file_lock(ROOT/'.cache/footage/render-launch.lock'):
            if self.busy_check():render.update(status='WAITING_FOR_OTHER_RENDER');return render
            for spec,row in zip(contract['shots'],rows):
                target=project/'picks'/spec[1];target.parent.mkdir(parents=True,exist_ok=True)
                if target.exists() and file_hash(target)!=row['evidence']['clip_sha256']:
                    old_hash=file_hash(target);backup=project/'footage/picks_backups'/(target.stem+'_'+old_hash[:12]+target.suffix)
                    backup.parent.mkdir(parents=True,exist_ok=True)
                    if not backup.exists():shutil.copy2(target,backup)
                    if file_hash(backup)!=old_hash:raise ValueError('Pick backup hash mismatch')
                    temporary=target.with_suffix('.approved.tmp');shutil.copy2(row['candidate']['path'],temporary)
                    temporary.replace(target) # replacing the link never mutates a hard-linked library original
                if not target.exists():shutil.copy2(row['candidate']['path'],target)
                if file_hash(target)!=row['evidence']['clip_sha256']:raise ValueError('Staged pick hash mismatch')
            output=Path(contract['output']);output.parent.mkdir(parents=True,exist_ok=True)
            if output.exists():
                output=output.with_name(output.stem+'_'+selection_id[:10]+output.suffix)
                if output.exists():raise ValueError('A render for this selection already exists; inspect it before retrying')
            render.update(status='STARTING',selection_id=selection_id,output=str(output))
            write_json(project/'footage/progress.json',state)
            render['pid']=self.launcher([sys.executable,contract['renderer'],'--out',str(output)],project/'footage/reports/render.log')
            render['status']='RUNNING'
            write_json(project/'footage/progress.json',state)
        return render
