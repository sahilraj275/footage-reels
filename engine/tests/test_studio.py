"""Regression checks for the local library, music clock and subtitle imports."""
import hashlib
import sys
import tempfile
import unittest
import subprocess
import wave
from pathlib import Path
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from intro import catalog, timing, audio, footage
import render_intro as renderer

class StudioTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir=Path(tmp.name)

    def test_subtitle_clipping(self):
        path=self.dir/'demo.lrc'
        path.write_text('[ar:Singer]\n[00:01.00]First line\n[00:03.50]Last line\n')
        lrc=timing.subtitles(path,1.5,3)
        self.assertEqual(lrc[0],dict(text='First line',on=[0,1.1111],end=2))
        path=self.dir/'demo.srt'
        path.write_text('1\n00:00:01,000 --> 00:00:03,500\n<i>First</i>\nline\n\n2\n00:00:03,500 --> 00:00:06,000\nLast line\n')
        self.assertEqual(lrc,timing.subtitles(path,1.5,3))

    def test_click_grid(self):
        song=self.dir/'120.wav'
        pcm=np.zeros(48000*8,dtype=np.int16)
        for i in range(12000,len(pcm),24000):
            pcm[i:i+700]=(20000*np.sin(np.arange(700)*.32)).astype(np.int16)
        with wave.open(str(song),'wb') as wav:
            wav.setparams((1,2,48000,0,'NONE',''))
            wav.writeframes(pcm.tobytes())
        result=timing.beats(song,0,8)
        self.assertAlmostEqual(result['bpm'],120,delta=1)
        self.assertLess(np.max(np.abs(np.array(result['times'])-np.arange(.25,8,.5))),.04)
        j=timing.plan(dict(transition_beat=1.25,audio={'crossfade':.25},duration=4,
                           song=song,auto_beats=True,beats_per_cut=2),117)
        self.assertEqual(j['song_in'],1)
        self.assertAlmostEqual(j['beats'][0],1.25,delta=.04)

    def test_no_intro(self):
        path=self.dir/'song.wav'
        with wave.open(str(path),'wb') as f:
            f.setparams((2,2,48000,0,'NONE',''))
            f.writeframes(np.full((48000,2),16000,dtype='<i2').tobytes())
        j=dict(template='none',song=path,audio=dict(crossfade=.25,song_fade_in=0,song_fade_out=0))
        folder,t,n=renderer.configure(j)
        target=self.dir/'output.wav'
        result=audio.mix(folder,t,j,n,30,target)
        self.assertEqual((result['song_start'],result['overlap_samples']),(0,0))
        with wave.open(str(target)) as f:
            self.assertTrue(np.all(np.frombuffer(f.readframes(48000),'<i2')==16000))

    def test_cut_fade_and_short_source(self):
        path=self.dir/'source.wav'
        with wave.open(str(path),'wb') as f:
            f.setparams((2,2,48000,0,'NONE',''))
            f.writeframes(np.full((48000,2),10000,dtype='<i2').tobytes())
        t=dict(audio=dict(file=path.name))
        j=dict(song=path,audio=dict(intro_fade_in=.1,intro_fade_out=.2,song_fade_in=.1,song_fade_out=.2))
        dest=self.dir/'mix.wav'
        audio.mix(self.dir,t,j,30,30,dest)
        with wave.open(str(dest)) as f:
            a=np.frombuffer(f.readframes(96000),'<i2').reshape(-1,2)
        np.testing.assert_allclose(a[[2400,43200,50400,91200],0],5000,atol=2)
        self.assertRaises(ValueError,audio.mix,self.dir,t,j,31,30,dest)

    def test_import_lifecycle(self):
        source=self.dir/'test.mp4'
        subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=black:s=320x180:r=24:d=1',
            '-f','lavfi','-i','testsrc2=size=320x180:rate=24:duration=2','-f','lavfi','-i',
            'sine=frequency=330:duration=3','-filter_complex','[0:v][1:v]concat=n=2:v=1:a=0[v]',
            '-map','[v]','-map','2:a','-c:v','libx264','-c:a','aac',str(source)],check=True)
        base=self.dir/'templates'
        with patch.object(catalog,'BASE',base),patch.object(renderer,'LIBRARY',base):
            result=catalog.detect(source)
            self.assertAlmostEqual(result['seconds'],1,delta=1/30)
            key=catalog.add(source,'Test',result['seconds'])
            saved=base/key
            self.assertEqual((saved/'source.mp4').read_bytes(),source.read_bytes())
            copy=catalog.duplicate(key,'Other')
            catalog.edit(copy,'Updated',1.5)
            self.assertEqual(renderer.configure({'template':copy})[-1],45)
            self.assertEqual(renderer.configure({'template':key})[-1],30)
            catalog.edit(copy,'Renamed')
            self.assertEqual(catalog.items()[copy][1]['name'],'Renamed')
            self.assertTrue((catalog.archive(copy)/'intro.wav').is_file())
            self.assertNotIn(copy,catalog.items())
            self.assertTrue((saved/'thumbnail.png').is_file())

    def test_protected(self):
        self.assertRaises(ValueError,catalog.archive,'intezaar')

if __name__=='__main__':
    unittest.main()
