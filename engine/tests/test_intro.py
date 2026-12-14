import json
import sys
import tempfile
import unittest
import wave
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import render_intro as r
from intro import audio,footage,visual

class IntroTests(unittest.TestCase):
    def test_word_replacement(self):
        folder,t,n=r.configure(dict(template='intezaar',intro=dict(duration=2,text='A new story unfolds')))
        self.assertEqual(n,60)
        self.assertTrue(all('mask' not in w for w in t['words']))
        self.assertEqual(len(list(visual.layout(t['words'],t['animation'],folder))),4)
        self.assertEqual(r.configure(dict(template='intezaar'))[2],117)

    def test_beats(self):
        j=dict(duration=5,clips=['A','B'],bpm=120,beats_per_cut=4,beat_offset=.1)
        self.assertEqual(footage.schedule(j),[(0,57,'A'),(57,117,'B'),(117,150,'A')])
        self.assertRaises(ValueError,footage.schedule,j|dict(beats=[1,1]))
        self.assertEqual(footage.schedule(dict(duration=1,clips=['A'])),[(0,30,'A')])

    def test_lyrics(self):
        self.assertRaises(ValueError,list,visual.lyrics({'lyrics':[dict(text='word two',on=[0],end=1)]}))

    def test_preset_uses_isolated_reference_effects(self):
        import hashlib
        from intro.intezaar_sfx import CLICKS, SWEEP, RATE
        folder,t,n=r.configure({'template':'intezaar'})
        with wave.open(str(folder/t['audio']['file']),'rb') as wav:
            self.assertEqual(wav.getnframes(),n*audio.SPF)
            pcm=np.frombuffer(wav.readframes(wav.getnframes()),'<i2').reshape(-1,2)
        self.assertEqual(hashlib.sha256((folder/t['audio']['file']).read_bytes()).hexdigest(),
                         '4ffd27883f325751472b4f9d16d53b0409b10b7747a70aa55262957cae50bc61')
        for a,b in (*CLICKS,SWEEP):
            self.assertGreater(np.abs(pcm[int(a*RATE):int(b*RATE)]).max(),500)
        self.assertFalse(pcm[RATE:int(RATE*1.48)].any())

    def test_independent_audio(self):
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)
            for name,channel in [('intro',0),('song',1)]:
                pcm=np.zeros((96000,2),dtype='<i2')
                pcm[:,channel]=10000
                with wave.open(str(folder/(name+'.wav')),'wb') as file:
                    file.setparams((2,2,48000,96000,'NONE',''))
                    file.writeframes(pcm.tobytes())
            for cross in (0,.25):
                job=dict(song=str(folder/'song.wav'),intro_audio=str(folder/'intro.wav'),
                         audio=dict(intro_gain=.5,song_gain=.8,crossfade=cross))
                path=folder/'result.wav'
                info=audio.mix(folder,{'audio':{'file':'unused'}},job,30,30,path)
                with wave.open(str(path)) as file:
                    pcm=np.frombuffer(file.readframes(96000),'<i2').reshape(-1,2)
                start=int(48000*(1-cross))
                self.assertEqual(info['song_start'],start)
                self.assertEqual(len(pcm),96000)
                self.assertFalse(pcm[:start,1].any())
                self.assertFalse(pcm[48000:,0].any())
                self.assertEqual(pcm[24000,0],5000)
                self.assertEqual(pcm[72000,1],8000)
                if cross:
                    np.testing.assert_allclose(pcm[42000],[2500,4000],atol=1)

if __name__=='__main__':unittest.main()
