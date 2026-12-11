"""Provider/state/render orchestration tests. All vision records are TEST FIXTURES."""
import copy
import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock,patch
from urllib.error import HTTPError

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from footage.approved_library import ApprovedFootageLibrary
from footage.config import file_hash,fingerprint,load_profile,read_json,write_json
from footage.metadata import filter_metadata
from footage.planning import build_plan
from footage.providers import CoverrProvider,PixabayProvider,ManualFootageProvider
from footage.providers.base import ProviderError,common_candidate,public_record,settings
from footage.providers.transport import HTTPClient
from footage.render_handoff import RenderHandoff,source_options
from footage.visual import REQUIRED_CHECKS
from footage.workflow import FootageWorkflow


def fixture_evidence(path,shot,out,profile,**options):
    """Hash-valid fixture evidence; never a real visual verification claim."""
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    image=out/'fixture.jpg';image.write_bytes(b'UNIT TEST, NOT IMAGE DATA')
    image_hash=file_hash(image)
    frames=[dict(id=f'{i:02}_{kind}',path=str(image),sha256=image_hash) for i in range(5) for kind in ('context','crop')]
    ev=dict(clip_path=str(path),clip_sha256=file_hash(path),shot_id=shot['id'],shot_fingerprint=shot['fingerprint'],
        source_info=dict(width=1080,height=1920,duration=10.),in_point=options.get('in_point',0.),speed=options.get('speed',1.),
        crop=options.get('crop',[0,0,1,1]),required_duration=shot['required_duration'],native_crop_width=1080,frames=frames,
        frame_sheet=dict(path=str(image),sha256=image_hash),motion_sheet=dict(path=str(image),sha256=image_hash),
        statistics=dict(luminance=.2,temperature=.03),status='unverified')
    ev['evidence_id']=fingerprint(ev);write_json(out/'evidence.json',ev)
    return ev


def fixture_review(folder,approved=True):
    ev=read_json(Path(folder)/'evidence.json')
    review=dict(evidence_id=ev['evidence_id'],clip_sha256=ev['clip_sha256'],shot_fingerprint=ev['shot_fingerprint'],
        reviewer='UNIT TEST FIXTURE, NO ACTUAL VISION',method='manual_frames',inspected_frames=[f['id'] for f in ev['frames']],
        motion_inspected=True,confidence='high',authenticity='real_world',violations=[] if approved else ['synthetic_TEST_fixture'],
        checks={k:True for k in REQUIRED_CHECKS},scores=dict(authenticity=32,reference_similarity=23,emotional_relevance=13,composition=14,framing_motion=9),
        observations={k:'UNIT TEST fixture observation' for k in load_profile()['weights']})
    write_json(Path(folder)/'review.json',review)


