from pathlib import Path
import json,hashlib,shutil
P=Path(__file__).resolve().parent;ROOT=P.parents[1]

def E(kind,text,cx,cy,size,on,end=None):return dict(kind=kind,text=text,cx=cx,cy=cy,size=size,on=on,end=end)
def pair(start,end,a,au,b=None,bu=None,second=None,hook=False):
    es=[]
    if hook:es.append(E('urp','نورِ جہاں اور نورِ محبت',.5,.125,78,0))
    es += [E('en',a,.57,.245,230,start),E('ur',au,.34,.300,140,start)]
    if b:es += [E('en',b,.40,.395,240,second),E('ur',bu,.64,.450,145,second)]
    return [start,end,es]
def phrase(start,end,text,words):
    es=[E('urp',text,.5,.245,96,start)]
    for i,(w,t) in enumerate(words):es.append(E('en',w,.5,.270,250,t,words[i+1][1] if i+1<len(words) else None))
    return [start,end,es]

def main():
    groups=[pair(0,1.9,'NOOR-E','نورِ','JAHAN','جہاں',.89,True),pair(1.9,2.27,'AUR','اور',hook=True),pair(2.27,4.85,'NOOR-E','نورِ','MOHABBAT','محبت',3.48,True),
      pair(4.85,7.12,'DONO','دونوں','JUDE','جڑے',5.42),pair(7.12,9.4,'TUJH SE','تجھ سے','PIYA','پیا',7.8),
      pair(9.4,10.36,'PAAGAL','پاگل','YA','یا',10.1),pair(10.36,11.7,'JOGI','جوگی'),pair(11.7,13.2,'MUJHKO','مجھ کو','KAHO','کہو',12.28),pair(13.2,14.0,'TUM','تم'),
      pair(14,15.28,'HAAN','ہاں','MERA','میرا',14.58),pair(15.28,16.4,'ISHQ','عشق','SAB','سب',15.99),pair(16.4,18.58,'SE','سے','JUDA','جدا',16.88),
      phrase(18.58,21.14,'تیری ہی خاطر',[('TERI',18.58),('HI',19.12),('KHAATIR',19.44)]),
      phrase(21.14,23.12,'لوں سو جنم میں',[('LOON',21.14),('SAU',21.26),('JANAM',21.48),('MAIN',22.25)]),
      phrase(23.12,None,'چاہے ہو جو بھی بھلا',[('CHAAHE',23.12),('HO',23.76),('JO',24.04),('BHI',24.58),('BHALA',24.85)])]
    (P/'lyrics_layout.json').write_text(json.dumps(groups,ensure_ascii=False,indent=2),encoding='utf-8')
    text='''Noor-e-jahaan aur noor-e-mohabbat
Dono jude tujhse piya
Paagal ya jogi mujhko kaho tum
Haan mera ishq sabse juda
Teri hi khaatir loon sau janam main
Chahe ho jo bhi bhala
'''
    (P/'verified_lyrics.txt').write_text(text,encoding='utf-8')
    old=ROOT/'input/DonoJudeTujhsePiya_WideTravel'
    m=json.loads((old/'motion_review/review_manifest.json').read_text(encoding='utf-8'))
    picks=P/'picks';picks.mkdir(exist_ok=True)
    for row,name in zip(m['sources'],['01_mountains.mp4','02_valley.mp4','03_boat.mp4','04_sky.mp4']):
        target=picks/name
        if not target.exists():shutil.copy2(row['source'],target)
        assert hashlib.sha256(target.read_bytes()).hexdigest()==row['source_sha256']
    print('Verified lyrics and exact approved-source picks ready.')

if __name__=='__main__':main()
