"""Desktop front end for the existing Footage Reels compositor."""
import json
import os
import subprocess
import sys
import tkinter as tk
import uuid
from pathlib import Path
from tkinter import ttk, messagebox, filedialog, simpledialog
from concurrent.futures import ThreadPoolExecutor
from render_intro import load,ROOT,configure,visual
from intro import timing, signature
from intro.picker import Shelf

class Studio(Shelf):
    def __init__(self,root):
        self.root=root
        root.title('Footage Reels   /   Intro Studio')
        style=ttk.Style()
        style.theme_use('clam')
        style.configure('Library.Treeview',rowheight=90,font=('Segoe UI',10))
        style.map('Library.Treeview',background=[('selected','#193f45')],foreground=[('selected','#ffffff')])
        style.configure('Kicker.TLabel',font=('Segoe UI',10,'bold'),foreground='#195656')
        style.configure('Go.TButton',background='#154848',foreground='white',padding=8)
        style.map('Go.TButton',background=[('active','#236765')])
        self.pool=ThreadPoolExecutor(max_workers=1)
        self.busy=False
        self.job={}
        self.vars={'id':tk.StringVar()}
        main=ttk.Frame(root,padding=15)
        main.pack(fill='both',expand=True)
        main.columnconfigure(1,weight=1)
        main.rowconfigure(0,weight=1)
        self.shelf(main)
        tabs=ttk.Notebook(main)
        tabs.grid(row=0,column=1,sticky='nsew')
        media,audio,lyrics=[ttk.Frame(tabs,padding=15) for _ in range(3)]
        for p,label in zip((media,audio,lyrics),('  1   Picture  ','  2   Sound & beats  ','  3   Lyrics  ')):
            tabs.add(p,text=label)
            p.columnconfigure(1,weight=1)
        def row(p,i,label,key,action=None,choices=None):
            ttk.Label(p,text=label).grid(row=i,column=0,sticky='w',pady=5,padx=(0,10))
            var=self.vars[key]=tk.StringVar()
            entry=ttk.Combobox(p,textvariable=var,values=choices,state='readonly') if choices else ttk.Entry(p,textvariable=var,width=37)
            entry.grid(row=i,column=1,sticky='ew')
            if action:
                ttk.Button(p,text=action[0],command=self.safe(action[1])).grid(row=i,column=2,padx=(7,0))
            return entry
        def note(p,i,text):
            ttk.Label(p,text=text,wraplength=480,foreground='#39575a').grid(row=i,columnspan=3,sticky='w',pady=8)
        self.heading=ttk.Label(media,style='Kicker.TLabel')
        self.heading.grid(row=0,columnspan=3,sticky='w',pady=10)
        self.title=row(media,1,'Intro title','text')
        self.accent=row(media,9,'Yellow word','accent')
        note(media,10,'For a signature hook, end the title with one emoji. Leave Yellow word blank for automatic emphasis.')
        self.duration=row(media,2,'Intro seconds','intro')
        row(media,3,'Intro audio override','intro_audio',('Browse',lambda:self.choose('intro_audio')))
        note(media,4,'Main song and 2.0 play the song under the hook. Leave intro audio blank and crossfade at zero. Use auto for timing by shot and song, or enter seconds to lock the reveal.')
        row(media,5,'Footage in order','clips',('Browse',lambda:self.choose('clips')))
        row(media,6,'Main duration (s)','duration')
        row(media,7,'Colour grade','grade',choices=['moody_cinema','film_warm','faded_dream','off'])
        note(media,8,'Use | between clip paths. Each clip fills the vertical frame. Source audio is muted. Full exports use 1080 × 1920 at 30 fps.')
        row(audio,0,'Main song','song',('Browse',lambda:self.choose('song')))
        row(audio,1,'Song start (s)','song_in',('Find beats',self.analyze))
        ttk.Label(audio,text='Beat at picture cut').grid(row=2,column=0,sticky='w')
        self.vars['beat']=tk.StringVar()
        ttk.Button(audio,text='Clear',command=lambda:self.vars['beat'].set('')).grid(row=2,column=2)
        self.beat=ttk.Combobox(audio,textvariable=self.vars['beat'])
        self.beat.grid(row=2,column=1,sticky='ew')
        self.beat.bind('<<ComboboxSelected>>',lambda e:self.markers())
        row(audio,3,'Cut every N beats','step',('Apply grid',self.markers))
        row(audio,4,'Cut times (s)','beats')
        note(audio,5,'Choose a beat in song time for the footage reveal. With song-first presets, song start includes the lead-in. Lyrics and cuts start at the reveal.')
        row(audio,6,'Intro / song gain','gain')
        row(audio,7,'Intro fades in / out','intro_fades')
        row(audio,8,'Song fades in / out','song_fades')
        row(audio,9,'Crossfade seconds','cross',('Hard cut',self.hard))
        note(audio,10,'Use seconds for fades. A crossfade replaces the two inner fades and starts the song before the picture changes.')
        for i,(text,fn) in enumerate([('Import LRC / SRT',self.subs),('Align lyrics',self.align),('Shift timing',self.shift)]):
            ttk.Button(lyrics,text=text,command=self.safe(fn)).grid(row=0,column=i,sticky='ew')
        note(lyrics,1,'Enter plain lyrics, one line per phrase, then Align. Leave blank to transcribe. Review word times in seconds below before exporting.')
        self.editor=tk.Text(lyrics,height=13,width=58,wrap='word',font=('Consolas',10),undo=True)
        self.editor.grid(row=2,columnspan=3,sticky='nsew')
        lyrics.rowconfigure(2,weight=1)
        row(lyrics,3,'Font file','font',('Browse',lambda:self.choose('font')))
        row(lyrics,4,'Size / X / Y','size')
        row(lyrics,5,'Default colour','color')
        bar=ttk.Frame(main)
        bar.grid(row=1,columnspan=2,sticky='ew',pady=(10,0))
        self.status=ttk.Label(bar,text='Ready',wraplength=290)
        self.status.pack(side='left',fill='x',expand=True)
        for label,fn in [('Open job',self.open),('Transition',lambda:self.generate('transition')),
                         ('Quick preview',lambda:self.generate('draft')),('Export MP4',lambda:self.generate('full'))]:
            ttk.Button(bar,text=label,command=self.safe(fn),style='Go.TButton' if label=='Export MP4' else 'TButton').pack(side='left',padx=3)
        self.refresh()
        demo=load(ROOT/'config/intro_sample_song.json')
        demo['template']=signature.POLICY['new_reel_template']
        self.populate(demo)

    def safe(self,fn):
        def run():
            try:
                if self.busy:
                    raise ValueError('Please wait for the current operation')
                fn()
            except Exception as err:
                messagebox.showerror('Intro Studio',str(err))
        return run

    def task(self,message,fn,done):
        if self.busy:
            raise ValueError('Another operation is running')
        self.busy=True
        self.status.configure(text=message+'…')
        future=self.pool.submit(fn)
        def poll():
            if not future.done():
                self.root.after(250,poll)
                return
            self.busy=False
            try:
                self.status.configure(text='Ready')
                done(future.result())
            except Exception as err:
                self.status.configure(text='Check settings')
                messagebox.showerror('Intro Studio',str(err))
        self.root.after(100,poll)

    def set_values(self,**values):
        for k,v in values.items():
            self.vars[k].set(v)

    def select(self,key):
        song_gain=self.vars['gain'].get().split('/')[-1].strip()
        song_fades=self.vars['song_fades'].get()
        self.job.pop('signature',None)
        self.job.update(template=key,intro={},intro_audio='')
        self.job['audio']={k:v for k,v in self.job.get('audio',{}).items() if k in ('song_gain','song_fade_out','end_fade')}
        self.display(self.job)
        if song_gain and song_fades:
            self.set_values(gain=self.vars['gain'].get().split('/')[0]+'/ '+song_gain,song_fades=song_fades)

    def display(self,j):
        _,t,n=configure(j)
        cfg=t['audio']|j.get('audio',{})
        edge=cfg.get('edge_fade',.012)
        self.heading.configure(text=t.get('name','No intro'))
        self.title.configure(state='normal' if t.get('words') else 'disabled')
        self.duration.configure(state='normal' if n else 'disabled')
        key=signature.template_id(j) or 'none'
        self.accent.configure(state='normal' if key==signature.DEFAULT or t.get('kind')=='song_first' else 'disabled')
        self.set_values(accent=t.get('selected_hook',{}).get('accent',''))
        self.set_values(id=key,text=' '.join(w['text'] for w in t.get('words',[])),
            intro='auto' if t.get('adaptive_frames') and 'duration' not in j.get('intro',{}) else round(n/30,6),intro_audio=j.get('intro_audio',''),cross=cfg.get('crossfade',0) if n else 0,
            gain=f"{cfg.get('intro_gain',1)} / {cfg.get('song_gain',1)}",
            intro_fades=f"{cfg.get('intro_fade_in',edge)} / {cfg.get('intro_fade_out',edge)}",
            song_fades=f"{cfg.get('song_fade_in',edge)} / {cfg.get('song_fade_out',cfg.get('end_fade',.08))}")

    def choose(self,key):
        paths=filedialog.askopenfilenames() if key=='clips' else [filedialog.askopenfilename()]
        if paths and paths[0]:
            self.vars[key].set('|'.join(paths))
            if key in ('clips','song'):
                self.vars['beats'].set('')
                for k in ('bpm','auto_beats'):
                    self.job.pop(k,None)
            if key=='song':
                self.set_values(song_in=0,beat='')
                self.grid_times=[]
                self.beat.configure(values=[])
                self.put([])

    def open(self):
        path=filedialog.askopenfilename(filetypes=[('Job','*.json')])
        if path:
            self.populate(load(path))

    def populate(self,j):
        if 'main_reel' in j:
            raise ValueError('This is a completed reel attachment job. Use render_intro.py with its job file.')
        self.display(j)
        self.tree.selection_set(self.vars['id'].get())
        self.grid_times=[]
        self.beat.configure(values=[])
        style=dict(font='C:/Windows/Fonts/BASKVILL.TTF',size=48,x=.5,y=.47,color='#ffffff')|j.get('style',{})
        self.set_values(clips='|'.join(c['file'] for c in j['clips']),song=j['song'],duration=j['duration'],
            song_in=j.get('song_in',0),beat=j.get('transition_beat',''),step=j.get('beats_per_cut',4),
            beats=', '.join(map(str,j.get('beats',[]))),grade=j.get('grade','moody_cinema') or 'off',
            font=style['font'],size=f"{style['size']} / {style['x']} / {style['y']}",color=style['color'])
        self.put(j.get('lyrics',[]))
        self.job=j.copy()

    def hard(self):
        self.set_values(cross=0,intro_fades=self.vars['intro_fades'].get().split('/')[0]+' / 0',
                        song_fades='0 / '+self.vars['song_fades'].get().split('/')[-1])

    def clock(self):
        v={k:a.get().strip() for k,a in self.vars.items()}
        cross=float(v['cross']) if v['id']!='none' else 0
        if self.templates.get(v['id'],(None,{}))[1].get('kind')=='song_first':
            lead=round((self.templates[v['id']][1]['duration'] if v['intro'].lower()=='auto' else float(v['intro']))*30)/30
            cue=float(v['beat']) if v['beat'] else float(v['song_in'])+lead
            if v['intro'].lower()=='auto' and v['beat']:
                low,high=self.templates[v['id']][1]['adaptive_frames']
                if low<=round((cue-float(v['song_in']))*30)<=high:
                    # Imported captions and cut markers use the nominal timeline.
                    cue=float(v['song_in'])+lead
            if cue<lead:
                raise ValueError('Choose a later beat or shorten the intro')
            return v['song'],cue,float(v['duration'])
        start=float(v['beat'])-cross if v['beat'] else float(v['song_in'])
        if start<0:
            raise ValueError('Choose a beat after the crossfade length')
        return v['song'],round(start,6),float(v['duration'])+cross

    def analyze(self):
        song=self.vars['song'].get()
        start=float(self.vars['song_in'].get())
        length=float(self.vars['duration'].get())+10
        def done(data):
            self.grid_times=data['times']
            self.beat.configure(values=self.grid_times)
            self.markers()
            self.status.configure(text=f"Estimated {data['bpm']} BPM • review cuts")
        self.task('Detecting beats',lambda:timing.beats(song,start,length),done)

    def markers(self):
        song,start,length=self.clock()
        step=int(self.vars['step'].get())
        if step<1 or not self.grid_times:
            raise ValueError('Find beats first and use a positive interval')
        cross=length-float(self.vars['duration'].get())
        times=[round(t-start,4) for t in self.grid_times if start+cross+.15<t<start+length-.017]
        self.set_values(beats=', '.join(map(str,times[step-1::step])))
        self.job.pop('auto_beats',None)
        self.job.pop('bpm',None)

    def put(self,lines):
        self.editor.delete('1.0','end')
        self.editor.insert('1.0',json.dumps(lines,ensure_ascii=False,indent=1))

    def subs(self):
        path=filedialog.askopenfilename(filetypes=[('Timed lyrics','*.lrc *.srt')])
        if path:
            _,start,length=self.clock()
            self.put(timing.subtitles(Path(path),start,length))

    def align(self):
        song,start,length=self.clock()
        plain=self.editor.get('1.0','end').strip()
        if plain.startswith('['):
            plain='\n'.join(s['text'] for s in json.loads(plain))
        lang=simpledialog.askstring('Local alignment','Language code, e.g. hi, ur or en. Blank for automatic.')
        if lang is not None:
            self.task('Aligning locally',lambda:timing.align(song,start,length,plain,lang),self.put)

    def shift(self):
        delta=simpledialog.askfloat('Shift all words','Seconds to add (negative moves earlier)')
        if delta is not None:
            lines=json.loads(self.editor.get('1.0','end'))
            for line in lines:
                line['on']=[max(0,round(v+delta,4)) for v in line['on']]
                line['end']=round(line['end']+delta,4)
            self.put([l for l in lines if l['end']>0])

    def settings(self):
        v={k:var.get().strip() for k,var in self.vars.items()}
        j=self.job.copy()
        gain,song=map(float,v['gain'].split('/'))
        fi,fo=map(float,v['intro_fades'].split('/'))
        si,so=map(float,v['song_fades'].split('/'))
        size,x,y=map(float,v['size'].split('/'))
        auto=v['intro'].lower()=='auto' and self.templates.get(v['id'],(None,{}))[1].get('adaptive_frames')
        duration={} if auto else dict(duration=float(v['intro']))
        intro=dict(j.get('intro',{}))
        intro.pop('duration',None)
        intro.update(duration)
        if v['text']:
            intro['text']=v['text']
        continuous=self.templates.get(v['id'],(None,{}))[1].get('kind')=='song_first'
        if (v['id']==signature.DEFAULT or continuous) and v['accent']:
            intro['accent']=v['accent']
        else:
            intro.pop('accent',None)
        if j.get('signature') and (v['id']==signature.DEFAULT or continuous):
            original=configure(j)[1].get('selected_hook',{})
            if v['text']!=original.get('text') or v['accent']!=original.get('accent'):
                j['signature']=dict(j['signature'],manual={'text':v['text'],'accent':v['accent']})
        j.update(template=v['id'],intro=intro,intro_audio=v['intro_audio'],song=v['song'],
            song_in=float(v['song_in']),duration=float(v['duration']),beats_per_cut=int(v['step']),
            style=j.get('style',{})|dict(font=v['font'],size=int(size),x=x,y=y,color=v['color']),
            grade=None if v['grade']=='off' else v['grade'],lyrics=json.loads(self.editor.get('1.0','end').strip() or '[]'),
            audio=j.get('audio',{})|dict(intro_gain=gain,song_gain=song,crossfade=float(v['cross']) if v['id']!='none' else 0,
                intro_fade_in=fi,intro_fade_out=fo,song_fade_in=si,song_fade_out=so))
        if v['clips']!='|'.join(c['file'] for c in j['clips']):
            j['clips']=[{'file':s.strip()} for s in v['clips'].split('|') if s.strip()]
        if v['beats']:
            j['beats']=list(map(float,v['beats'].split(',')))
        else:
            j.pop('beats',None)
        if v['beat']:
            j['transition_beat']=float(v['beat'])
        else:
            j.pop('transition_beat',None)
        if j.get('signature') and (v['id']==signature.DEFAULT or continuous):
            # Retain song controls on continuous recordings.
            j['intro']=duration if continuous else {}
            j['audio']={k:val for k,val in j['audio'].items() if k in ('song_gain','song_fade_out') or (continuous and k=='song_fade_in')}
        if continuous and (v['intro_audio'] or float(v['cross'])):
            raise ValueError('Clear intro audio and set crossfade to zero for song-first playback.')
        configure(j)
        list(visual.lyrics(j))
        return j

    def generate(self,mode):
        j=self.settings()
        if mode=='full':
            path=filedialog.asksaveasfilename(defaultextension='.mp4',filetypes=[('Video','*.mp4')])
            if not path:
                return
            out=Path(path)
        else:
            folder=ROOT/'.cache'/'intro-previews'
            folder.mkdir(parents=True,exist_ok=True)
            out=folder/(uuid.uuid4().hex+'.mp4')
        job=out.with_suffix('.job.json')
        log=out.with_suffix('.log')
        if any(p.exists() for p in [out,job,log,out.with_suffix('.render.json')]):
            raise ValueError('Choose an unused output name')
        job.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf8')
        def build():
            cmd=[sys.executable,'engine/render_intro.py',str(job),'--out',str(out)]
            if mode=='hook-preview':
                cmd.insert(2,'--hook-preview')
            elif mode!='full':
                cmd.append('--'+mode)
            with log.open('w') as stream:
                result=subprocess.run(cmd,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            if result.returncode:
                raise ValueError('\n'.join(log.read_text(errors='replace').splitlines()[-5:]))
            return out
        def done(path):
            if mode!='full':
                os.startfile(path)
            else:
                messagebox.showinfo('Export complete',str(path))
        self.task('Rendering '+mode,build,done)

if __name__=='__main__':
    window=tk.Tk()
    Studio(window)
    window.mainloop()
