"""Second still-only review. Actual filmed rain; fine signature lettering.

No video render, no audio processing, no implied user approval.
"""
import hashlib
import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'engine'))
import looks

P = Path(__file__).resolve().parent
OUT = P/'approval_v2'
OUT.mkdir(exist_ok=True)
SOURCE = P/'footage/manual/shot_01.mp4'
QUOTE = ['Give it your all,', 'And then let it go.']
GOLD = (229, 185, 97)
FONT = P/'fonts/Freehand_MJType/Freehand Signature.otf'
CROP_X = 1460
TIMES = [0.3, 5.5, 11.5]


def decode(t, x=CROP_X):
    cmd=['ffmpeg','-v','error','-threads','2','-filter_threads','1','-ss',str(t),
         '-i',str(SOURCE),'-map','0:v:0','-frames:v','1','-vf',f'crop=1080:1920:{x}:0',
         '-f','image2pipe','-c:v','png','-']
    raw=subprocess.run(cmd,capture_output=True,check=True,timeout=60).stdout
    return Image.open(io.BytesIO(raw)).convert('RGB')


def script_line(line, width):
    # Fine monoline handwriting. Native text layout, with a low signature profile
    # and extra right slant matching the user's sample better than the rejected
    # round La Belle Aurore lettering. This is not an identified exact font match.
    ss=4
    font=ImageFont.truetype(str(FONT), 86*ss)
    probe=ImageDraw.Draw(Image.new('L',(1,1)))
    box=probe.textbbox((0,0),line,font=font)
    mask=Image.new('L',(box[2]-box[0]+80,box[3]-box[1]+60))
    ImageDraw.Draw(mask).text((40-box[0],30-box[1]),line,font=font,fill=255)
    mask=mask.crop(mask.getbbox())
    mask=mask.resize((mask.width,round(mask.height*.67)),Image.Resampling.LANCZOS)
    shift=round(mask.height*.18)
    # Backward affine map: positive y pulls lower points left (rightward slant).
    mask=mask.transform((mask.width+shift,mask.height),Image.Transform.AFFINE,
                        (1,.18,-shift,0,1,0),Image.Resampling.BICUBIC)
    mask=mask.crop(mask.getbbox())
    mask=mask.filter(ImageFilter.MinFilter(3))
    factor=width/mask.width
    mask=mask.resize((width,round(mask.height*factor)),Image.Resampling.LANCZOS)
    layer=Image.new('RGBA',mask.size,GOLD+(0,));layer.putalpha(mask)
    return layer


def quote_layer():
    layer=Image.new('RGBA',(1080,1920))
    # Reference second line is about 38% of picture width, not a large title.
    line2=script_line(QUOTE[1],414)
    line1=script_line(QUOTE[0],347)
    layer.alpha_composite(line1,((1080-line1.width)//2,742))
    layer.alpha_composite(line2,((1080-line2.width)//2,809))
    return layer


def main():
    overlay=quote_layer();overlay.save(OUT/'quote_overlay_v2.png')
    frames=[]
    for t in TIMES:
        native=decode(t)
        graded=looks.grade(np.asarray(native).astype(np.float32)/255,
                           'moody_cinema',np.random.default_rng(7))
        plate=Image.fromarray(np.uint8(np.clip(graded,0,1)*255))
        plate.save(OUT/f'plate_{t:.1f}.jpg',quality=97,subsampling=0)
        still=Image.alpha_composite(plate.convert('RGBA'),overlay).convert('RGB')
        still.save(OUT/f'shot_{t:.1f}.jpg',quality=97,subsampling=0)
        frames.append(still)
    frames[0].resize((390,693),Image.Resampling.LANCZOS).save(OUT/'phone_check_v2.jpg',quality=97)
    sheet=Image.new('RGB',(1420,1040),(12,13,15));d=ImageDraw.Draw(sheet)
    title=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',28)
    small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
    d.text((35,24),'HEAVY RAIN  /  IMAGE REVIEW 02',font=title,fill=(233,222,202))
    d.text((35,69),'One continuous shot. Finer, flatter gold signature lettering.',font=small,fill=(158,165,170))
    for i,(t,still) in enumerate(zip(TIMES,frames)):
        x=20+i*470;sheet.paste(still.resize((450,800),Image.Resampling.LANCZOS),(x,118))
        d.text((x+8,936),f'SAME SHOT  /  {t:.1f}s',font=small,fill=GOLD)
    d.text((28,990),'IMAGE REVIEW ONLY  |  Full 11.68s audio  |  Final video waits for your approval',font=small,fill=(158,165,170))
    sheet.save(OUT/'Rain_Quote_Shot_Image_Sheet_v2.jpg',quality=97,subsampling=0)
    state={'date':'2026-12-07','status':'IMAGE_REVIEW_V2_PENDING_USER_APPROVAL',
           'audio':str(P/'song.mp3'),'audio_duration':11.681043,'video_rendered':False,
           'quote':'\n'.join(QUOTE),'source':str(SOURCE),
           'source_url':'https://www.pexels.com/video/street-lamps-on-rainy-evening-5765474/',
           'creator':'Phil Desforges','source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
           'crop_native':[CROP_X,0,1080,1920],'in_point':0.3,'speed':1.,'sample_times':TIMES,
           'source_start_note':'Begin stock at0.3s after its brief dark lead-in. User audio stays untouched from0.0s.',
           'font':'Freehand Signature by MJType; thin low-profile signature treatment',
           'exact_font_identity_of_reference':'unconfirmed; no exact-match claim',
           'font_source':'https://www.dafont.com/freehand-2.font','font_license':'Included Read Me permits commercial use.',
           'gold_rgb':GOLD,'line_widths':[347,414],'line_top_y':[742,809],
           'grade':'existing unchanged moody_cinema',
           'next':'Await explicit approval of new shot/font; complete exact interval visual review before any final video.'}
    (P/'review_state_v2.json').write_text(json.dumps(state,indent=2)+'\n',encoding='utf-8')
    print(OUT/'Rain_Quote_Shot_Image_Sheet_v2.jpg')


if __name__=='__main__':main()
