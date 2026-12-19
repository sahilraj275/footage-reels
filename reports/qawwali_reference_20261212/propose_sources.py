from pathlib import Path
import sys,subprocess,io,csv
from PIL import Image,ImageDraw,ImageFont,ImageOps
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
P=ROOT/'input/WoBhiApne_Reference_20261212';R=Path(__file__).resolve().parent
catalog=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')))
fire=next(r for r in catalog if 'firepit-embers-night_pixabay385002' in r['file'])
rain=next(e for e in read_json(ROOT/'library/pinterest/catalog.json')['entries'].values() if e['title']=='Rain on a car window by roadside trees')
sources=[dict(title='Firepit option',path=str(ROOT/'library'/fire['file']),native='1080x1920',platform='General library / Pixabay',text='Wo bhi apne na hue',time=1.),dict(title='Unused rain-window option',path=str(ROOT/'library/pinterest'/rain['file']),native=rain['native_size'],platform='Pinterest library',text='Dil bhi gaya',time=1.)]
font=ImageFont.truetype('C:/Windows/Fonts/times.ttf',24);ui=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
sheet=Image.new('RGB',(2*390,870),(18,20,24));d=ImageDraw.Draw(sheet)
for i,s in enumerate(sources):
 data=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-ss',str(s['time']),'-i',s['path'],'-frames:v','1','-vf','scale=720:1280','-f','image2pipe','-c:v','png','-'])
 raw=Image.open(io.BytesIO(data)).convert('RGB');panel=ImageOps.fit(raw,(720,720),method=Image.Resampling.LANCZOS,centering=(.5,.55))
 im=Image.new('RGB',(720,1280));im.paste(panel,(0,280));draw=ImageDraw.Draw(im)
 heart=ImageFont.truetype('C:/Windows/Fonts/seguisym.ttf',28);draw.text((360,615),'♥',font=heart,fill=(238,38,46),anchor='mm')
 draw.text((360,646),s['text'],font=font,fill='white',anchor='mm')
 im.save(R/f'style_option_{i+1}.jpg',quality=95)
 sheet.paste(im.resize((378,672)),(i*390+6,80));d.text((i*390+10,10),s['title'],font=ui,fill='white');d.text((i*390+10,42),s['platform'],font=ui,fill=(210,210,210))
 d.text((i*390+10,772),'Native '+s['native'],font=ui,fill='white');d.text((i*390+10,810),'Proposed source / layout only',font=ui,fill=(210,210,210))
 s.update(sha256=file_hash(s['path']),status='PROPOSED_NOT_APPROVED',country='UNVERIFIED')
sheet.save(R/'proposed_layout_options.jpg',quality=95)
write_json(P/'proposed_sources.json',dict(status='FIRE_SOURCE_CHOICE_PENDING',shots=sources,scope='Review stills only; no final renderer or production source approvals. User explicitly chose reference audio. Pinterest-only preference from recent reel is respected by asking before using non-Pinterest fire option.',gap='Pinterest collection35clips contains only the lakesidebonfire scene plusalternate download; it was used in immediatelypreviousTujheSochen and cannot be substituted as a fresh fire shot. General-library firepit option is not in the immediatelyprevious reel. UnusedPinterest rain-window clip available. Originalpin/creator/country/licence unverified forPinterest; countryunverified forfire option.',next_action='User chooses existinggeneral-library fire option or supplies a newPinterest fire clip. Keep extractedreferenceaudio and this style; no footage reselection or render until choice resolved.'))
write_json(P/'style_reference.json',dict(version='1.0.0',authorization='User downloaded this reference and asks to make a video like it; explicitly answers Use the reference’s audio.',scope='One new reference-based reel only; no global defaults/settings migration.',reference='references/qawwali_square_20261212/reference.mp4',reference_sha256=file_hash(ROOT/'references/qawwali_square_20261212/reference.mp4'),canvas=[720,1280],footage_panel=dict(width=720,height=720,top=280,bottom=1000),text=dict(style='Small regular white serif Roman, centered single line, incremental word reveal; exact font unidentified. TimesNewRoman proposed visual approximation.',reference_font_pixels_approx=24,center=[360,646],emoji='Mending-heart emoji above line around[360,615]; staticmockup uses plainredheart as a placeholder, not finalglyph.'),intro='Black titlecard reading One last qawwali before bed, with short red/orange/yellow film-burn flashes. Reference initialblankframe noted; productionintro needs explicit reference-local QA treatment, not sharedhookthreshold modification.',timeline=dict(intro_approx=[0,3.2],fire_approx=[3.2,8.4],rainy_car=[8.4,14.166667]),audio='Full14.277415s AAC stream-copy extracted with no re-encode/trim/fade; referencevideo track is14.166667s. Preserve fullaudio in newbuild.',export='Established1080x1920/30fps/direct9Mbps2pass soleUPLOAD retained. Existing@scenebysahil identity retained. Specificreference requests authorize newlayout/serif/reveal/intro; no globalgrade or futureproject changes.',status='REFERENCE_ANALYZED_AUDIO_AUTHORIZED_SOURCES_PENDING'))
print('Two concrete source/layout options saved; native dimensions and source platforms disclosed.')
