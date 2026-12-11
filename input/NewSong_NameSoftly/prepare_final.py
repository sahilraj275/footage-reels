"""Resume the selected three-shot proposal; preserve originals and shared style."""
from pathlib import Path
import json, hashlib, shutil, sys, math

P=Path(__file__).resolve().parent
ROOT=P.parents[1]
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import load_profile,write_json,file_hash
from footage.planning import build_plan

def E(kind,text,cx,cy,size,on,end=None,**kw):
    return dict(kind=kind,text=text,cx=cx,cy=cy,size=size,on=on,end=end,**kw)

def pair(start,end,a,au,b=None,bu=None,second=None,hook=False):
    es=[]
    if hook:
        es += [E('urp','تو میرا نام لے ایسے کہ',.50,.132,88,0),
               E('urp','پھر سے پیار ہو جائے',.50,.196,88,0)]
    es += [E('en',a,.58,.315,230,start),E('ur',au,.35,.365,140,start)]
    if b:
        es += [E('en',b,.42,.465,240,second),E('ur',bu,.66,.515,145,second)]
    return [start,end,es]

def phrase(start,end,text,words,cy=.265):
    es=[E('urp',text,.5,cy,96,start)]
    for i,(word,on) in enumerate(words):
        es.append(E('en',word,.5,cy+.025,250,on,words[i+1][1] if i+1<len(words) else None))
    return [start,end,es]