class FakeProvider:
    def __init__(self,name,hits=None,error=None):self.name,self.hits,self.error=name,hits or [],error;self.searches=0;self.downloads=0
    def search(self,query,attempt=0):
        self.searches+=1
        if self.error:raise self.error
        return copy.deepcopy(self.hits)
    def download(self,candidate,target):
        self.downloads+=1;target=Path(target);target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(('UNIT TEST MEDIA '+candidate['candidate_id']).encode())
        return dict(candidate,path=str(target),md5=file_hash(target,'md5'))


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='provider_workflow_test_');self.addCleanup(self.temp.cleanup)
        self.project=Path(self.temp.name)/'TestSong';self.project.mkdir()
        self.profile=load_profile();self.config=settings();self.config['search_attempts']={'pixabay':1,'coverr':1}
        brief=dict(title='UNIT TEST',duration=3.,previous_reel='previous',analysis={k:'UNIT TEST editorial fixture' for k in
            ('meaning','lyrical_context','emotional_progression','musical_intensity','nostalgia','romantic_melancholic_atmosphere','story')},
            shots=[dict(id='S01',start=0.,end=3.,lyrics='UNIT TEST lyric',emotional_intent='quiet reflection',
                scene='rain apartment window',lighting='night',palette='natural blue',perspective='inside looking out',movement='stationary',
                search_queries=['rain apartment window','rain glass home','window night rain'])])
        self.plan=build_plan(brief,self.profile);self.plan_path=self.project/'shot_plan.json';write_json(self.plan_path,self.plan)
        self.library=ApprovedFootageLibrary(Path(self.temp.name)/'approved')
        self.probe=patch('footage.workflow.probe',return_value=dict(width=1080,height=1920,duration=10.));self.probe.start();self.addCleanup(self.probe.stop)

    def candidate(self,provider='pixabay',identity='test1',**extra):
        return common_candidate(provider,identity,title='rain window',description='rain apartment window',tags='rain, window, home',
            width=1080,height=1920,duration=10.,licence='UNIT TEST licence',**extra)

    def flow(self,pixabay=None,coverr=None,handoff=None):
        self.pixabay=pixabay or FakeProvider('pixabay');self.coverr=coverr or FakeProvider('coverr')
        flow=FootageWorkflow(self.project,self.plan_path,self.profile,self.config,
            providers=dict(pixabay=self.pixabay,coverr=self.coverr),library=self.library,evidence_factory=fixture_evidence,
            audit_validator=lambda *args:None,handoff=handoff,legacy=[])
        audit=flow.directory/'library_audits/S01.json';write_json(audit,dict(unit_test=True))
        return flow

    def approve_pending(self,state,approved=True):
        for progress in state['shots'].values():
            for row in progress['candidates'].values():
                if row['status']=='AWAITING_VISUAL_VERIFICATION':fixture_review(Path(row['evidence_path']).parent,approved)

    def test_pixabay_success_never_calls_coverr(self):
        pix=FakeProvider('pixabay',[self.candidate()]);cover=FakeProvider('coverr')
        flow=self.flow(pix,cover);state,_=flow.run();self.assertEqual(state['shots']['S01']['status'],'AWAITING_VISUAL_VERIFICATION')
        self.approve_pending(state);state,summary=flow.run()
        self.assertEqual(state['shots']['S01']['status'],'APPROVED');self.assertEqual(cover.searches,0)
        self.assertEqual(summary['summary']['pixabay'],1);self.assertEqual(pix.downloads,1)

    def test_pixabay_failure_coverr_success(self):
        cover=FakeProvider('coverr',[self.candidate('coverr')]);flow=self.flow(coverr=cover)
        state,_=flow.run();self.approve_pending(state);state,summary=flow.run()
        self.assertEqual(state['shots']['S01']['status'],'APPROVED');self.assertEqual(summary['summary']['coverr'],1)

    def test_both_fail_specific_shot_missing_and_clickable_report(self):
        flow=self.flow();state,summary=flow.run()
        self.assertEqual(state['shots']['S01']['status'],'MISSING_FOOTAGE')
        item=summary['missing'][0];self.assertEqual(item['expected_filename'],'shot_01.mp4');self.assertEqual(len(item['searches']),3)
        self.assertTrue(all('/search/videos/' in q['url'] and '%20' in q['url'] for q in item['searches']))
        page=(flow.directory/'reports/missing_footage.html').read_text(encoding='utf-8')
        self.assertIn('<a href="https://www.pexels.com/search/videos/',page)
        self.assertIn('Coverr',page);self.assertIn('creator',page.lower())

    def test_manual_file_detection_validation_and_resume(self):
        flow=self.flow();flow.run();path=flow.manual.directory/'shot_01.mp4';path.write_bytes(b'MANUAL UNIT TEST')
        with flow.manual.manifest.open('w',encoding='utf-8',newline='') as handle:
            wr=csv.DictWriter(handle,fieldnames=['shot_id','filename','source_url','creator']);wr.writeheader()
            wr.writerow(dict(shot_id='S01',filename='shot_01.mp4',source_url='https://www.pexels.com/video/6316944/',creator='UNIT TEST'))
        with patch('footage.providers.manual.probe',return_value=dict(width=1080,height=1920,duration=10.)):
            state,_=flow.run();self.assertEqual(state['shots']['S01']['status'],'AWAITING_VISUAL_VERIFICATION')
            self.approve_pending(state)
            restarted=self.flow();state,summary=restarted.run()
        self.assertEqual(state['shots']['S01']['status'],'APPROVED');self.assertEqual(summary['summary']['manual'],1)
        self.assertEqual(self.pixabay.searches,0);self.assertEqual(self.coverr.searches,0)

    def test_unsuitable_manual_resolution_rejected(self):
        flow=self.flow();flow.run();(flow.manual.directory/'shot_01.mp4').write_bytes(b'LOW RES UNIT TEST')
        with flow.manual.manifest.open('w',encoding='utf-8',newline='') as handle:
            handle.write('shot_id,filename,source_url,creator\nS01,shot_01.mp4,https://www.pexels.com/video/6316944/,UNIT TEST\n')
        with patch('footage.providers.manual.probe',return_value=dict(width=320,height=568,duration=10.)), \
             patch('footage.workflow.probe',return_value=dict(width=320,height=568,duration=10.)):
            state,_=flow.run()
        self.assertEqual(state['shots']['S01']['status'],'REJECTED')
        self.assertIn('insufficient_native',state['shots']['S01']['manual_failure'])

    def test_replaced_approved_manual_file_gets_new_review(self):
        flow=self.flow();flow.run();path=flow.manual.directory/'shot_01.mp4';path.write_bytes(b'FIRST MANUAL UNIT TEST')
        flow.manual.manifest.write_text('shot_id,filename,source_url,creator\nS01,shot_01.mp4,https://www.pexels.com/video/6316944/,UNIT TEST\n',encoding='utf-8')
        with patch('footage.providers.manual.probe',return_value=dict(width=1080,height=1920,duration=10.)):
            state,_=flow.run();self.approve_pending(state);state,_=flow.run()
            self.assertEqual(state['shots']['S01']['status'],'APPROVED')
            saved=list(self.library.entries().values())[0]['path']
            path.write_bytes(b'REPLACED MANUAL UNIT TEST')
            state,_=flow.run()
        self.assertEqual(state['shots']['S01']['status'],'AWAITING_VISUAL_VERIFICATION')
        self.assertIsNone(state['shots']['S01']['selected'])
        self.assertEqual(Path(saved).read_bytes(),b'FIRST MANUAL UNIT TEST')

    def test_visual_rejection_triggers_coverr_not_lower_threshold(self):
        pix=FakeProvider('pixabay',[self.candidate()]);cover=FakeProvider('coverr',[self.candidate('coverr')])
        flow=self.flow(pix,cover);state,_=flow.run();self.approve_pending(state,False)
        state,_=flow.run();self.assertEqual(cover.searches,1)
        self.assertEqual(state['shots']['S01']['status'],'AWAITING_VISUAL_VERIFICATION');self.assertEqual(self.profile['acceptance_threshold'],80)

    def test_rate_limit_is_technical_failure_and_falls_back(self):
        pix=FakeProvider('pixabay',error=ProviderError('pixabay','rate_limited',429,1234))
        flow=self.flow(pix);state,summary=flow.run()
        self.assertEqual(state['shots']['S01']['attempts']['pixabay'][0]['outcome'],'technical_error')
        self.assertIn('technical failures: rate_limited',summary['missing'][0]['reason'])

    def test_restart_preserves_success_and_does_not_download_again(self):
        pix=FakeProvider('pixabay',[self.candidate()]);flow=self.flow(pix)
        state,_=flow.run();self.approve_pending(state);flow.run()
        replacement=FakeProvider('pixabay',error=AssertionError('must not search'))
        restarted=self.flow(replacement);state,_=restarted.run()
        self.assertEqual(state['shots']['S01']['status'],'APPROVED');self.assertEqual(replacement.searches,0)

    def test_legacy_state_adopts_snapshot_without_reselecting(self):
        pix=FakeProvider('pixabay',[self.candidate()]);flow=self.flow(pix)
        state,_=flow.run();self.approve_pending(state);state,_=flow.run()
        selected=state['shots']['S01']['selected']['candidate_id']
        state.pop('configuration_snapshot_id');state.pop('configuration_version');flow.save(state)
        state,_=self.flow(FakeProvider('pixabay',error=AssertionError('must not search'))).run()
        self.assertEqual(state['shots']['S01']['selected']['candidate_id'],selected)
        self.assertIn('legacy_configuration_adoption',state)

    def test_equal_visual_scores_use_same_id_order_as_ranking(self):
        pix=FakeProvider('pixabay',[self.candidate(identity='z'),self.candidate(identity='a')])
        flow=self.flow(pix);state,_=flow.run();self.approve_pending(state);state,_=flow.run()
        self.assertEqual(state['shots']['S01']['selected']['candidate_id'],'pixabay:a')

    def test_approved_library_reuse_has_no_network_download(self):
        flow=self.flow(FakeProvider('pixabay',[self.candidate()]));state,_=flow.run();self.approve_pending(state);flow.run()
        # New project state, same editorial shot. Fresh review still required.
        project2=Path(self.temp.name)/'NextSong';project2.mkdir()
        second=FootageWorkflow(project2,self.plan_path,self.profile,self.config,providers={'pixabay':Mock(),'coverr':Mock()},
            library=self.library,evidence_factory=fixture_evidence,legacy=[])
        state,_=second.run();self.assertEqual(state['shots']['S01']['status'],'AWAITING_VISUAL_VERIFICATION')
        second.providers['pixabay'].search.assert_not_called()
        self.assertTrue(next(iter(state['shots']['S01']['candidates'].values()))['candidate']['approved_library'])

    def test_missing_library_audit_blocks_network(self):
        flow=self.flow();(flow.directory/'library_audits/S01.json').unlink()
        state,_=flow.run();self.assertEqual(state['shots']['S01']['status'],'PENDING');self.assertEqual(self.pixabay.searches,0)

    def test_missing_second_shot_preserves_first_approval_across_restart(self):
        brief=copy.deepcopy(self.plan);brief['duration']=6.
        second=copy.deepcopy(brief['shots'][0]);second.update(id='S02',start=3.,end=6.,scene='empty residential street',
            search_queries=['residential street night','empty road lamps','quiet lane evening'])
        brief['shots'].append(second);self.plan=build_plan(brief,self.profile);write_json(self.plan_path,self.plan)
        pix=FakeProvider('pixabay',[self.candidate()]);flow=self.flow(pix)
        write_json(flow.directory/'library_audits/S02.json',{'unit_test':True})
        state,_=flow.run();self.assertEqual(state['shots']['S02']['status'],'MISSING_FOOTAGE')
        self.approve_pending(state);state,summary=flow.run()
        self.assertEqual(state['shots']['S01']['status'],'APPROVED');self.assertEqual(summary['summary']['completion_percentage'],50.)
        before=pix.searches;flow.run();self.assertEqual(pix.searches,before)

    def test_unknown_visual_review_never_triggers_next_provider(self):
        pix=FakeProvider('pixabay',[self.candidate()]);cover=FakeProvider('coverr')
        flow=self.flow(pix,cover);state,_=flow.run()
        flow.run();self.assertEqual(pix.searches,1);self.assertEqual(cover.searches,0)

    def test_changed_review_revokes_cached_approval(self):
        pix=FakeProvider('pixabay',[self.candidate()]);cover=FakeProvider('coverr',[self.candidate('coverr')])
        flow=self.flow(pix,cover);state,_=flow.run();self.approve_pending(state);state,_=flow.run()
        row=next(iter(state['shots']['S01']['candidates'].values()))
        fixture_review(Path(row['evidence_path']).parent,False)
        state,_=flow.run();self.assertEqual(state['shots']['S01']['status'],'AWAITING_VISUAL_VERIFICATION')
        self.assertEqual(cover.searches,1)

    def test_manual_replacement_cannot_modify_preserved_approved_library(self):
        manual_file=self.project/'manual.mp4';manual_file.write_bytes(b'ORIGINAL MANUAL UNIT TEST')
        candidate=self.candidate('manual');candidate['path']=str(manual_file)
        shot=self.plan['shots'][0];ev=fixture_evidence(manual_file,shot,self.project/'review',self.profile)
        fixture_review(self.project/'review')
        from footage.ranking import evaluate
        row=evaluate(candidate,shot,self.profile,ev,read_json(self.project/'review/review.json'))
        entry=self.library.add(row,shot,self.project.name)
        manual_file.write_bytes(b'REPLACED MANUAL UNIT TEST')
        self.assertEqual(Path(entry['path']).read_bytes(),b'ORIGINAL MANUAL UNIT TEST')

    def test_no_render_until_all_shots_and_sequence_approved(self):
        handoff=Mock();handoff.continue_if_ready.side_effect=lambda project,plan,state,profile:state['render'].update(status='TEST_READY' if all(s['status']=='APPROVED' for s in state['shots'].values()) else 'TEST_BLOCKED')
        flow=self.flow(FakeProvider('pixabay',[self.candidate()]),handoff=handoff)
        state,_=flow.run();self.assertEqual(state['render']['status'],'TEST_BLOCKED')
        self.approve_pending(state);state,_=flow.run();self.assertEqual(state['render']['status'],'TEST_READY')
        # Exercise actual RenderHandoff with the fully validated selection.
        launcher=Mock(return_value=12345);bridge=RenderHandoff(launcher,lambda:False,lambda *args:True)
        state['render']={};bridge.continue_if_ready(self.project,self.plan,state,self.profile)
        self.assertEqual(state['render']['status'],'AWAITING_SEQUENCE_REVIEW');launcher.assert_not_called()
        seq=read_json(flow.directory/'reports/sequence.json');editorial=seq['editorial_review_template']
        editorial['reviewer']='UNIT TEST';editorial['checks']={k:True for k in editorial['checks']}
        editorial['notes']={k:'UNIT TEST fixture comparison' for k in editorial['notes']}
        write_json(flow.directory/'sequence_review.json',editorial)
        renderer=Path(self.temp.name)/'engine/render_fixture.py';renderer.parent.mkdir()
        renderer.write_text('P='+repr(str(self.project))+'\nSHOTS=[(0,"01_test.mp4",0.,1.,.5,1.)]\n'
            'W,H,FPS=1080,1920,30\nnp.random.default_rng(7)\nap.add_argument("--look",default="moody_cinema")\n'
            'ENCODER=["-c:v","libx264","-b:v","9M","-maxrate","12M","-bufsize","18M","-g","60","-preset","slow","-tune","film","-profile:v","high","-level","4.2","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k"]\n'
            'PASS1=["-pass","1","-f","null"]\nPASS2=["-pass","2","-movflags","+faststart"]\n'
            '# AST/launcher UNIT TEST ONLY, never executed as a real renderer',encoding='utf-8')
        import subprocess
        subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t','3',
            '-c:a','pcm_s16le','-f','wav',str(self.project/'song.mp3')],capture_output=True,check=True)
        contract=dict(renderer=str(renderer),renderer_sha256=file_hash(renderer),plan_fingerprint=fingerprint(self.plan),
            project=str(self.project),audio_sha256=file_hash(self.project/'song.mp3'),shots=[[0,'01_test.mp4',0.,1.,.5,1.]],
            output=str(Path(self.temp.name)/'output'/self.project.name/'test_output.mp4'))
        write_json(flow.directory/'render.json',contract)
        with patch('footage.render_handoff.ROOT',Path(self.temp.name)):
            bridge.continue_if_ready(self.project,self.plan,state,self.profile);self.assertEqual(launcher.call_count,1)
            inputs=read_json(flow.directory/'render_inputs.json')
            self.assertEqual(inputs['frame_count'],90);self.assertEqual(inputs['random_seed'],7)
            self.assertEqual(inputs['shots'][0]['candidate_id'],state['shots']['S01']['selected']['candidate_id'])
            bridge.continue_if_ready(self.project,self.plan,state,self.profile);self.assertEqual(launcher.call_count,1)


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='provider_transport_test_');self.addCleanup(self.temp.cleanup)
        self.config=settings();self.db=Path(self.temp.name)/'cache.sqlite3'

    def response(self,payload,headers=None):
        response=io.BytesIO(json.dumps(payload).encode());response.headers=headers or {};return response

    def test_quota_shared_between_restarted_clients(self):
        config=copy.deepcopy(self.config);config['limits']['coverr']['requests']=1
        client=HTTPClient(config,self.db,opener=Mock(return_value=self.response({'hits':[]})),now=lambda:1000.)
        client.get_json('coverr','https://api.coverr.co/videos',{'query':'one'})
        restarted=HTTPClient(config,self.db,opener=Mock(side_effect=AssertionError('quota must block')),now=lambda:1000.)
        with self.assertRaises(ProviderError):restarted.get_json('coverr','https://api.coverr.co/videos',{'query':'two'})

    def test_identical_concurrent_requests_do_not_duplicate_api_call(self):
        second_opener=Mock(side_effect=AssertionError('duplicate API request'))
        second=HTTPClient(self.config,self.db,opener=second_opener)
        seen=[]
        def first_open(*args,**kwargs):
            try:second.get_json('coverr','https://api.coverr.co/videos',{'query':'same'})
            except ProviderError as error:seen.append(error.kind)
            return self.response({'hits':[]})
        first=HTTPClient(self.config,self.db,opener=first_open)
        first.get_json('coverr','https://api.coverr.co/videos',{'query':'same'})
        second.get_json('coverr','https://api.coverr.co/videos',{'query':'same'})
        self.assertEqual(seen,['cache_request_in_progress']);second_opener.assert_not_called()

    def test_24_hour_cache_survives_restart_without_request(self):
        opener=Mock(return_value=self.response({'hits':[{'id':1}]}))
        client=HTTPClient(self.config,self.db,opener=opener,now=lambda:1000.)
        client.get_json('pixabay','https://pixabay.com/api/videos/',{'key':'UNIT_TEST_KEY','q':'rain'})
        restarted=HTTPClient(self.config,self.db,opener=Mock(side_effect=AssertionError('must use cache')),now=lambda:1100.)
        self.assertEqual(restarted.get_json('pixabay','https://pixabay.com/api/videos/',{'key':'UNIT_TEST_KEY','q':'rain'})['hits'][0]['id'],1)
        self.assertEqual(opener.call_count,1)
        self.assertNotIn(b'UNIT_TEST_KEY',self.db.read_bytes())

    def test_limited_retry_and_secret_safe_errors(self):
        opener=Mock(side_effect=[HTTPError('https://example/?key=UNIT_TEST_SECRET',503,'x',{},None),self.response({'hits':[]})])
        sleep=Mock();client=HTTPClient(self.config,self.db,opener=opener,sleep=sleep)
        client.get_json('pixabay','https://pixabay.com/api/videos/',{'key':'UNIT_TEST_SECRET','q':'rain'})
        self.assertEqual(opener.call_count,2);self.assertEqual(sleep.call_count,1)

    def test_429_honors_retry_after_without_long_wait(self):
        opener=Mock(side_effect=HTTPError('https://example/?key=UNIT_TEST_SECRET',429,'x',{'Retry-After':'120'},None))
        sleep=Mock();client=HTTPClient(self.config,self.db,opener=opener,now=lambda:1000.,sleep=sleep)
        with self.assertRaises(ProviderError) as raised:client.get_json('coverr','https://api.coverr.co/videos')
        self.assertEqual(raised.exception.retry_at,1120.);sleep.assert_not_called()
        with self.assertRaises(ProviderError):client.get_json('coverr','https://api.coverr.co/videos',{'query':'other'})
        self.assertEqual(opener.call_count,1)

    def test_coverr_filters_and_premium_ai_rejection(self):
        client=Mock();client.now.return_value=1000.
        client.get_json.return_value={'hits':[dict(id='TEST',title='rain window',tags=['rain','window'],duration=10,max_width=1080,max_height=1920,
            is_ai_generated=True,is_premium=True,urls={'mp4_download':'https://storage.coverr.co/test/download?token=SECRET'})]}
        with patch('footage.providers.coverr.api_key',return_value='TEST_KEY'):
            results=CoverrProvider(client,self.config).search('rain window')
        call=client.get_json.call_args
        self.assertIn('is_premium:false',call.args[2]['filter']);self.assertIn('-is_ai_generated:true',call.args[2]['filter'])
        self.assertIn('is_vertical:true',call.args[2]['filter']);self.assertEqual(call.kwargs['headers'],{'x-api-key':'TEST_KEY'})
        decision=filter_metadata(results[0],dict(required_duration=3.,search_queries=['rain window']),load_profile())
        self.assertIn('provider_ai_generated_flag',decision['reasons']);self.assertIn('premium_footage_not_available_on_free_access',decision['reasons'])
        self.assertNotIn('token=SECRET',json.dumps(public_record(results[0])))

    def test_pixabay_film_only_and_common_schema(self):
        client=Mock();client.get_json.return_value={'hits':[dict(id=1,duration=10,tags='rain, window',user='UNIT TEST',
            videos={'large':dict(url='https://cdn.pixabay.com/test.mp4',width=1080,height=1920)})]}
        with patch('footage.providers.pixabay.api_key',return_value='TEST_KEY'):items=PixabayProvider(client,self.config).search('rain window')
        self.assertEqual(client.get_json.call_args.args[2]['video_type'],'film')
        self.assertEqual(items[0]['orientation'],'vertical');self.assertEqual(items[0]['visual_verification_status'],'unverified')
        self.assertIsNone(items[0]['quality_score']);self.assertIn('attribution_requirements',items[0])


