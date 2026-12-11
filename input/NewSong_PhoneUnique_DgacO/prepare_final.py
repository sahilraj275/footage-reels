"""Prepare the six exact user downloads; keep the selected phone-view direction."""
from pathlib import Path
import json,sys,shutil,math
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash,load_profile
from footage.planning import build_plan

def main():
    assert not (P/'footage/progress.json').exists(), 'Do not recreate a frozen project'
    old=read_json(P/'shotlist.json');rows={r['filename']:r for r in read_json(P/'download_intake.json')}
    starts=[0,4.60,7.02,11.94,16.80,19.28];ends=starts[1:]+[old['duration']]
    files=['14436328-hd_1080_1920_30fps.mp4','17392678_1080_1920_25fps.mp4','14730552_1080_1920_60fps.mp4','15420164_1080_1920_30fps.mp4','15844424_1080_1920_24fps.mp4','14646358_1080_1920_60fps.mp4']
    names=['01_hand.mp4','02_pigeons.mp4','03_swing.mp4','04_bus.mp4','05_stairs.mp4','06_chime.mp4']
    roman=['Ishq bhi tu, mera pyaar bhi tu','Meri baat, zaat, jazbaat bhi tu','Parwaaz bhi tu, rooh-e-saaz bhi tu / meri saans, nabz aur hayaat bhi tu','Mera raaz bhi tu, pukhraj bhi tu / meri aas, pyaas aur libaas bhi tu','Meri jeet bhi tu, meri haar bhi tu','Mera kaaj, raaj aur mizaaj bhi tu']
    phrases=[(0,4.60,'عشق بھی تو میرا پیار بھی تو',[('ISHQ',0),('BHI',2.88),('TU',3.0),('MERA',3.36),('PYAAR',3.62),('BHI TU',4.12)],0),
      (4.60,7.02,'میری بات ذات جذبات بھی تو',[('MERI',4.60),('BAAT',4.88),('ZAAT',5.30),('JAZBAAT',5.72),('BHI TU',6.54)],1),
      (7.02,9.40,'پرواز بھی تو روحِ ساز بھی تو',[('PARWAAZ',7.02),('BHI TU',7.80),('ROOH-E-SAAZ',8.24),('BHI TU',9.02)],2),
      (9.40,11.94,'میری سانس نبض اور حیات بھی تو',[('MERI',9.40),('SAANS',9.76),('NABZ',10.12),('AUR',10.50),('HAYAAT',10.70),('BHI TU',11.34)],2),
      (11.94,14.40,'میرا راز بھی تو پکھراج بھی تو',[('MERA',11.94),('RAAZ',12.20),('BHI TU',12.74),('PUKHRAJ',13.14),('BHI TU',13.92)],3),
      (14.40,16.80,'میری آس پیاس اور لباس بھی تو',[('MERI',14.40),('AAS',14.70),('PYAAS',15.14),('AUR',15.54),('LIBAAS',15.76),('BHI TU',16.32)],3),
      (16.80,19.28,'میری جیت بھی تو میری ہار بھی تو',[('MERI',16.80),('JEET',17.10),('BHI TU',17.56),('MERI',18.12),('HAAR',18.32),('BHI TU',18.82)],4),
      (19.28,old['duration'],'میرا کاج راج اور مزاج بھی تو',[('MERA',19.28),('KAAJ',19.62),('RAAJ',20.04),('AUR',20.52),('MIZAAJ',20.72),('BHI TU',22.0)],5)]
    cys=[.22,.26,.60,.61,.24,.18]
    queries=[['hand sunlight shadow','hand tree shadows','hand golden light'],['two pigeons pavement','pigeons street sunlight','birds walking pavement'],['garden swing tree','empty swing garden','swing tree grass'],['bus window seat','passenger window city','green seat street'],['sunlit staircase interior','stairs sunlight shadows','staircase natural light'],['porch wind chime','wind chime garden','hanging chime breeze']]
    shots=[];sources=[];(P/'picks').mkdir(exist_ok=True)
    for i,(s,e,name,filename) in enumerate(zip(starts,ends,names,files)):
        r=rows[filename];dst=P/'picks'/name
        if not dst.exists():shutil.copy2(r['path'],dst)
        assert file_hash(dst)==r['sha256'];assert .15+e-s<r['probe']['duration']
        shot=dict(old['shots'][i],start=s,end=e,lyrics=roman[i],emotional_intent='Tender devotion noticed in an ordinary day',lighting='Natural daylight or warm sunlight',palette='Warm cream, gentle green and muted everyday colour',perspective='Personal ground-level, home or real passenger viewpoint',movement='Real hand, bird, wind or camera movement; exact source review required',lyric_region=[.08,max(.08,cys[i]-.09),.92,min(.72,cys[i]+.12)],search_queries=queries[i],source_preference='online');shots.append(shot)
        sources.append(dict(shot_id=shot['id'],source_url=shot['source_url'],source_id=shot['source_id'],download=r['path'],original_download=r['original'],pick=str(dst.resolve()),sha256=r['sha256'],probe=r['probe'],source_preference='online',source_in=.15,speed=1.,filename_asset_note='Actual downloaded frame visually matched to the selected website still; asset filename can differ from page ID.'))
    groups=[]
    for s,e,ur,words,i in phrases:
        els=[dict(kind='urp',text=ur,cx=.5,cy=cys[i],size=58,on=s,end=None,force='white')]
        for j,(word,on) in enumerate(words):els.append(dict(kind='en',text=word,cx=.5,cy=cys[i]+.025,size=230,on=on,end=words[j+1][1] if j+1<len(words) else None,force='dark'))
        groups.append([s,e if e<old['duration'] else None,els])
    analysis=dict(meaning=old['analysis']['meaning'],lyrical_context='Ek Dil Ek Jaan verse identified by medium Hindi ASR and published lyrics; Urdu ASR hallucination discarded. Recording cover/singer unverified.',emotional_progression='Affection, expression, flight, breath, private hope, victory and defeat, devotion in every mood.',musical_intensity='Soft close vocals with quick flowing word phrases and a final held note. Cut times refined against 300-3000Hz energy and Hindi word timings.',nostalgia='Small everyday personal moments: hand in light, pigeons, childhood swing, bus ride, stairs, porch chime.',romantic_melancholic_atmosphere='Warm intimate devotion rather than sad absence.',story=old['analysis']['story'])
    brief=dict(title=old['title'],duration=old['duration'],previous_reel=old['previous_reel'],analysis=analysis,shots=shots)
    write_json(P/'visual_brief.json',brief);write_json(P/'shot_plan.json',build_plan(brief,load_profile()));write_json(P/'lyrics_layout.json',groups)
    write_json(P/'selected_sources.json',dict(sources=sources,authorization='User downloaded selected shots1-5 and replacement6; check and make final video; always sync to Drive after build.',source_mix=dict(library=0,fresh_user_download=6),rejected='Original puddle S06 not used.'))
    (P/'verified_lyrics.txt').write_text('\n'.join(roman)+'\n\n'+'\n'.join(x[2] for x in phrases)+'\n',encoding='utf-8')
    write_json(P/'verified_alignment.json',dict(cuts=starts[1:],audio_duration=old['duration'],frames=math.ceil(old['duration']*30),method='Hindi medium ASR with composition spelling cross-check; vocal-band line gaps refine cuts11.94/16.80/19.28. Continuous legato cuts4.60/7.02follow phrase timing. Initial aa retains full supplied audio; opening hook shown from0.',recording_artist='unverified',urdu_asr='Unreliable aa hallucination; not used'))
    text=(ROOT/'engine/render_terarishta.py').read_text(encoding='utf-8').replace('NewSong_Clouds_Dgfqt',P.name)
    oldshots=next(x for x in text.splitlines() if x.startswith('SHOTS ='));text=text.replace(oldshots,'SHOTS = '+repr([(s,n,.15,1.,.5,1.) for s,n in zip(starts,names)]))
    text=text.replace('Six user-selected phone-view shots','Six everyday phone-view shots for Ishq Bhi Tu')
    (ROOT/'engine/render_ishqbhitu.py').write_text(text,encoding='utf-8')
    write_json(P/'approved_assets.json',dict(authorization='User selected six downloads and requested final video with Drive sync; dark Roman and small thin Urdu retained.',files={n:file_hash(P/n) for n in ['song.mp3','lyrics_layout.json','verified_lyrics.txt','shot_plan.json']+['picks/'+n for n in names]},typography=dict(roman='Pinned dark grey RGB28/26/26 at .72',urdu_size=58,urdu_weight=400,urdu_shadow=.25),visual_qa='Required before render'))
    print('Six-source plan, source picks, lyric layout and streaming renderer prepared.')

if __name__=='__main__':main()
