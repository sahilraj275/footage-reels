"""Shared configuration, immutable project snapshots and deterministic render inputs."""
import ast
import importlib.metadata
import platform
import subprocess
import sys
from pathlib import Path

from .config import ROOT,file_hash,fingerprint,read_json,write_json
from .locking import file_lock

PROJECT_CONFIG=ROOT/'config/PROJECT.json'


def project_configuration():
    return read_json(PROJECT_CONFIG)


def configuration(name):
    return read_json(ROOT/project_configuration()['configurations'][name]['path'])


def reference_path(profile=None):
    registry=configuration('references')
    item=next((r for r in registry['references'] if r['id']==registry['primary']),None)
    if item is None:raise ValueError('Shared reference registry has no approved primary entry')
    path=ROOT/item['path']
    if file_hash(path)!=item['sha256'] or (profile and profile['reference']['sha256']!=item['sha256']):
        raise ValueError('Shared reference differs from the approved reference hash')
    return path


def rank_key(score,candidate_id):
    if project_configuration()['selection']['rank_order']!=['score_descending','candidate_id_ascending']:
        raise ValueError('Unsupported shared tie-breaking policy')
    return -score,candidate_id


def manual_filename(number,policy=None):
    return (policy or project_configuration())['manual_fallback']['filename_pattern'].format(number=number)


def validate_repository():
    project=project_configuration();errors=[]
    if (ROOT/'CLAUDE.md').read_text(encoding='utf-8-sig').strip()!=project['claude_import']:
        errors.append('CLAUDE.md must contain only @AGENTS.md')
    for path in [project['canonical_instructions'],*project['documents'].values()]:
        if not (ROOT/path).is_file():errors.append('missing_shared_document:'+path)
    for path in ('AGENTS.md','CLAUDE.md'):
        if (ROOT/path).read_bytes().startswith(b'\xef\xbb\xbf'):errors.append('instruction_BOM:'+path)
    visual,providers,generation=configuration('visual'),configuration('providers'),configuration('generation')
    expected=providers['provider_order']
    if providers['provider_order']!=expected or visual['source_order']!=['library',*expected,project['selection']['manual_provider']]:
        errors.append('shared_provider_priority_mismatch')
    baseline=read_json(ROOT/generation['execution']['protected_artifacts'])
    for name,value in [('project',project),('visual',visual),('generation',generation)]:
        if fingerprint(value)!=baseline['configuration_fingerprints'][name]:errors.append('unrecorded_configuration_change:'+name)
    for name,digest in baseline['files'].items():
        path=Path(name) if Path(name).is_absolute() else ROOT/name
        if not path.exists() or file_hash(path)!=digest:errors.append('protected_generation_artifact_changed:'+name)
    try:reference_path(visual)
    except (OSError,ValueError,KeyError):errors.append('approved_reference_missing_or_changed')
    registry=configuration('references')
    for item in registry['references']:
        for name in [item['path'],*item.get('legacy_aliases',[])]:
            path=ROOT/name
            if (name==item['path'] or path.exists()) and (not path.exists() or file_hash(path)!=item['sha256']):
                errors.append('reference_hash_mismatch:'+name)
        for asset in item.get('supporting_assets',[]):
            path=ROOT/asset['path']
            if not path.exists() or file_hash(path)!=asset['sha256']:errors.append('reference_support_asset_changed:'+asset['path'])
    if fingerprint(registry)!=baseline['configuration_fingerprints']['references']:errors.append('unrecorded_reference_registry_change')
    return dict(status='passed' if not errors else 'failed',errors=errors,configuration_version=project['configuration_version'],
                protected_artifacts=len(baseline['files']),primary_reference=str(reference_path()) if not any('reference' in e for e in errors) else None)


def validate_pipeline_configuration(profile,providers):
    if fingerprint(profile)!=fingerprint(configuration('visual')):
        raise ValueError('Use the shared approved visual profile; record approved changes in configuration/docs first')
    if providers['provider_order']!=configuration('providers')['provider_order']:
        raise ValueError('Provider priority differs from the shared project configuration')


def snapshot_path(project):
    return Path(project)/project_configuration()['persistence']['configuration_snapshot']


def read_snapshot(project):
    path=snapshot_path(project)
    if not path.exists():return None
    manifest=read_json(path);values={}
    for name,record in manifest['configurations'].items():
        target=(path.parent/record['file']).resolve()
        if not target.is_relative_to(path.parent.resolve()):raise ValueError('Snapshot path escapes the project configuration directory')
        value=read_json(target)
        if fingerprint(value)!=record['fingerprint']:raise ValueError('Saved configuration snapshot changed: '+name)
        values[name]=value
    identity=fingerprint({k:v for k,v in manifest.items() if k!='snapshot_id'})
    if identity!=manifest['snapshot_id']:raise ValueError('Configuration snapshot manifest changed')
    return manifest,values