class ActualMediaTests(unittest.TestCase):
    def test_manual_probe_reads_actual_first_stream_not_filename(self):
        import subprocess
        with tempfile.TemporaryDirectory(prefix='manual_probe_test_') as temp:
            provider=ManualFootageProvider(temp)
            target=Path(temp)/'shot_01.mp4'
            subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=black:s=320x568:r=2:d=1',
                '-f','lavfi','-i','color=c=blue:s=1080x1920:r=2:d=1','-map','0:v:0','-map','1:v:0',
                '-c:v','libx264','-preset','ultrafast','-threads','2',str(target)],check=True,capture_output=True)
            provider.manifest.write_text('shot_id,filename,source_url,creator\nS01,shot_01.mp4,https://www.pexels.com/video/6316944/,UNIT TEST\n',encoding='utf-8')
            candidate=provider.find(dict(id='S01',scene='UNIT TEST synthetic media for probing only'),0)
            self.assertEqual((candidate['width'],candidate['height']),(320,568))
            self.assertIn('insufficient_native_9:16_resolution',filter_metadata(candidate,dict(required_duration=.5,search_queries=['test clip']),load_profile())['reasons'])

    def test_existing_renderer_shots_can_be_read_without_import_or_change(self):
        import ast
        from footage.config import ROOT
        from footage.render_handoff import inspect_renderer
        renderer=ROOT/'engine/render_phirse.py';before=file_hash(renderer)
        tree=ast.parse(renderer.read_text(encoding='utf-8'))
        shot_node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SHOTS' for t in n.targets))
        shots=ast.literal_eval(shot_node.value)
        plan=dict(shots=[dict(start=s[0]) for s in shots])
        _,contract_shots=inspect_renderer(ROOT/'input/PhirSeJaaneWala',plan,renderer)
        self.assertEqual(contract_shots,[list(s) for s in shots]);self.assertEqual(file_hash(renderer),before)

    def test_declared_custom_crop_contract_is_blocked(self):
        from footage.render_handoff import inspect_renderer
        with tempfile.TemporaryDirectory(prefix='custom_crop_test_') as temp:
            root=Path(temp);renderer=root/'engine/render_test.py';renderer.parent.mkdir()
            project=root/'input/Song';project.mkdir(parents=True)
            renderer.write_text('P='+repr(str(project))+'\nSHOTS=[(0,"test.mp4",0,1,.5,1)]\nCROP_OVERRIDES={0:[0,0,1,1]}',encoding='utf-8')
            with patch('footage.render_handoff.ROOT',root),self.assertRaises(ValueError):
                inspect_renderer(project,dict(shots=[dict(start=0)]),renderer)

    def test_library_updater_preserves_new_provider_and_manual_sources(self):
        import contextlib
        import build_library
        with tempfile.TemporaryDirectory(prefix='library_provider_test_') as temp:
            root=Path(temp);inp=root/'input';lib=root/'library';source=inp/'UNIT_TEST/footage/coverr/coverr_UNIT_TEST.mp4'
            source.parent.mkdir(parents=True);source.write_bytes(b'COVERR UNIT TEST BYTES')
            manual=inp/'UNIT_TEST/footage/manual/shot_01.mp4';manual.parent.mkdir();manual.write_bytes(b'MANUAL UNIT TEST BYTES')
            old=lib/'other/preserved.mp4';old.parent.mkdir(parents=True);old.write_bytes(b'PRESERVED UNIT TEST BYTES')
            row=dict(theme='other',file='other/preserved.mp4',what='preserved',status='candidate',used_in='',size='1080x1920',seconds=10.,
                source='',author='',licence='',search='',tags='',from_song='',md5=file_hash(old,'md5'))
            with (lib/'catalog.csv').open('w',encoding='utf-8-sig',newline='') as handle:
                writer=csv.DictWriter(handle,fieldnames=list(row));writer.writeheader();writer.writerow(row)
            candidates={}
            for provider,path,url in [('coverr',source,'https://api.coverr.co/videos/UNIT_TEST'),('manual',manual,'https://www.pexels.com/video/6316944/')]:
                candidates[provider]=dict(candidate=dict(path=str(path),source_id=provider+':UNIT_TEST',md5=file_hash(path,'md5'),
                    source_url=url,author='UNIT TEST',licence='UNIT TEST',tags='rain',title='rain window'))
            write_json(inp/'UNIT_TEST/footage/progress.json',dict(shots={'S01':dict(candidates=candidates)}))
            with patch.multiple(build_library,ROOT=str(root),INP=str(inp),LIB=str(lib)), \
                 patch.object(build_library,'probe',return_value=(1080,1920,10.)),patch.object(build_library,'sheets'),contextlib.redirect_stdout(io.StringIO()):
                build_library.main()
            with (lib/'catalog.csv').open(encoding='utf-8-sig') as handle:rows=list(csv.DictReader(handle))
            self.assertEqual(len(rows),3)
            self.assertTrue(any('coverrUNIT_TEST' in r['file'] for r in rows))
            self.assertEqual(old.read_bytes(),b'PRESERVED UNIT TEST BYTES')
            self.assertTrue(source.exists() and manual.exists())


if __name__=='__main__':unittest.main()
