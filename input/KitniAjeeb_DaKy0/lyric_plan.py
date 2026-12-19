"""Same typography; each spoken word has its own reveal onset."""
def build_groups():
    # (phrase start/end, initial spoken caps before keyword, keyword/onset,
    #  already-spoken left context, right context with individual onsets).
    phrases=[
        (0,2.85,[('KISI',0),('KO',.72)],'NAFRAT',.96,'Kisi ko',[('hai',1.42),('mujh',1.64),('se',1.86)]),
        (2.85,5.66,[('KOI',2.85)],'PYAR',3.10,'Koi',[('kar',3.54),('baitha',3.78),('hai',4.20)]),
        (5.66,7.78,[('KISI',5.66),('KO',6.08)],'YAQEEN',6.31,'Kisi ko',[('nahin',6.81),('mujh',7.06),('pe',7.42)]),
        (7.78,11.16,[('KOI',7.78)],'AITBAAR',8.06,'Koi',[('kar',8.70),('baitha',8.92),('hai',9.38)]),
        (11.16,14.4,[('KITNI',11.16)],'AJEEB',11.59,'Kitni',[('hai',12.10),('na',12.36),('yeh',12.54),('duniya',12.64)]),
        (14.4,17.04,[('KOI',14.4)],'MILNA',14.79,'Koi',[('nahin',15.24),('chahta',15.49)]),
        (17.04,19.575828,[('AUR',17.04),('KOI',17.24)],'INTEZAAR',17.53,'Aur koi',[('kar',18.17),('baitha',18.36),('hai',18.75)]),
    ]
    groups=[]
    for start,end,initial,main,on,left,right in phrases:
        els=[]
        for i,(word,t) in enumerate(initial):
            until=initial[i+1][1] if i+1<len(initial) else on
            els.append(dict(kind='en',text=word,cx=.5,cy=.32,size=78,on=t,end=until))
        els.append(dict(kind='en',text=main,cx=.5,cy=.32,size=78,on=on,end=None))
        els.append(dict(kind='script',text=left,cx=.29,cy=.297,size=72,on=on,end=None,context_already_spoken=True))
        els.append(dict(kind='script',text=' '.join(w for w,t in right),cx=.75,cy=.344,size=72,on=right[0][1],end=None,reveal_words=[dict(text=w,on=t) for w,t in right]))
        groups.append([start,end,els])
    return groups

TEXT_FUNCTION='''def text_at(x, t, els):
    cy = .34 if t < 2.85 else .23 if t < 7.78 else .16 if t < 14.4 else .24
    bright = t < 2.85
    for start, end, group in GROUPS:
        if start <= t < (end or T):
            for el in group:
                el['cy'] = cy + (0 if el['kind']=='en' else -.023 if el['cx']<.5 else .024)
                el['bright'] = bright
    gi = max(i for i,g in enumerate(GROUPS) if g[0] <= t+1e-6)
    g_end = GROUPS[gi][1] or T
    out = 1.
    if t > T-LOOP_OUT:
        out = max(0.,1-(t-(T-LOOP_OUT))/(LOOP_OUT-LOOP_IN))
    for e in sorted(GROUPS[gi][2], key=lambda e:e['kind']!='en'):
        end=e['end'] or g_end
        if not (e['on'] <= t+1e-6 < end): continue
        u=1. if e['on']==0 else min(1.,.4+(t-e['on'])/.12)
        if e.get('reveal_spans'):
            # Full phrase is rasterized once, then only already-spoken word spans
            # become visible. Each new word keeps the established .12s opacity pop.
            original=e['alpha']; visible=np.zeros_like(original)
            for lo,hi,on in e['reveal_spans']:
                if t+1e-6 >= on:
                    visible[:,lo:hi]=original[:,lo:hi]*min(1.,.4+(t-on)/.12)
            e['alpha']=visible
            paste(x,e,out)
            e['alpha']=original
        else:
            paste(x,e,u*out,scale=1.08-.08*ease(u))
    if t > T-LOOP_IN:
        b=min(1.,(t-(T-LOOP_IN))/(LOOP_IN-1/FPS))
        for e in sorted(GROUPS[0][2],key=lambda e:e['kind']!='en'):
            if e['on']==0:
                e['bright']=False
                e['cy']=.24
                paste(x,e,b)
'''
