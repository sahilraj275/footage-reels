"""Selection regressions. Fixtures are synthetic test records, not visual reviews."""
import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from footage.config import file_hash, fingerprint, load_profile, write_json
from footage.metadata import best_rendition, filter_metadata, normalize_pixabay
from footage.planning import build_plan
from footage.ranking import evaluate, rank_evaluations, sequence_check
from footage.sourcing import candidate_url_allowed, fetch_candidates, pixabay_search, validate_library_gap
from footage.visual import REQUIRED_CHECKS, crop_box, validate_review


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='footage_test_')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.profile = load_profile()
        self.brief = dict(title='test', duration=3., previous_reel='previous', analysis={k:'editorial test fixture' for k in
            ('meaning','lyrical_context','emotional_progression','musical_intensity','nostalgia',
             'romantic_melancholic_atmosphere','story')}, shots=[dict(id='S01',start=0.,end=3.,lyrics='test lyrics',
             emotional_intent='quiet longing',scene='moon residential rooftop',lighting='night',palette='natural grey',
             perspective='looking up',movement='stationary',
             search_queries=['moon rooftop night','moon residential wires','moon house roof'])])
        self.plan = build_plan(self.brief, self.profile)
        self.shot = self.plan['shots'][0]
        self.candidate = dict(candidate_id='test:1',source_id='test:1',provider='library',width=1920,height=3840,
                              duration=10.,tags='moon, sky, stars, house, wires',description='natural residential view',
                              ai_flag=None,watermarked=None,prior_reels=[])

    def bundle(self, score=90):
        clip=self.folder/'clip.mp4'; clip.write_bytes(b'not video: unit test bytes')
        photo=self.folder/'frame.jpg'; photo.write_bytes(b'not image: unit test bytes')
        sha=file_hash(photo)
        frames=[dict(id=f'{i:02}_{kind}',path=str(photo),sha256=sha) for i in range(5) for kind in ('context','crop')]
        evidence=dict(clip_path=str(clip),clip_sha256=file_hash(clip),shot_id=self.shot['id'],
            shot_fingerprint=self.shot['fingerprint'], source_info=dict(width=1920,height=3840,duration=10.),
            in_point=0.,speed=1.,required_duration=3.,native_crop_width=1920,frames=frames,
            motion_sheet=dict(path=str(photo),sha256=sha),frame_sheet=dict(path=str(photo),sha256=sha),
            statistics=dict(luminance=.2,temperature=.02),status='unverified')
        evidence['evidence_id']=fingerprint(evidence)
        review=dict(evidence_id=evidence['evidence_id'],clip_sha256=evidence['clip_sha256'],
            shot_fingerprint=self.shot['fingerprint'],reviewer='UNIT TEST FIXTURE',method='manual_frames',
            inspected_frames=[f['id'] for f in frames], motion_inspected=True,confidence='high',authenticity='real_world',
            violations=[],checks={k:True for k in REQUIRED_CHECKS},
            scores={k:v*score/100 for k,v in self.profile['weights'].items()},
            observations={k:'unit test observation fixture' for k in self.profile['weights']})
        self.candidate['path']=str(clip)
        return evidence, review

    def test_metadata_never_assigns_visual_score(self):
        result=filter_metadata(self.candidate,self.shot,self.profile)
        self.assertEqual(result['status'],'eligible_unverified')
        self.assertIsNone(result['visual_score'])

    def test_broad_moon_sky_stars_and_lunar_not_banned(self):
        self.candidate['tags']='moon, lunar, sky, stars, woman on balcony'
        self.assertFalse(filter_metadata(self.candidate,self.shot,self.profile)['reasons'])

    def test_manual_string_flags_and_nonfinite_metadata(self):
        self.candidate.update(ai_flag='true',width=float('nan'),duration=float('inf'))
        reasons=filter_metadata(self.candidate,self.shot,self.profile)['reasons']
        self.assertIn('provider_ai_generated_flag',reasons)
        self.assertIn('insufficient_native_9:16_resolution',reasons)
        self.assertIn('insufficient_duration',reasons)

    def test_explicit_ai_flag_cannot_be_hidden_by_null_alias(self):
        self.candidate.update(ai_flag=None,isAiGenerated=True)
        self.assertIn('provider_ai_generated_flag',filter_metadata(self.candidate,self.shot,self.profile)['reasons'])

    def test_ai_flag_rejected_even_when_film_keyword_match(self):
        for flag in (True,'true',1,'yes'):
            raw=dict(id=1,duration=10,tags='moon house',isAiGenerated=flag,videos={})
            candidate=normalize_pixabay(raw)
            self.assertIn('provider_ai_generated_flag',filter_metadata(candidate,self.shot,self.profile)['reasons'])

    def test_prohibited_content_is_hard_rejection(self):
        for tags in ('moon galaxy','rooftop drone','sky time-lapse','rain cgi','lamp black background','sky motion graphics'):
            self.candidate['tags']=tags
            self.assertTrue(filter_metadata(self.candidate,self.shot,self.profile)['reasons'],tags)

    def test_resolution_and_actual_duration(self):
        self.candidate.update(width=1920,height=1080,duration=2.)
        reasons=filter_metadata(self.candidate,self.shot,self.profile)['reasons']
        self.assertIn('insufficient_native_9:16_resolution',reasons)
        self.assertIn('insufficient_duration',reasons)
        self.candidate.update(width=3840,height=2160,duration=300.)
        self.assertFalse(filter_metadata(self.candidate,self.shot,self.profile)['reasons'])

    def test_previous_reel_and_duplicates(self):
        self.candidate['prior_reels']=['previous']
        self.assertIn('used_in_immediately_previous_reel',filter_metadata(self.candidate,self.shot,self.profile,'previous')['reasons'])
        self.assertIn('duplicate_source_or_bytes',filter_metadata(self.candidate,self.shot,self.profile,seen_ids=['test:1'])['reasons'])

    def test_rendition_uses_crop_not_provider_name(self):
        variants=dict(large=dict(url='x',width=1920,height=1080),small=dict(url='x',width=2160,height=3840))
        self.assertEqual(best_rendition(dict(videos=variants))['height'],3840)

    def test_queries_are_editorial_and_variable(self):
        self.brief['shots'][0]['search_queries']=['sea waves dusk','waves sandy shore','ocean beach evening']
        plan=build_plan(self.brief,self.profile)
        self.assertEqual(plan['shots'][0]['search_queries'][0],'sea waves dusk')
        self.brief['shots'][0]['search_queries']=['loneliness','broken heart','sadness']
        with self.assertRaises(ValueError): build_plan(self.brief,self.profile)

    def test_missing_analysis_bad_timeline_and_watermark(self):
        for mutation in ('analysis','timeline','watermark'):
            brief=copy.deepcopy(self.brief)
            if mutation=='analysis': del brief['analysis']['meaning']
            if mutation=='timeline': brief['shots'][0]['end']=float('nan')
            if mutation=='watermark': brief['shots'][0]['lyric_region']=[.1,.6,.9,.9]
            with self.assertRaises(ValueError): build_plan(brief,self.profile)

    def test_crops_preserve_geometry(self):
        _,width=crop_box(3840,2160)
        self.assertEqual(width,1215)
        with self.assertRaises(ValueError): crop_box(1920,1080,[0,0,1,1])

    def test_no_review_is_unverified(self):
        self.assertEqual(evaluate(self.candidate,self.shot,self.profile)['status'],'unverified')

    def test_exact_threshold_and_configurable_threshold(self):
        ev,review=self.bundle(80)
        self.assertEqual(evaluate(self.candidate,self.shot,self.profile,ev,review)['status'],'eligible_for_selection')
        self.profile['acceptance_threshold']=81
        self.assertEqual(evaluate(self.candidate,self.shot,self.profile,ev,review)['status'],'rejected')

    def test_strict_visual_violation_beats_perfect_score(self):
        ev,review=self.bundle(100);review['violations']=['suspected_synthetic_oversized_moon']
        result=evaluate(self.candidate,self.shot,self.profile,ev,review)
        self.assertEqual(result['status'],'rejected');self.assertEqual(result['score'],100)

    def test_unknown_authenticity_and_missing_motion_block(self):
        ev,review=self.bundle();review.update(authenticity='uncertain',motion_inspected=False)
        self.assertEqual(evaluate(self.candidate,self.shot,self.profile,ev,review)['status'],'unverified')

    def test_missing_context_and_nan_scores_block(self):
        ev,review=self.bundle();review['inspected_frames']=[];review['scores']['authenticity']=float('nan')
        errors=validate_review(ev,review,self.shot,self.profile)
        self.assertIn('inspect_all_context_and_crop_frames',errors)
        self.assertIn('invalid_score:authenticity',errors)

    def test_changed_clip_crop_or_shot_invalidates_review(self):
        ev,review=self.bundle();ev['crop']=[.1,0,.9,1]
        self.assertIn('evidence_manifest_changed',validate_review(ev,review,self.shot,self.profile))
        ev,review=self.bundle();Path(ev['clip_path']).write_bytes(b'changed')
        self.assertTrue(any('changed_evidence_file' in e for e in validate_review(ev,review,self.shot,self.profile)))
        ev,review=self.bundle();shot=copy.deepcopy(self.shot);shot['fingerprint']='changed'
        self.assertIn('evidence_for_different_shot',validate_review(ev,review,shot,self.profile))

    def test_candidate_bytes_must_match_evidence(self):
        ev,review=self.bundle();other=self.folder/'other.mp4';other.write_bytes(b'other')
        self.candidate['path']=str(other)
        self.assertEqual(evaluate(self.candidate,self.shot,self.profile,ev,review)['status'],'unverified')

    def test_reference_cannot_be_used_as_approved_source(self):
        ev,review=self.bundle();ev['status']='benchmark_only'
        self.assertEqual(evaluate(self.candidate,self.shot,self.profile,ev,review)['status'],'rejected')

    def test_rank_does_not_trust_stored_status_or_score(self):
        ev,review=self.bundle(70)
        row=evaluate(self.candidate,self.shot,self.profile,ev,review)
        row.update(status='eligible_for_selection',score=100)
        result=rank_evaluations(self.plan,[row],self.profile)
        self.assertEqual(result['gaps'],['S01'])

    def test_sequence_requires_real_editorial_record(self):
        ev,review=self.bundle();row=evaluate(self.candidate,self.shot,self.profile,ev,review)
        result=sequence_check(self.plan,[row],self.profile)
        self.assertEqual(result['status'],'blocked')
        editorial=result['editorial_review_template'];editorial['reviewer']='UNIT TEST FIXTURE'
        editorial['checks']={k:True for k in editorial['checks']}
        editorial['notes']={k:'unit test editorial fixture' for k in editorial['notes']}
        self.assertEqual(sequence_check(self.plan,[row],self.profile,editorial)['status'],'ready_for_user_clip_approval')

    def test_sequence_missing_or_duplicate_shots_block(self):
        ev,review=self.bundle();row=evaluate(self.candidate,self.shot,self.profile,ev,review)
        self.assertEqual(sequence_check(self.plan,[],self.profile)['status'],'blocked')
        self.assertEqual(sequence_check(self.plan,[row,row],self.profile)['status'],'blocked')

    def test_high_scoring_sequence_exposure_jump_requires_resolution(self):
        self.brief['duration']=6.
        second=copy.deepcopy(self.brief['shots'][0]);second.update(id='S02',start=3.,end=6.)
        self.brief['shots'].append(second);self.plan=build_plan(self.brief,self.profile)
        ev,review=self.bundle(95);first=evaluate(self.candidate,self.shot,self.profile,ev,review)
        self.shot=self.plan['shots'][1]
        ev,review=self.bundle(95);ev['statistics']['luminance']=.9
        ev['evidence_id']=fingerprint({k:v for k,v in ev.items() if k!='evidence_id'})
        review['evidence_id']=ev['evidence_id']
        self.candidate.update(candidate_id='test:2',source_id='test:2')
        second=evaluate(self.candidate,self.shot,self.profile,ev,review)
        report=sequence_check(self.plan,[first,second],self.profile)
        self.assertTrue(any(w.startswith('luminance_jump') for w in report['warnings']))
        editorial=report['editorial_review_template'];editorial['reviewer']='UNIT TEST'
        editorial['checks']={k:True for k in editorial['checks']}
        editorial['notes']={k:'unit test' for k in editorial['notes']}
        self.assertEqual(sequence_check(self.plan,[first,second],self.profile,editorial)['status'],'blocked')
        editorial['warning_resolutions']={w:'unit test: replace or explicitly justify' for w in report['warnings']}
        self.assertEqual(sequence_check(self.plan,[first,second],self.profile,editorial)['status'],'ready_for_user_clip_approval')

    def test_library_gap_audit_cannot_be_empty_or_stale(self):
        current=dict(shot_id='S01',shot_fingerprint='fp',catalog_sha256='hash',profile_fingerprint='profile',
                     required_sheets=[dict(sha256='sheet')],required_candidate_ids=['test:1'])
        with patch('footage.sourcing.scout_library',return_value=dict(audit_template=current)):
            with self.assertRaises(ValueError): validate_library_gap({},self.plan,self.shot,self.profile)
            audit=dict(**current,reviewer='UNIT TEST',library_sufficient=False,gap_reason='no matching perspective',
                       inspected_sheets=['sheet'],candidates_reviewed={'test:1':'wrong perspective; inspected frames'})
            validate_library_gap(audit,self.plan,self.shot,self.profile)
            audit['library_sufficient']=True
            with self.assertRaises(ValueError): validate_library_gap(audit,self.plan,self.shot,self.profile)

    def test_keyless_cached_search(self):
        cache=self.folder/'cache';cache.mkdir()
        parameters=dict(q='moon wires',per_page=30,safesearch='true',order='popular',video_type='film')
        write_json(cache/(fingerprint(parameters)+'.json'),dict(hits=[dict(id=123)]))
        with patch('footage.sourcing.pixabay_key',side_effect=AssertionError('must not read key')):
            self.assertEqual(pixabay_search('moon wires',30,cache),[dict(id=123)])

    def test_api_failure_does_not_expose_keyed_url(self):
        from urllib.error import HTTPError
        error=HTTPError('https://example.invalid/?key=UNIT_TEST_TOKEN',429,'rate limit',{},None)
        with patch('footage.sourcing.pixabay_key',return_value='UNIT_TEST_TOKEN'), \
             patch('urllib.request.urlopen',side_effect=error):
            with self.assertRaises(ValueError) as raised:
                pixabay_search('uncached unique test query',30,self.folder/'cache')
        self.assertIn('429',str(raised.exception))
        self.assertNotIn('UNIT_TEST_TOKEN',str(raised.exception))

    def test_media_url_allowlist(self):
        self.assertTrue(candidate_url_allowed('https://cdn.pixabay.com/a.mp4'))
        for url in ['http://cdn.pixabay.com/a','https://pixabay.com.evil.example/a','file:///test']:
            self.assertFalse(candidate_url_allowed(url))

    def test_fetch_deduplicates_before_download_and_rejects_ai(self):
        raw=dict(id=123,duration=10,tags='moon house wires',isAiGenerated=True,
                 videos=dict(large=dict(url='https://cdn.pixabay.com/test',width=2160,height=3840)))
        with patch('footage.sourcing.validate_library_gap'),patch('footage.sourcing.library_candidates',return_value=[]), \
             patch('footage.sourcing.pixabay_search',return_value=[raw,raw]),patch('urllib.request.urlopen',side_effect=AssertionError('no download')):
            report=fetch_candidates(self.plan,self.shot,self.profile,{},self.shot['search_queries'],30,5,self.folder)
            self.assertEqual(report['candidates'],[]);self.assertTrue(report['gap_remaining'])
        log=(self.folder/'footage_decisions.jsonl').read_text()
        self.assertIn('provider_ai_generated_flag',log);self.assertIn('duplicate_source_or_bytes',log)


if __name__=='__main__':
    unittest.main()