def ensure_snapshot(project,profile,providers):
    def reject_credentials(value):
        if isinstance(value,dict):
            for name,item in value.items():
                if name.lower() in ('key','api_key','pixabay_key','pixabay_api_key','coverr_api_key','authorization','x-api-key','token','access_token'):
                    raise ValueError('Credentials belong in environment variables, never frozen project configuration')
                reject_credentials(item)
        elif isinstance(value,list):
            for item in value:reject_credentials(item)
    reject_credentials(providers)
    path=snapshot_path(project)
    with file_lock(path.parent/'configuration.lock'):
        existing=read_snapshot(project)
        if existing:
            manifest,values=existing
            if fingerprint(values['visual'])!=fingerprint(profile) or fingerprint(values['providers'])!=fingerprint(providers):
                raise ValueError('Saved project uses frozen configurations; do not replace them or restart approved footage')
            return manifest
        shared=project_configuration();values=dict(project=shared,visual=profile,providers=providers,generation=configuration('generation'),references=configuration('references'))
        manifest=dict(schema_version=1,configuration_version=shared['configuration_version'],configurations={})
        for name,value in values.items():
            filename=name+'.json';write_json(path.parent/filename,value)
            version=shared['configuration_version'] if name=='project' else shared['configurations'][name]['version']
            manifest['configurations'][name]=dict(file=filename,version=version,fingerprint=fingerprint(value))
        manifest['snapshot_id']=fingerprint(manifest);write_json(path,manifest)
        return manifest


def cli_configurations(project,profile_path=None,providers_path=None):
    from .config import load_profile
    from .providers.base import settings
    existing=read_snapshot(project)
    if existing:
        _,values=existing
        profile=load_profile(profile_path) if profile_path else values['visual']
        providers=settings(providers_path) if providers_path else values['providers']
        if fingerprint(profile)!=fingerprint(values['visual']) or fingerprint(providers)!=fingerprint(values['providers']):
            raise ValueError('Explicit overrides differ from this saved project; an approved configuration migration is required')
    else:profile,providers=load_profile(profile_path),settings(providers_path)
    validate_pipeline_configuration(profile,providers)
    return profile,providers


def renderer_parameters(path):
    """Read constants/encoding arguments; never import the renderer."""
    tree=ast.parse(Path(path).read_text(encoding='utf-8-sig'));constants={};flags={};look=None;seeds=[]
    for node in tree.body:
        if isinstance(node,ast.Assign):
            try:value=ast.literal_eval(node.value)
            except (ValueError,TypeError):continue
            for target in node.targets:
                if isinstance(target,ast.Name):constants[target.id]=value
                elif isinstance(target,ast.Tuple) and isinstance(value,(tuple,list)):
                    for name,item in zip(target.elts,value):
                        if isinstance(name,ast.Name):constants[name.id]=item
    for node in ast.walk(tree):
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute):
            if node.func.attr=='default_rng' and node.args and isinstance(node.args[0],ast.Constant):seeds.append(node.args[0].value)
            if node.func.attr=='add_argument' and any(isinstance(a,ast.Constant) and a.value=='--look' for a in node.args):
                look=next((k.value.value for k in node.keywords if k.arg=='default' and isinstance(k.value,ast.Constant)),None)
        if isinstance(node,ast.List):
            for first,second in zip(node.elts,node.elts[1:]):
                if isinstance(first,ast.Constant) and isinstance(first.value,str) and first.value.startswith('-') and isinstance(second,ast.Constant):
                    flags.setdefault(first.value,[]).append(str(second.value))
    return dict(width=constants.get('W'),height=constants.get('H'),fps=constants.get('FPS'),look=look,seeds=seeds,flags=flags,
                saved_effects={k:constants[k] for k in ('PUSH','SAT','LOOP_OUT','LOOP_IN') if k in constants})


def validate_renderer_parameters(path,generation,enforce_output_policy=False):
    actual=renderer_parameters(path);frame=generation['frame'];master=dict(generation['master']);audio=generation['audio']
    resolved=Path(path).resolve()
    if resolved.is_relative_to(ROOT):
        master.update(generation.get('renderer_overrides',{}).get(resolved.relative_to(ROOT).as_posix(),{}).get('master',{}))
    if [actual['width'],actual['height'],actual['fps']]!=[frame['width'],frame['height'],frame['fps']]:raise ValueError('Renderer dimensions/FPS differ from shared video settings')
    if actual['look']!=generation['grading']['look'] or not actual['seeds'] or any(s!=generation['random_seed'] for s in actual['seeds']):
        raise ValueError('Renderer grade/random seed differs from shared video settings')
    upload_only=enforce_output_policy and generation.get('output_policy',{}).get('mode')=='upload_only'
    if upload_only:
        delivery=generation['delivery']
        required={'-c:v':delivery['video_codec'],'-b:v':delivery['bitrate'],'-maxrate':delivery['maxrate'],
                  '-bufsize':delivery['bufsize'],'-g':delivery['gop'],'-preset':delivery['preset'],
                  '-tune':delivery['tune'],'-profile:v':delivery['profile'],'-level':delivery['level'],
                  '-pix_fmt':master['pixel_format'],'-colorspace':master['colorspace'],
                  '-color_primaries':'bt709','-color_trc':'bt709',
                  '-c:a':audio['master_codec'],'-b:a':audio['master_bitrate']}
        if '-crf' in actual['flags'] or not {'1','2'}.issubset(actual['flags'].get('-pass',[])):
            raise ValueError('Future reels require direct two-pass UPLOAD export; separate CRF master rendering is disabled')
    else:
        required={'-c:v':master['video_codec'],'-crf':master['crf'],'-preset':master['preset'],'-pix_fmt':master['pixel_format'],
                  '-colorspace':master['colorspace'],'-c:a':audio['master_codec'],'-b:a':audio['master_bitrate']}
    for flag,value in required.items():
        if str(value) not in actual['flags'].get(flag,[]):raise ValueError('Renderer export setting differs from shared configuration: '+flag)
    faststart=any('faststart' in value for value in actual['flags'].get('-movflags',[]))
    if faststart!=(True if upload_only else master['faststart']):raise ValueError('Renderer faststart differs from its saved/shared policy')
    return actual


