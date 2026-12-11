import csv,hashlib,json,re,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
sys.path.insert(0,str(ROOT/'engine'))
from footage.planning import build_plan
from footage.config import load_profile,write_json
selected=json.loads((P/'selected_sources.json').read_text(encoding='utf-8'))
cuts=[0,3.92,7.3,17.8,35.783356];ins=[.2,.2,.2,.3]
lyrics=['Shor mein khamoshi hai','Thodi si behoshi hai','Tum se hi, tum se hi','Instrumental continuation; hold Tum Se Hi title, no invented sung words']
shots=[];credits={};manual=P/'footage/manual';manual.mkdir(parents=True,exist_ok=True)
for i,s in enumerate(selected):
    dst=manual/s['file']
    if not dst.exists():shutil.copy2(P/'picks'/s['file'],dst)
    assert hashlib.sha256(dst.read_bytes()).hexdigest()==s['sha256']
    shots.append(dict(id=s['shot_id'],start=cuts[i],end=cuts[i+1],lyrics=lyrics[i],emotional_intent='Romantic absorption and quiet everyday memories',scene=s['what'],lighting='Practical night lights or natural hazy sunset',palette='Muted natural warm night and dusk tones',perspective='Ordinary street passenger or ground-level waterfront observer',movement='Genuine restrained camera and environmental movement',lyric_region=[.12,.18 if i>=2 else .37,.88,.43 if i>=2 else .65],search_queries=['india night street trees','kolkata street string lights','mumbai sea shore sunset'],source_preference=s['source_preference']))
    credits[s['file']]=dict(source=s['source_url'],author=s['creator'],licence='Pexels License',query=s['what'],tags='India; clip-page country evidence in shotlist.json')
