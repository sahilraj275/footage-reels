from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
text=(ROOT/'engine/qa_namesoftly.py').read_text(encoding='utf-8').replace('NewSong_NameSoftly','NewSong_Clouds_Dgfqt').replace('duration=15.024717','duration=37.780272').replace("'frames451'","'frames1134'")
old=next(l for l in text.splitlines() if l.strip().startswith('times=['))
text=text.replace(old,"    times=[0,.7,3.1,9.433333,9.533333,12.5,18.733333,18.833333,22,23.633333,23.733333,27,28.266667,28.366667,32,33.266667,33.366667,35.5,37.3,(expected-1)/30];frames=[]")
text=text.replace('[0,80,184,280,360,420]','[0,285,564,711,850,1000]').replace("OUT/'still_15.00.jpg'","OUT/'still_37.77.jpg'")
text=text.replace('Intentional hard cut from golden shoreline to wide sunset surf. Opening full Urdu hook returns before seam; no inserted black frame. Source-scene appearance tested independently.','Intentional neighbourhood dusk-to-rooftop-sunset source cut. First full Urdu line and Roman word return atloop. No inserted black frame; ending tested against checked scene.')
(ROOT/'engine/qa_terarishta.py').write_text(text,encoding='utf-8');print('Encoded QA prepared')