def main():
    archive=P/'archive/before_final_authorization_20261208'
    archive.mkdir(parents=True,exist_ok=True)
    for name in ['visual_brief.json','pitch.txt','portrait_shortlist.json','hook_comparison.json']:
        if not (archive/name).exists():shutil.copy2(P/name,archive/name)
    brief=json.loads((P/'visual_brief.json').read_text(encoding='utf-8'))
    brief['status']='FINAL_AUTHORIZED_2026_12_08'
    brief['render_authorized_in_this_update']=True
    brief['analysis'].update(
        lyrical_context='Dual medium Hindi/Urdu transcripts agree on all three sung lines. Recording singer/version remains unverified. No new ASR needed on resume.',
        nostalgia='A familiar coastal evening and footprints on the shore, a place worth revisiting.',
        romantic_melancholic_atmosphere='Tender invitation addressed to a beloved; warmth and renewed affection, not heartbreak.',
        musical_intensity='Gentle sung phrases. Existing dual-language word timings refined against 300-3000Hz energy; cuts at sustained vocal rises6.12 and11.98. No independent direct-listening claim.',
        timing_status='Final cuts6.12/11.98 from Urdu segmentation plus measured dip/rise. Frame quantization occurs atceil(t*30).')
    for i,(s,e) in enumerate([(0,6.12),(6.12,11.98),(11.98,brief['duration'])]):
        shot=brief['shots'][i];shot.update(start=s,end=e,approval='Explicit user final request; actual final-interval source and lyric/sequence review required')
        shot['lyric_region']=[.08,.10,.92,.62] if i<2 else [.08,.14,.92,.55]
    write_json(P/'visual_brief.json',brief)
    assert not (P/'footage/progress.json').exists(),'Never reset a frozen plan'
    write_json(P/'shot_plan.json',build_plan(brief,load_profile()))
    groups=[pair(0,1.03,'TU MERA','تو میرا',hook=True),
            pair(1.03,2.16,'NAAM','نام','LE','لے',1.70),
            pair(2.16,3.33,'AISE','ایسے','KI','کہ',3.04),
            pair(3.33,5.09,'PHIR SE','پھر سے','PYAAR','پیار',3.96),
            pair(5.09,6.12,'HO JAAYE','ہو جائے'),
            pair(6.12,7.43,'TUJHE','تجھے','HAR ROZ','ہر روز',6.89),
            phrase(7.43,8.90,'ہر روز دیکھوں',[('DEKHUN',7.43)],.265),
            phrase(8.90,11.98,'اور مجھے ہر بار ہو جائے',[('AUR',8.90),('MUJHE',9.09),('HAR BAAR',9.82),('HO JAAYE',10.95)],.265),
            phrase(11.98,None,'پھر سے پیار ہو جائے',[('PHIR',11.98),('SE',12.46),('PYAAR',12.71),('HO',13.47),('JAAYE',13.82)],.255)]
    write_json(P/'lyrics_layout.json',groups)
    (P/'verified_lyrics.txt').write_text('Tu mera naam le aise ki phir se pyaar ho jaaye\nTujhe har roz dekhun aur mujhe har baar ho jaaye\nPhir se pyaar ho jaaye\n\nتو میرا نام لے ایسے کہ پھر سے پیار ہو جائے\nتجھے ہر روز دیکھوں اور مجھے ہر بار ہو جائے\nپھر سے پیار ہو جائے\n',encoding='utf-8')
    write_json(P/'verified_alignment.json',dict(date='2026-12-08',source_transcripts=['transcription/transcript_hi.json','transcription/transcript_ur.json'],cuts=[6.12,11.98],method='Existing dual-language medium ASR plus 300-3000Hz RMS energy dips/rises. Retain word timestamps unless a nearby rise supports refinement; no blanket maximum-rise resnap of held syllables.',full_audio_duration=brief['duration'],frames=math.ceil(brief['duration']*30),lyrics_file='verified_lyrics.txt',recording_artist='unverified'))
    picks=P/'picks';picks.mkdir(exist_ok=True)
    for source,filename in [(ROOT/'library/rain_water/rain_water_sunset-sea_pixabay216199.mp4','01_sunset.mp4'),(P/'downloads/first_beach.mp4','02_footprints.mp4'),(ROOT/'library/lamps_lights/lamps_lights_door-light_pixabay227567.mp4','03_surf.mp4')]:
        target=picks/filename
        if not target.exists():shutil.copy2(source,target)
        assert file_hash(target)==file_hash(source)
    renderer=(ROOT/'engine/render_donojude.py').read_text(encoding='utf-8')
    renderer=renderer.replace('Approved wide-travel lyric reel: exact four reviewed sources, full unchanged audio.','Three selected native portrait coastal shots, full unchanged audio.')
    renderer=renderer.replace('User final and sync authorization follows the moving-footage preview.','User final-video authorization2026-12-08; no Drive sync requested.')
    renderer=renderer.replace('DonoJudeTujhsePiya_Final','NewSong_NameSoftly')
    old=next(l for l in renderer.splitlines() if l.startswith('SHOTS ='))
    renderer=renderer.replace(old,"SHOTS = [(0.0, '01_sunset.mp4', 0.15, 1.0, 0.5, 1.0), (6.12, '02_footprints.mp4', 0.15, 1.0, 0.5, 1.0), (11.98, '03_surf.mp4', 0.15, 1.0, 0.5, 1.0)]")
    renderer=renderer.replace('PUSH = 0.0 ', 'PUSH = 0.07 ')
    renderer=renderer.replace('frame 0\'s TUMHEIN pair','frame 0\'s TU MERA hook')
    (ROOT/'engine/render_namesoftly.py').write_text(renderer,encoding='utf-8')
    approval_files=['song.mp3','lyrics_layout.json','verified_lyrics.txt','shot_plan.json','picks/01_sunset.mp4','picks/02_footprints.mp4','picks/03_surf.mp4']
    write_json(P/'approved_assets.json',dict(date='2026-12-08',authorization='make the final video',scope='Existing selected three native-portrait sources and full supplied audio. Final technical/visual review required; no delivery/sync/cleanup requested.',files={n:file_hash(P/n) for n in approval_files}))
    print('Final plan, exact source picks, shaped-text layout and streaming renderer prepared.')

if __name__=='__main__':main()
