from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
text=(ROOT/'engine/qa_donojude.py').read_text(encoding='utf-8')
text=text.replace('four-shot wide travel lyric reel','three-shot coastal lyric reel').replace('DonoJudeTujhsePiya_Final','NewSong_NameSoftly').replace('duration=27.609932','duration=15.024717').replace("'frames829'","'frames451'")
old=next(l for l in text.splitlines() if l.strip().startswith('times=['))
text=text.replace(old,"    times=[0,.6,1.2,4.3,6.1,6.166667,7.8,11.966667,12.033333,12.9,14.6,(expected-1)/30];frames=[]")
text=text.replace('[0,146,282,558,798]','[0,80,184,280,360,420]').replace('tile=6x5','tile=6x6').replace("OUT/'still_27.40.jpg'","OUT/'still_15.00.jpg'")
text=text.replace('Intentional source hard cut from warm ridges/sky to opening green mountain. No inserted black frame; source-scene appearance tested independently.','Intentional hard cut from golden shoreline to wide sunset surf. Opening full Urdu hook returns before seam; no inserted black frame. Source-scene appearance tested independently.')
(ROOT/'engine/qa_namesoftly.py').write_text(text,encoding='utf-8')
print('Final encoded QA prepared')
