"""Persist verified delivery and library preservation; never implies cloud completion."""
import csv, hashlib, json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'input/DonoJudeTujhsePiya_Final'
OUT=ROOT/'output/DonoJudeTujhsePiya_Final'

def read(p): return json.loads(p.read_text(encoding='utf-8'))
def write(p,v): p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    before=read(OUT/'library_preservation_before.json')
    with (ROOT/'library/catalog.csv').open(encoding='utf-8-sig',newline='') as f:
        catalog={r['file']:r for r in csv.DictReader(f)}
    errors=[]
    for r in before['clips']:
        f=ROOT/'library'/r['file']
        if not f.exists(): errors.append('Missing '+r['file']);continue
        st=f.stat()
        if st.st_size!=r['bytes'] or st.st_mtime_ns!=r['mtime_ns'] or catalog.get(r['file'],{}).get('md5')!=r['md5']:
            errors.append('Changed '+r['file'])
    preservation={'previous_count':before['count'],'current_count':len(catalog),'errors':errors,
                  'status':'PASSED' if not errors else 'FAILED','scope':'All prior paths, sizes, mtimes and catalog MD5 preserved; no deletion.'}
    write(OUT/'library_preservation_after.json',preservation)
    assert not errors,errors
    delivery=read(OUT/'delivery_manifest.json');sync=read(OUT/'drive_sync_verification.json')
    qa={k:read(OUT/('qa_'+k)/'report.json') for k in ['master','upload','small']}
    assert all(q['technical_status']=='PASSED' and q['manual_status']=='PASSED' for q in qa.values())
    assert delivery['upload_visual_status']=='PASSED' and sync['drive_folder_copy']=='VERIFIED'
    assert len(sync['files'])==4 and all(r['sha256_verified'] for r in sync['files'])
    recipe={'status':'DELIVERED_DRIVE_FOLDER_VERIFIED','date':'2026-12-08',
      'authorization':'give me the final video with lyrics on the screen and sync to the drive',
      'project':'DonoJudeTujhsePiya_Final','song':'Tera Mera Hai Pyar Amar - Noor-e-Jahaan verse',
      'audio_duration':27.609932,'full_audio':True,'frames':829,'dimensions':[1080,1920],'fps':30,
      'source_order':['pixabay:370552','pixabay:375838','pexels:15232112','pixabay:153976'],
      'cuts':[0,4.85,9.4,18.58,27.609932],'camera_push':0,
      'style':'Existing moody_cinema seed7; grey Bebas Roman and shaped Urdu Nastaliq; fixed @scenebysahil watermark',
      'lyric_verification':'Prompt-free hi/ur and prompted Urdu windows plus vocal energy; bhala confirmed in original artist official YouTube description https://www.youtube.com/watch?v=OJixIQFF-wA',
      'source_review':'Five context/crop pairs and18 ordered motion tiles inspected per full final source interval; source scores93/88/96/92; actual sequence passed',
      'asset_guard':read(P/'approved_assets.json'),
      'hashes':{str(p.relative_to(ROOT)):sha(p) for p in [P/'song.mp3',P/'lyrics_layout.json',ROOT/'engine/render_donojude.py',P/'footage/render_inputs.json']},
      'qa':qa,'delivery':delivery,'drive_sync':sync,'library_preservation':preservation,
      'lessons':['Use wide real human-filmed travel with open space for readable lyrics; no flower closeups.',
                 'Do not claim all footage was filmed in Kashmir.',
                 'Use background render/copy/hash checks; Drive-folder copy is distinct from cloud completion.'],
      'cleanup':'Not requested; sources, candidates and previous revisions retained.'}
    write(P/'recipe_memory.json',recipe)
    progress=read(P/'footage/progress.json')
    progress['render'].update(status='FINISHED_QA_REQUIRED',qa_status='PASSED',delivery_status='DRIVE_FOLDER_VERIFIED',receipt=str(OUT/'drive_sync_verification.json'))
    write(P/'footage/progress.json',progress)
    upload=next(r for r in delivery['files'] if r['file'].endswith('_UPLOAD.mp4'))
    small=next(r for r in delivery['files'] if r['file'].endswith('_SMALL.mp4'))
    note=(f'\n- 2026-12-08 - DonoJudeTujhsePiya WIDE TRAVEL FINAL DELIVERED. Exact4 approved preview sources370552/375838/Pexels15232112/153976, full27.609932s audio,829frames1080x1920/30, cuts4.85/9.40/18.58. Existing grey Bebas+shaped Urdu lyrics, clear sky placement, no added push. Master/upload/compact complete decode, frames, BT709, complete zero-delay audio and actual encoded phone/motion review PASSED; hook results retained in QA reports. Standard9Mbps two-pass upload {upload["bytes"]}bytes SHA256 {upload["sha256"]}; compact4Mbps full-length {small["bytes"]}bytes SHA256 {small["sha256"]}. Two covers included. All4 Desktop and H:/My Drive/Footage Reels/DonoJudeTujhsePiya_WideTravel copies SHA256 verified, scoped background copy {sync["elapsed_seconds"]}s; cloud upload completion not independently confirmed. Source uses recorded and library refreshed: {before["count"]} previous paths/sizes/mtimes/catalog MD5 unchanged, {len(catalog)} total. Exact approval, hashes, lyrics alignment, source/sequence review, encoded QA and sync receipts retained in final project recipe_memory.json. No UI or cleanup; all rejected/source revisions preserved.\n')
    for name in ['PROJECT_HISTORY.md','IMPLEMENTATION_STATUS.md']:
        f=ROOT/'docs'/name
        with f.open('a',encoding='utf-8') as h:h.write(note)
    print(json.dumps({'library':preservation,'delivery_files':delivery['files'],'drive_seconds':sync['elapsed_seconds']},indent=2))

if __name__=='__main__':main()
