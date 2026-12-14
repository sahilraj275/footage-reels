import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import render_intro as renderer
from intro import signature as s,visual

class SignatureTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        local=patch.object(s,'HISTORY',Path(tmp.name))
        local.start()
        self.addCleanup(local.stop)
        self.base=renderer.library()[s.DEFAULT][1]
        # Synthetic cases only. No local reel transcripts or hook history required.
        cases=[
            ('Tum chai kab banaoge? ☕','chai'),
            ('Aaj dono cup khaali hain. 🍵','cup'),
            ('Meri subah ab kahan hai? 🌤️','subah'),
            ('Phir chhat par milte hain. 🌙','chhat'),
            ('Woh neeli ketli yaad hai? 💙','ketli'),
        ]
        self.job={'signature':dict(reel_id='fixture',meaning='An ordinary tea break',
            passage='We used to share a pot at sunrise',
            candidates=[dict(text=text,accent=word,score=95-i) for i,(text,word) in enumerate(cases)])}

    def test_frozen_assets(self):
        import hashlib
        folder=renderer.library()[s.DEFAULT][0]
        table=renderer.load(renderer.ROOT/'config/intro_signature_baseline.json')
        for name,digest in table.items():
            self.assertEqual(hashlib.sha256((folder/name).read_bytes()).hexdigest(),digest,name)

    def test_song_gain_does_not_duck_signature(self):
        import wave
        from intro import audio
        folder,t,n=renderer.configure(self.job)
        a,b=s.HISTORY/'a.wav',s.HISTORY/'b.wav'
        audio.mix(folder,t,{},n,0,a)
        audio.mix(folder,t,{'song':str(folder/'intro.wav'),'audio':{'song_gain':8}},n,n,b)
        with wave.open(str(a)) as one,wave.open(str(b)) as two:
            self.assertEqual(one.readframes(n*audio.SPF),two.readframes(n*audio.SPF))

    def test_default_original_and_opt_out(self):
        self.assertEqual(renderer.configure({})[1],self.base)
        self.assertEqual(renderer.configure(dict(template='none'))[2],0)
        self.assertEqual(renderer.configure(dict(template=None))[2],0)

    def test_signature_has_only_text_differences(self):
        job=self.job
        for _ in range(len(job['signature']['candidates'])):
            candidates=job['signature']['candidates']
            candidates.append(candidates.pop(0))
            for i,entry in enumerate(candidates):
                entry['score']=95-i
            folder,t,n=renderer.configure(job)
            self.assertEqual(n,117)
            self.assertEqual(t['selected_hook']['text'],job['signature']['candidates'][0]['text'])
            self.assertEqual({k:v for k,v in t.items() if k not in ('selected_hook','words')},
                             {k:v for k,v in self.base.items() if k!='words'})
            self.assertEqual(sum(w['color']=='#ffdf10' for w in t['words']),1)
            self.assertTrue(t['words'][-1]['emoji'])
            cues={(w['start'],w['fade']) for w in self.base['words']}
            self.assertEqual({(w['start'],w['fade']) for w in t['words']},cues)
            self.assertTrue(s.fits(self.base,t['selected_hook']))

    def test_rank_history_and_manual(self):
        first=renderer.configure(self.job)[1]['selected_hook']
        s.record(first,'demo.mp4')
        s.record(first,'demo.mp4')
        self.assertEqual(len(s.history()),1)
        self.assertEqual(renderer.configure(self.job)[1]['selected_hook'],first)
        self.job['signature']['reel_id']='new'
        choice=renderer.configure(self.job)[1]['selected_hook']
        self.assertNotEqual(choice['text'],first['text'])
        self.job['signature']['manual']=dict(text=first['text'],accent='kab')
        self.assertEqual(renderer.configure(self.job)[1]['selected_hook']['accent'],'kab')
        self.assertTrue(s.similar(first['text'],'TUM chai kab banaoge... 🥺'))

    def test_validation(self):
        for value in ('Baarish kyun aayi','💔 Tum yaad aaye','Tum yaad aaye 🥺🥺'):
            self.assertRaises(ValueError,s.split,value)
        self.assertRaises(ValueError,renderer.configure,self.job|dict(intro_audio='override.wav'))
        self.assertRaises(ValueError,renderer.configure,self.job|dict(intro=dict(duration=2)))
        self.job['signature']['candidates'].pop()
        self.assertRaises(ValueError,renderer.configure,self.job)

    def test_manual_studio(self):
        _,t,_=renderer.configure(dict(intro=dict(text='Tum yaad aaye phir ❤️',accent='yaad')))
        self.assertEqual(t['selected_hook']['accent'],'yaad')
        self.assertTrue(t['words'][-1]['emoji'])
        self.assertEqual(s.history(),[])

if __name__=='__main__':
    unittest.main()