with (manual/'sources.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['shot_id','filename','source_url','creator']);w.writeheader();w.writerows(dict(shot_id=s['shot_id'],filename=s['file'],source_url=s['source_url'],creator=s['creator']) for s in selected)
brief=dict(title='Tum Se Hi',duration=cuts[-1],previous_reel='JabChaliSardHawa',analysis=dict(meaning='The beloved brings quiet within noise and a feeling of romantic absorption.',lyrical_context='Hindi/Urdu medium ASR agrees on Shor mein khamoshi hai, Thodi si behoshi hai, Tum se hi through11.38s. VAD tail review in Hindi/English finds no reliable speech11.2-end; incoherent prior tail hallucination rejected. Recording performer/version unverified.',emotional_progression='Ordinary city movement, sparkling night lights, quiet sea, lingering warm shore.',musical_intensity='Sung opening through11.38s followed by extended music; full35.783356s retained without invented tail lyrics.',nostalgia='Personal street and shore viewpoints recall an evening with someone.',romantic_melancholic_atmosphere='Tender, absorbed and gently wistful.',story='A busy evening settles into a quiet waterfront memory.'),shots=shots)
write_json(P/'visual_brief.json',brief);write_json(P/'shot_plan.json',build_plan(brief,load_profile()));write_json(P/'credits.json',credits)
lines=[(0,'شور میں خاموشی ہے',[('SHOR',0),('MEIN',1.0),('KHAMOSHI',1.68),('HAI',2.98)]),(3.92,'تھوڑی سی بے ہوشی ہے',[('THODI',3.92),('SI',4.88),('BEHOSHI',5.28),('HAI',6.72)]),(7.3,'تم سے ہی',[('TUM',7.3),('SE',7.74),('HI',8.52),('TUM',9.06),('SE',9.48),('HI',10.4)]),(11.38,'تم سے ہی',[('TUM SE HI',11.38)]),(17.8,'تم سے ہی',[('TUM SE HI',17.8)])]
groups=[]
for i,(start,ur,words) in enumerate(lines):
    end=lines[i+1][0] if i+1<len(lines) else None
    cy=.46 if start<3.92 else (.655 if start<7.3 else .18)
    cx=.42 if 3.92<=start<7.3 else .5
    els=[dict(kind='urp',text=ur,cx=cx,cy=cy,size=92,on=start,end=None,force='white')]
    for j,(word,on) in enumerate(words):els.append(dict(kind='en',text=word,cx=cx,cy=cy+.025,size=210,on=on,end=words[j+1][1] if j+1<len(words) else None,force='red'))
    groups.append([start,end,els])
write_json(P/'lyrics_layout.json',groups)
(P/'verified_lyrics.txt').write_text('Offline Hindi/Urdu ASR reconciled with published Tum Se Hi lyric. Shor, Thodi spellings corrected. Opening onsets agree between languages; no reliable sung words after11.38s. Tail VAD hi/en empty, initial30s ASR hallucination rejected. Preserve full audio; hold only existing Tum Se Hi phrase during music. Recording singer/version UNVERIFIED.\n'+'\n'.join(f'{x[0]:.2f} {x[1]}' for x in lines)+'\n',encoding='utf-8')
override=json.loads((ROOT/'input/JabChaliSardHawa/typography_override.json').read_text(encoding='utf-8'));override.update(scope='This Tum Se Hi reel',authorization='User2026-12-09: make final video with earlier red typography');write_json(P/'typography_override.json',override)
files=['song.mp3','lyrics_layout.json','verified_lyrics.txt','typography_override.json']+['picks/'+s['file'] for s in selected]
write_json(P/'approved_assets.json',dict(authorization='User requested final with previous red typography; source/sequence QA still required.',files={f:hashlib.sha256((P/f).read_bytes()).hexdigest() for f in files},visual_qa='PENDING'))
renderer=(ROOT/'engine/render_jab_chali_sard_hawa.py').read_text(encoding='utf-8').replace('JabChaliSardHawa','TumSeHi_Dgpj')
renderer=re.sub(r'SHOTS = \[.*?\]\nPUSH','SHOTS = '+repr([(cuts[i],s['file'],ins[i],1.,.5,[1.,1.,1.7,1.7][i]) for i,s in enumerate(selected)])+'\nPUSH',renderer,flags=re.S)
# Preserve the accepted compositor exactly; adapt only the encoding stage for the
# user's direct upload-only policy. Each pass regenerates the same seeded frames.
start=renderer.index('    rng = np.random.default_rng(7)',renderer.index('def main():'))
end=renderer.index('\n\nif __name__',start)
old=renderer[start:end]
loop=old[old.index('    n = 0'):old.index('    if enc:\n        enc.stdin.close()')]
replacement='''    want = sorted({min(N - 1, int(round(float(s) * FPS))) for s in a.stills.split(",") if s})
    for pass_number in ([0] if want else [1, 2]):
        rng = np.random.default_rng(7)
        for element in S:
            element.pop("rgb", None); element.pop("a", None)
        enc = None
        if not want:
            command = ["ffmpeg", "-v", "error", "-y", "-threads", "2", "-filter_threads", "1",
                "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", AUDIO,
                "-map", "0:v:0", "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
                "-c:v", "libx264", "-preset", "slow", "-tune", "film", "-profile:v", "high", "-level", "4.2",
                "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0",
                "-b:v", "9M", "-maxrate", "12M", "-bufsize", "18M", "-g", "60", "-threads:v", "2", "-frames:v", str(N)]
            if pass_number == 1:
                command += ["-an", "-pass", "1", "-passlogfile", os.path.join(OUT, "upload_2pass"), "-f", "null", "-"]
            else:
                command += ["-map", "1:a:0", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-pass", "2",
                    "-passlogfile", os.path.join(OUT, "upload_2pass"), "-movflags", "+faststart", a.out]
            print(f"Direct upload pass {pass_number}/2", flush=True)
            enc = subprocess.Popen(command, stdin=subprocess.PIPE)
'''
replacement+='\n'.join('    '+line for line in loop.rstrip().splitlines())+'\n'
replacement+='''        if enc:
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError("upload encoder failed")
    if not want:
        print("->", a.out, "frames", N, flush=True)
'''
renderer=renderer[:start]+replacement+renderer[end:]
renderer=renderer.replace('TumSeHi_Dgpj_render.mp4','TumSeHi_Dgpj_UPLOAD.mp4')
renderer='''"""Tum Se Hi: approved previous red/white compositor, direct two-pass upload only.
Composition copied from render_jab_chali_sard_hawa; new song/shot/lyric inputs.
No separate video master or intermediate. Each pass resets seed7 and text caches.
"""\n'''+renderer[renderer.index('import argparse'):]
(ROOT/'engine/render_tum_se_hi.py').write_text(renderer,encoding='utf-8')
print('Prepared plan, exact source copies, lyrics and direct upload-only renderer.')
