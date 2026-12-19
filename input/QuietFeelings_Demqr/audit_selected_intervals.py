from pathlib import Path
import json,cv2,hashlib
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent;audit=p/"native_interval_audit";audit.mkdir(exist_ok=True);font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",15)
for i,s in enumerate(json.load(open(p/"shot_selection.json"))["shots"]):
 cap=cv2.VideoCapture(s["path"]);times=[0,(s["end"]-s["start"])/2,s["end"]-s["start"]-.05];canvas=Image.new("RGB",(1080,690),"#111515");d=ImageDraw.Draw(canvas)
 for j,t in enumerate(times):
  cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,fr=cap.read();assert ok;im=Image.fromarray(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB));im.save(audit/f"S0{i+1}_{j}_full.jpg",quality=97)
  top=im.crop((0,0,im.width,int(im.height*.18)));bottom=im.crop((0,int(im.height*.72),im.width,im.height));top.thumbnail((360,220));bottom.thumbnail((360,330));canvas.paste(top,(j*360,35));canvas.paste(bottom,(j*360,280));d.text((j*360+4,8),f"S0{i+1} source{t:.3f}s top/bottom",font=font,fill="white")
 cap.release();canvas.save(audit/f"S0{i+1}_edges.jpg",quality=97)
print("Current selectedinterval nativeedge evidence regenerated; actualvision required",flush=True)
