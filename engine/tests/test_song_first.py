"""Regression checks for the continuous recording clock."""
import sys, unittest, tempfile, wave
from pathlib import Path
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import render_intro as r
from intro import song_first, audio

class SongFirstTests(unittest.TestCase):
    def setUp(self):
        self.job=dict(template='intezaar-v2',song='example.wav',song_in=1.25,
                      clips=[dict(file='a.mp4')],duration=4)
        self.folder,self.t,self.n=r.configure(self.job)

    def test_original_stays_fixed(self):
        self.assertEqual(r.configure({'template':'intezaar'})[2],117)
        self.assertEqual(self.n,84)
        self.assertEqual(self.t['kind'],'song_first')

    def test_original_visuals_song_only(self):
        job=dict(self.job,template='intezaar-song',intro={'text':'Kiski yaad aayi thi? 🍂','accent':'yaad'})
        folder,t,n=r.configure(job)
        original,classic,count=r.configure(dict(job,template='intezaar'))
        self.assertEqual((n,count),(85,117))
        self.assertEqual((t['words'],t['animation'],t['transition']),
                         (classic['words'],classic['animation'],classic['transition']))
        self.assertNotIn('file',t['audio'])
        self.assertEqual(t['kind'],'song_first')
        self.assertEqual(original,r.LIBRARY/t['visual_source'])
        for a,b in zip(r.compose({},folder,t,n,0),r.visual.title(original,classic,n)):
            np.testing.assert_array_equal(a,b)

    def test_beat_is_reveal(self):
        j=song_first.plan(dict(self.job,transition_beat=5),self.t,84,False,False)
        self.assertAlmostEqual(j['song_in'],2.2)
        with self.assertRaises(ValueError):
            song_first.plan(dict(self.job,transition_beat=1),self.t,84,False,False)

    def test_single_decode_and_no_splice(self):
        frames=120
        length=(self.n+frames)*audio.SPF
        pcm=np.full((length,2),.25,np.float32)
        with tempfile.TemporaryDirectory() as d, patch.object(audio,'read',return_value=pcm) as read:
            dest=Path(d)/'mix.wav'
            info=audio.mix(self.folder,self.t,self.job,self.n,frames,dest)
            read.assert_called_once_with(r.ROOT/'example.wav',1.25,length,False)
            self.assertEqual((info['song_start'],info['overlap_samples']),(0,0))
            with wave.open(str(dest)) as w:
                out=np.frombuffer(w.readframes(length),'<i2')
            self.assertTrue(np.all(out[:2*(self.n+2)*audio.SPF]==8192))

    def test_overlap_rejected(self):
        with self.assertRaises(ValueError):
            song_first.plan(dict(self.job,audio=dict(crossfade=.2)),self.t,84,False,True)

    def test_override(self):
        j=dict(self.job,intro=dict(text='Meri yaad kab aayi? 🍂',accent='yaad',duration=3))
        _,t,n=r.configure(j)
        self.assertEqual(n,90)
        self.assertEqual(t['selected_hook']['accent'],'yaad')
        self.assertEqual(t['selected_hook']['text'],j['intro']['text'])

    def test_protect_short_first_shot(self):
        from intro import opening
        job=dict(self.job,beats=[5/30,2.3],lyrics=[{'on':[.16]}])
        fixed=opening.protect_cuts(job,24)
        self.assertEqual(fixed['beats'],[.8,2.3])
        self.assertEqual(fixed['lyrics'],job['lyrics'])
        self.assertEqual(fixed['song_in'],job['song_in'])
        self.assertIs(opening.protect_cuts(fixed,24),fixed)
        with self.assertRaises(ValueError):
            opening.protect_cuts(dict(job,beats=[.1,.2]),24)

    def test_source_leading_blank(self):
        from intro import opening
        frames=np.full((6,4,4,3),110,dtype=np.float32)
        frames[0]=0
        self.assertEqual(opening.usable_tail(frames),4)
        frames[2]=255
        self.assertEqual(opening.usable_tail(frames),2)

    def test_flattened_cut_fallback(self):
        from intro import opening
        frames=[np.full((2,2,3),v,np.uint8) for v in [90,90,90,180,182,184]]
        fixed=list(opening.visible_frames(iter(frames),dict(opening_fix=dict(method='fade_incoming',frames=3))))
        self.assertEqual(len(fixed),len(frames))
        self.assertEqual(fixed[0][0,0,0],45)
        np.testing.assert_array_equal(fixed[3:],frames[3:])

    def test_cut_detector_ignores_caption(self):
        from intro import opening
        frames=np.zeros((14,96,54,3),np.float32)
        frames[5:,42:47,10:40]=255
        with patch.object(opening,'samples',return_value=frames):
            self.assertIsNone(opening.detect_cut('unused',85,12))
            frames[5:]=100
            self.assertEqual(opening.detect_cut('unused',85,12),90)

    def test_reveal_on_clean_shot(self):
        from intro.reveal import choose
        self.assertEqual(choose(85,72,108,24,[90,270],[90],[89]),(90,'shot'))
        self.assertEqual(choose(85,72,108,24,[82,90,270],[82],[82]),(90,'shot'))
        self.assertEqual(choose(85,72,108,24,[76,270],[76],[76]),(76,'shot'))
        self.assertEqual(choose(85,72,108,24,[270],[],[81,103]),(81,'beat'))
        self.assertEqual(choose(85,72,108,24,[270],[],[]),(85,'nominal'))

    def test_reveal_clock(self):
        from intro import reveal
        job=dict(self.job,template='intezaar-song',beats=[2],lyrics=[dict(on=[5/30,1],end=2)])
        _,t,n=r.configure(job)
        with patch.object(reveal.timing,'beats',return_value={'times':[]}):
            j,k=reveal.resolve(job,t,n)
        self.assertEqual(k,90)
        self.assertEqual(j['song_in'],job['song_in'])
        self.assertAlmostEqual(j['lyrics'][0]['on'][0],0)
        self.assertAlmostEqual(j['beats'][0]+k/30,2+n/30)
        self.assertAlmostEqual(j['duration']+k/30,4+n/30)
        self.assertEqual(reveal.resolve(j,t,k),(j,k))
        fixed=dict(job,intro={'duration':2.7})
        self.assertEqual(reveal.resolve(fixed,t,81),(fixed,81))

    def test_adapt_earlier_to_keep_first_clip(self):
        from intro import reveal
        job=dict(self.job,template='intezaar-song',beats=[.6,2.5])
        _,t,n=r.configure(job)
        with patch.object(reveal.timing,'beats',return_value={'times':[1.25+78/30]}):
            j,k=reveal.resolve(job,t,n)
        self.assertEqual(k,78)
        self.assertGreaterEqual(j['beats'][0],.8)
        self.assertAlmostEqual(j['beats'][1]+k/30,2.5+n/30)

    def test_new_job_default_and_overrides(self):
        _,t,n=r.configure({'song':'recording.wav'})
        self.assertEqual((t['id'],n,t['adaptive_frames']),('intezaar-song',85,[72,108]))
        self.assertEqual(r.signature.template_id({'main_reel':'edit.mp4'}),'intezaar-song')
        self.assertEqual(r.signature.template_id({'song':'a','template':'none'}),'none')
        self.assertEqual(r.signature.template_id({'song':'a','intro_audio':'b'}),'intezaar')
        self.assertEqual(r.signature.template_id({'song':'a','signature':{'candidates':[{}]}}),'intezaar')
        self.assertIn('lyric_reply',t['hook_styles'])

    def test_reference_hook_requires_answer(self):
        job={'song':'a','signature':dict(meaning='Tea at dawn',reel_id='fixture',
                                         candidates=[dict(style='lyric_reply') for _ in range(5)])}
        with self.assertRaisesRegex(ValueError,'signature.reply'):
            r.configure(job)
