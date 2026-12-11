"""Build the user-selected six-shot reel, with reference-sized fine Urdu."""
from pathlib import Path
import sys,json,shutil,math
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash,load_profile
from footage.planning import build_plan

def element(kind,text,on,end,cy,size,rgb=None):
    e=dict(kind=kind,text=text,cx=.5,cy=cy,size=size,on=on,end=end,force='dark' if kind=='en' else 'white')
    if rgb is not None:e.update(rgb=rgb,a=.72)
    return e

def main():
    archive=P/'archive/before_six_selected_20261208';archive.mkdir(parents=True,exist_ok=True)
    for n in ['shotlist.json','visual_brief.json','pitch.txt','typography_reference.json']:
        if not (archive/n).exists():shutil.copy2(P/n,archive/n)
    old=read_json(archive/'shotlist.json');assert not (P/'footage/progress.json').exists(),'Do not reset frozen state'
    starts=[0,9.48,18.78,23.68,28.32,33.32];ends=starts[1:]+[37.780272]
    orig_indices=[0,2,1,4,5,6]
    files=['15571728_1080_1920_30fps.mp4','6353206-hd_1080_1920_30fps.mp4','15552279_1080_1920_30fps.mp4','6316944-hd_1080_1920_25fps.mp4','17438653_1080_1920_60fps.mp4','371211_small.mp4']
    names=['01_sunset.mp4','02_pink.mp4','03_wires.mp4','04_moon.mp4','05_lamp.mp4','06_palms.mp4']
    lyrics=['Hai kya tadap, hai yeh kaisi saza','Tu kyun mujhe aaj yaad aa gaya','Bechain din mere, bechain raat hai','Kya main karun, kuch bata','Hain mere paon hi khud meri bediyaan','Mujhse mujhe tu chhuda']
    urdu=['ہے کیا تڑپ ہے یہ کیسی سزا','تو کیوں مجھے آج یاد آ گیا','بے چین دن میرے بے چین رات ہے','کیا میں کروں کچھ بتا','ہیں میرے پاؤں ہی خود میری بیڑیاں','مجھ سے مجھے تو چھڑا']
    words=[[('HAI',0),('KYA',1.18),('TADAP',2.2),('HAI',3.5),('YEH',4.52),('KAISI',4.94),('SAZA',6.86)],[('TU',9.48),('KYUN',10.74),('MUJHE',11.54),('AAJ',13.4),('YAAD',14.28),('AA GAYA',15.8)],[('BECHAIN',18.78),('DIN',19.72),('MERE',20.4),('BECHAIN',21.32),('RAAT',22.12),('HAI',22.9)],[('KYA',23.68),('MAIN',24.06),('KARUN',24.2),('KUCH',25.14),('BATA',25.66)],[('HAIN',28.32),('MERE',28.68),('PAON',29.38),('HI',30.06),('KHUD',30.64),('MERI',31.06),('BEDIYAAN',31.64)],[('MUJH SE',33.32),('MUJHE',33.66),('TU',34.62),('CHHUDA',35.06)]]
    cys=[.31,.32,.17,.18,.29,.30]
    queries=[['sunset rooftops clouds','sun above buildings','rooftop sky evening'],['pink clouds rooftops','sky roof antennas','sunset roof sky'],['clouds wires birds','birds power lines','cloudy sky pole'],['moon tree branches','moon leaves dusk','moon above trees'],['streetlight bird sunset','lamp dusk sky','bird street lamp'],['palms evening sky','rooftops wires sunset','neighbourhood sunset sky']]
    shots=[];groups=[];picks=P/'picks';picks.mkdir(exist_ok=True);sources=[]
    intake=read_json(P/'download_intake.json');byname={r['filename']:r for r in intake}
    for i,(s,e,idx,name,filename) in enumerate(zip(starts,ends,orig_indices,names,files)):
        previous=old['shots'][idx];shot=dict(previous,id=f'S{i+1:02}',start=s,end=e,lyrics=lyrics[i],emotional_intent='Personal memory and restless longing moving toward release',lighting='Natural neighbourhood dusk or overcast sky',palette='Warm sunset and muted blue-grey sky',perspective='Human ground-level or window/roof viewpoint, casual phone feel',movement='Natural camera breathing, clouds/birds/leaves; actual interval review required',lyric_region=[.10,.10,.90,.49],search_queries=queries[i]);shots.append(shot)
        source=Path(byname[filename]['path']);target=picks/name
        if not target.exists():shutil.copy2(source,target)
        assert file_hash(target)==byname[filename]['sha256']
        sources.append(dict(shot_id=shot['id'],original_shortlist_number=idx+1,source_url=shot['source_url'],download=str(source),pick=str(target),sha256=file_hash(target),probe=byname[filename]['probe'],source_preference=shot['source_preference'],source_in=.15,speed=1.,filename_asset_note='Actual downloaded frame matches linked source still; downloaded asset ID may differ from page ID.'))
        cy=cys[i];els=[element('urp',urdu[i],s,None,cy,58)]
        for j,(word,on) in enumerate(words[i]):els.append(element('en',word,on,words[i][j+1][1] if j+1<len(words[i]) else None,cy+.025,230,rgb=[88,86,82] if i==3 else None))
        groups.append([s,e if i<5 else None,els])
    brief=dict(title='Tera Mera Rishta Purana - Six Phone Views',duration=37.780272,previous_reel='NewSong_NameSoftly',analysis=dict(meaning='Unexpected memory brings yearning, restlessness and a wish to be freed from oneself.',lyrical_context='Dual medium hi/ur transcripts plus composition lyric cross-check; downloaded singer/mix remains unverified.',emotional_progression='Pain, unexpected memory, restless days and nights, a question, inner chains, release.',musical_intensity='Held soft vocal phrases; cuts9.48/23.68/28.32/33.32refined from vocal-band energy dips/rises;18.78from aligned dual ASR in legato singing.',nostalgia='Everyday neighbourhood sky seen from roof, street and beneath branches.',romantic_melancholic_atmosphere='Private wistful memory, not present couple romance.',story='A person keeps looking up at the neighbourhood sky while a remembered name returns.'),shots=shots)
    write_json(P/'visual_brief.json',brief);write_json(P/'shot_plan.json',build_plan(brief,load_profile()));write_json(P/'lyrics_layout.json',groups);write_json(P/'selected_sources.json',dict(sources=sources,user_authorization='Downloaded all except4; build with6videos',rejected_shortlist_shot4='User disliked rainy window; omitted, not replaced.',source_mix=dict(library=2,fresh_user_download=4)))
    (P/'verified_lyrics.txt').write_text('\n'.join(lyrics)+'\n\n'+'\n'.join(urdu)+'\n',encoding='utf-8')
    write_json(P/'verified_alignment.json',dict(cuts=starts[1:],audio_duration=37.780272,frames=math.ceil(37.780272*30),method='Existing dual-language medium ASR plus vocal-band RMS levels; held words retain ASR starts.',recording_artist='unverified'))
    text=(ROOT/'engine/render_namesoftly.py').read_text(encoding='utf-8').replace('NewSong_NameSoftly','NewSong_Clouds_Dgfqt')
    oldshots=next(x for x in text.splitlines() if x.startswith('SHOTS ='))
    text=text.replace(oldshots,'SHOTS = '+repr([(s,n,.15,1.,.5,1.) for s,n in zip(starts,names)]))
    text=text.replace('weight=500','weight=400').replace('(0.85 if e["kind"] == "urp" else 0.35)','(0.25 if e["kind"] == "urp" else 0.35)')
    text=text.replace('"Three selected native portrait coastal shots, full unchanged audio.','"Six user-selected phone-view shots, full unchanged audio, small fine Urdu reference.')
    (ROOT/'engine/render_terarishta.py').write_text(text,encoding='utf-8')
    write_json(P/'approved_assets.json',dict(authorization='Build with6downloaded videos; reject shot4; dark Roman and smaller thin Urdu reference',files={n:file_hash(P/n) for n in ['song.mp3','lyrics_layout.json','verified_lyrics.txt','shot_plan.json']+['picks/'+n for n in names]},typography=dict(roman='Pinned dark grey; restrained charcoal88/86/82on darker moon sky matches reference rather than white',urdu_size=58,urdu_weight=400,urdu_shadow=.25),visual_qa='Required before render'))
    print('Six-source final plan, typography, source picks and streaming renderer prepared.')

if __name__=='__main__':main()
