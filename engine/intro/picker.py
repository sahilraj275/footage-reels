"""Thumbnail library and reference trim dialog for the existing Tk studio."""
from pathlib import Path
from tkinter import ttk, messagebox, filedialog, simpledialog
import tkinter as tk
from PIL import Image,ImageTk
from io import BytesIO
import os
from . import catalog

class Shelf:
    def shelf(self,parent):
        self.images=[]
        bar=ttk.Frame(parent,padding=(0,0,16,0))
        bar.grid(row=0,column=0,sticky='ns')
        bar.rowconfigure(2,weight=1)
        ttk.Label(bar,text='INTRO LIBRARY',style='Kicker.TLabel').grid(row=0,columnspan=2,sticky='w',pady=(0,8))
        ttk.Button(bar,text='+  Import reference MP4',command=self.import_mp4).grid(row=1,columnspan=2,sticky='ew',pady=(0,6))
        self.tree=ttk.Treeview(bar,show='tree',style='Library.Treeview',height=4,selectmode='browse')
        self.tree.column('#0',width=245,minwidth=190)
        self.tree.grid(row=2,columnspan=2,sticky='nsew')
        scroll=ttk.Scrollbar(bar,command=self.tree.yview)
        scroll.grid(row=2,column=2,sticky='ns')
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.bind('<<TreeviewSelect>>',self.pick)
        self.tree.bind('<Double-1>',lambda e:self.safe(self.preview)())
        for i,(label,action) in enumerate([('Preview',self.preview),('Edit',self.edit),('Rename',self.rename),
                                           ('Duplicate',self.copy),('Delete',self.remove),('Refresh',self.refresh)]):
            ttk.Button(bar,text=label,command=self.safe(action)).grid(row=3+i//2,column=i%2,sticky='ew',pady=2)

    def refresh(self,key=None):
        self.templates=catalog.items()
        key=key or self.vars['id'].get()
        self.tree.delete(*self.tree.get_children())
        self.images.clear()
        self.tree.insert('','end',iid='none',text='No intro')
        for id,(folder,t) in self.templates.items():
            path=folder/'thumbnail.png'
            if not path.exists() and (folder/t['preview']).exists():
                path.write_bytes(catalog.thumbnail(folder/t['preview'],t['duration']*.45))
            image=''
            if path.exists():
                with Image.open(path) as src:
                    image=ImageTk.PhotoImage(src.resize((45,80),Image.Resampling.LANCZOS))
                self.images.append(image)
            name=t['name']
            if len(name)>24:
                name=name[:23]+'…'
            self.tree.insert('','end',iid=id,text=f"  {name}\n  {t['duration']:.2f} s",image=image)
        if key not in self.templates:
            key='none'
        self.tree.selection_set(key)
        self.tree.see(key)

    def pick(self,event=None):
        selection=self.tree.selection()
        if selection and selection[0]!=self.vars['id'].get():
            self.select(selection[0])

    def active(self):
        key=self.vars['id'].get()
        if key=='none':
            raise ValueError('Select a template in the library')
        return key,self.templates[key][1]

    def preview(self):
        key,t=self.active()
        if t.get('kind')=='song_first':
            return self.generate('hook-preview')
        os.startfile(self.templates[key][0]/t['preview'])

    def copy(self):
        key,t=self.active()
        name=simpledialog.askstring('Duplicate','Name of new template',initialvalue=t['name']+' copy')
        if name:
            self.task('Copying assets',lambda:catalog.duplicate(key,name),self.refresh)

    def mutable(self):
        key,t=self.active()
        if t.get('protected'):
            raise ValueError('This preset is protected. Duplicate it to make an editable copy.')
        return key,t

    def rename(self):
        key,t=self.mutable()
        name=simpledialog.askstring('Rename','Template name',initialvalue=t['name'])
        if name:
            catalog.edit(key,name)
            self.refresh(key)

    def remove(self):
        key,t=self.mutable()
        if messagebox.askyesno('Delete template',f"Move {t['name']} to the recoverable archive?"):
            catalog.archive(key)
            self.refresh('none')

    def edit(self):
        key,t=self.mutable()
        if t.get('kind')=='reference':
            self.trim(self.templates[key][0]/t['video'],dict(seconds=t['duration'],confidence='saved',candidates=[]),key)
        else:
            v={k:var.get() for k,var in self.vars.items()}
            if messagebox.askyesno('Update template','Save current title, length and optional intro audio to this copy?'):
                self.task('Updating preview',lambda:catalog.edit(key,t['name'],None if v['intro'].lower()=='auto' else float(v['intro']),v['intro_audio'],v['text']),
                          lambda _:self.reload(key))

    def reload(self,key):
        self.refresh(key)
        self.select(key)

    def import_mp4(self):
        path=filedialog.askopenfilename(filetypes=[('MP4 video','*.mp4')])
        if path:
            self.task('Finding likely cuts',lambda:catalog.detect(path),lambda data:self.trim(Path(path),data))

    def trim(self,path,data,key=None):
        win=tk.Toplevel(self.root)
        win.title('Review the opening cut')
        win.transient(self.root)
        pane=ttk.Frame(win,padding=18)
        pane.pack(fill='both')
        t=self.templates[key][1] if key else {}
        name=tk.StringVar(value=t.get('name',path.stem))
        cut=tk.StringVar(value=f"{data['seconds']:.5f}")
        audio=tk.StringVar()
        ttk.Label(pane,text='Template name').grid(row=0,column=0,sticky='w')
        ttk.Entry(pane,textvariable=name,width=40).grid(row=0,column=1,columnspan=2,sticky='ew')
        ttk.Label(pane,text='End in seconds').grid(row=1,column=0,sticky='w')
        field=ttk.Combobox(pane,textvariable=cut,values=data['candidates'])
        field.grid(row=1,column=1,columnspan=2,sticky='ew',pady=6)
        ttk.Label(pane,text=f"Cut estimate • {data['confidence']}    |    Adjust at 30 fps").grid(row=2,columnspan=3)
        images=ttk.Frame(pane)
        images.grid(row=3,columnspan=3,pady=8)
        labels=[ttk.Label(images,text=s,compound='top') for s in ('Last intro frame','First main frame')]
        for label in labels:
            label.pack(side='left',padx=10)
        def inspect(step=0):
            n=max(1,round(float(cut.get())*30)+step)
            cut.set(f'{n/30:.5f}')
            for label,i in zip(labels,[n-1,n]):
                raw=catalog.thumbnail(path,i/30)
                label.photo=ImageTk.PhotoImage(Image.open(BytesIO(raw))) if raw else ''
                label.configure(image=label.photo)
        field.bind('<<ComboboxSelected>>',lambda e:self.safe(inspect)())
        for i,(text,step) in enumerate([('−1 frame',-1),('Check cut',0),('+1 frame',1)]):
            ttk.Button(pane,text=text,command=self.safe(lambda s=step:inspect(s))).grid(row=4,column=i)
        ttk.Button(pane,text='Replace audio',command=lambda:audio.set(filedialog.askopenfilename())).grid(row=5,column=0,pady=8)
        ttk.Entry(pane,textvariable=audio).grid(row=5,column=1,columnspan=2,sticky='ew')
        def save():
            args=name.get(),float(cut.get()),audio.get()
            def commit():
                if key:
                    catalog.edit(key,*args)
                    return key
                return catalog.add(path,*args)
            win.destroy()
            self.task('Saving original and preview',commit,self.reload)
        ttk.Button(pane,text='Save template',command=self.safe(save)).grid(row=6,columnspan=3,sticky='ew')
        inspect()
