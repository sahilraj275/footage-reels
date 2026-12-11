"""Six real source stills, standard house grade, clearly labelled review sheet."""
from pathlib import Path
import sys,json,hashlib,subprocess,io,textwrap
import numpy as np
from PIL import Image,ImageFont,ImageDraw
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sys.path.insert(0,str(ROOT/'engine'));import looks
OUT=P/'shotlist_review';OUT.mkdir(exist_ok=True)
SOURCES=[('S01','pixabay_134098','Sunlit autumn leaves','Noor-e-jahaan / Noor-e-mohabbat'),
 ('S02','pixabay_343095','Soft pink blossoms','Dono jude tujhse piya'),
 ('S03','pixabay_282995','A quiet woodland walk','Paagal ya jogi...'),
 ('S04','pixabay_309761','Lake, reeds and waterbirds','Haan mera ishq sabse juda'),
 ('S05','pixabay_216134','Mossy woodland stream','Teri hi khaatir...'),
 ('S06','pixabay_361058','Warm light through branches','Closing sung phrase')]

def main():
    plan=json.loads((P/'shot_plan.json').read_text(encoding='utf-8'))
    sheet=Image.new('RGB',(1440,2040),(16,23,23));d=ImageDraw.Draw(sheet)
    fonts={size:ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',size) for size in [17,20,22,28,34]}
    d.text((30,22),'TERA MERA HAI PYAR AMAR',font=fonts[34],fill=(238,222,188))
    d.text((32,70),'6-SHOT NATURE SHOTLIST | Full 27.61s audio | Proposed real footage, for your review',font=fonts[22],fill=(174,190,183))
    manifest=[]
    for i,((sid,cid,title,lyric),shot) in enumerate(zip(SOURCES,plan['shots'])):
        folder=P/'footage/reviews'/sid/cid;ev=json.loads((folder/'evidence.json').read_text(encoding='utf-8'))
        source=Path(ev['clip_path']);sec=ev['in_point']+shot['required_duration']*ev['speed']/2
        info=ev['source_info'];l,t,r,b=ev['crop'];w,h=info['width'],info['height'];cw=round((r-l)*w);ch=round((b-t)*h)
        vf=f'crop={cw}:{ch}:{round(l*w)}:{round(t*h)},scale=1080:1920:flags=lanczos'
        raw=subprocess.run(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-ss',str(sec),'-i',str(source),'-map','0:v:0','-frames:v','1','-vf',vf,'-f','image2pipe','-c:v','png','-'],capture_output=True,check=True).stdout
        im=Image.open(io.BytesIO(raw)).convert('RGB');x=looks.grade(np.asarray(im).astype(np.float32)/255,'moody_cinema',np.random.default_rng(7));im=Image.fromarray(np.uint8(np.clip(x,0,1)*255))
        path=OUT/(sid+'.jpg');im.save(path,quality=96,subsampling=0)
        im.resize((390,693),Image.Resampling.LANCZOS).save(OUT/(sid+'_phone.jpg'),quality=96)
        xx=30+i%3*470;yy=125+i//3*925
        d.text((xx,yy),f'{sid}  {shot["start"]:.2f}-{shot["end"]:.2f}s',font=fonts[22],fill=(235,195,118))
        sheet.paste(im.resize((450,800),Image.Resampling.LANCZOS),(xx,yy+36))
        d.text((xx,yy+846),title,font=fonts[22],fill=(234,225,206))
        d.text((xx,yy+879),lyric,font=fonts[17],fill=(165,184,177))
        manifest.append({'shot_id':sid,'source_id':cid.replace('_',':',1),'source':str(source),'source_sha256':ev['clip_sha256'],'evidence_id':ev['evidence_id'],'in_point':ev['in_point'],'speed':ev['speed'],'crop':ev['crop'],'preview_source_second':sec,'title':title,'start':shot['start'],'end':shot['end'],'frame':str(path),'grade':'unchanged moody_cinema,seed7'})
    d.text((30,1980),'SHOT SELECTION REVIEW ONLY | Cut times approximate; lyric typography is reviewed separately.',font=fonts[20],fill=(174,190,183))
    sheet.save(OUT/'Nature_Shotlist_DonoJudeTujhsePiya.jpg',quality=97,subsampling=0)
    (OUT/'sheet_manifest.json').write_text(json.dumps({'status':'PENDING_USER_SHOT_APPROVAL','shots':manifest,'audio_duration':27.609932,'video_rendered':False,'source_mix':'4fresh online +2library','note':'Actual source variants: flowering-branch detail instead of balcony; calmer autumn leaves; woodland walker; warm backlit branches. No invented scenery. Cut times and lyric layout remain provisional.'},indent=2),encoding='utf-8')
    print(OUT/'Nature_Shotlist_DonoJudeTujhsePiya.jpg')

if __name__=='__main__':main()