def runtime_versions():
    result=dict(python=platform.python_version(),platform=platform.platform(),packages={})
    for name in ('numpy','Pillow','opencv-python','opencv-python-headless','faster-whisper'):
        try:result['packages'][name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:result['packages'][name]=None
    for name in ('ffmpeg','ffprobe'):
        process=subprocess.run([name,'-version'],capture_output=True,text=True,timeout=15)
        if process.returncode:raise ValueError('Cannot record rendering runtime: '+name)
        result[name]=process.stdout.splitlines()[0]
    generation=configuration('generation')
    result['fonts']={name:file_hash(ROOT/name) for name in (generation['typography']['roman_font'],generation['typography']['urdu_font'])}
    watermark_font=Path(generation['watermark']['font']);result['fonts'][str(watermark_font)]=file_hash(watermark_font)
    # Inspect the existing shaper's browser choices without launching/importing it.
    tree=ast.parse((ROOT/generation['typography']['urdu_shaper']).read_text(encoding='utf-8'))
    choices=next((ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
        and any(isinstance(t,ast.Name) and t.id=='BROWSERS' for t in n.targets)),[])
    browser=next((Path(p) for p in choices if Path(p).exists()),None)
    if browser:
        import re
        versions=sorted(p.name for p in browser.parent.iterdir() if p.is_dir() and re.fullmatch(r'\d+(?:\.\d+){3}',p.name))
        result['text_browser']=dict(path=str(browser),binary_sha256=file_hash(browser),installed_version_directories=versions)
    else:result['text_browser']=None
    return result


def audio_duration(path):
    result=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)],capture_output=True,text=True,timeout=30)
    if result.returncode:raise ValueError('Cannot probe the unchanged user audio')
    return float(result.stdout.strip())


def render_input_manifest(project,plan,state,contract):
    snapshot=read_snapshot(project)
    if not snapshot:raise ValueError('Freeze project configurations before final rendering')
    manifest,values=snapshot;generation=values['generation']
    parameters=validate_renderer_parameters(contract['renderer'],generation,enforce_output_policy=True)
    runtime=runtime_versions()
    shared=contract.get('shared',{})
    if shared.get('runtime') and shared['runtime']!=runtime:raise ValueError('Rendering runtime/fonts changed; revalidate before rendering the saved project')
    if shared.get('configuration_snapshot_id') and shared['configuration_snapshot_id']!=manifest['snapshot_id']:
        raise ValueError('Renderer binding belongs to a different configuration snapshot')
    duration=audio_duration(Path(project)/'song.mp3')
    if abs(duration-plan['duration'])>.001:raise ValueError('Saved plan duration differs from full user audio; do not trim or regenerate it silently')
    shots=[]
    for shot in plan['shots']:
        selected=state['shots'][shot['id']]['selected'];evidence=selected['evidence']
        shots.append(dict(id=shot['id'],start=shot['start'],end=shot['end'],candidate_id=selected['candidate_id'],
            source_id=selected['source_id'],source_path=selected['candidate']['path'],source_sha256=evidence['clip_sha256'],
            in_point=evidence['in_point'],source_end=evidence['in_point']+shot['required_duration']*evidence['speed'],
            speed=evidence['speed'],crop=evidence['crop'],evidence_id=evidence['evidence_id'],score=selected['score']))
    payload=dict(schema_version=1,configuration_snapshot_id=manifest['snapshot_id'],configuration_version=manifest['configuration_version'],
        plan_fingerprint=fingerprint(plan),renderer=contract['renderer'],renderer_sha256=contract['renderer_sha256'],
        audio_sha256=contract['audio_sha256'],audio_duration_seconds=duration,frame_count=__import__('math').ceil(duration*generation['frame']['fps']),
        frame=generation['frame'],random_seed=generation['random_seed'],parameters=parameters,runtime=runtime,shots=shots)
    payload['render_inputs_id']=fingerprint(payload)
    write_json(Path(project)/project_configuration()['persistence']['render_input_manifest'],payload)
    return payload
