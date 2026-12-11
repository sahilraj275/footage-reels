"""Offline source-allocation tests; fixture images/media are not real visual reviews."""
import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from footage.config import read_json,write_json,file_hash
from footage.planning import build_plan
from footage.shared_project import project_configuration
from footage.source_mix import (freeze_source_mix,library_slots,source_mix_rejection,
                                existing_at_start,validate_source_mix)
import test_provider_workflow as fixtures


class SourceMixRulesTests(unittest.TestCase):
    def setUp(self):
        self.policy=project_configuration()
        self.plan=dict(shots=[dict(id=f'S{i:02}',source_preference='auto') for i in range(1,8)])
        self.old=dict(source_id='pexels:12345',md5='old-md5',sha256='old-sha',source_url='https://www.pexels.com/video/12345/')

    def state(self):
        return dict(source_mix=freeze_source_mix(self.plan,self.policy,[self.old]),
                    shots={s['id']:dict(selected=None) for s in self.plan['shots']})

    def test_default_allocation_caps_shot_slots_at_three(self):
        state=self.state()
        self.assertEqual(state['source_mix']['library_shot_ids'],['S01','S02','S03'])
        self.assertIsNotNone(source_mix_rejection(state,self.plan['shots'][3],self.old))

    def test_two_best_explicit_positions_leave_every_other_slot_online(self):
        for s in self.plan['shots']:s['source_preference']='library' if s['id'] in ('S02','S06') else 'online'
        self.assertEqual(library_slots(self.plan,self.policy),['S02','S06'])

    def test_four_library_slots_are_rejected(self):
        for s in self.plan['shots'][:4]:s['source_preference']='library'
        with self.assertRaisesRegex(ValueError,'maximum is 3'):library_slots(self.plan,self.policy)

    def test_no_suitable_library_match_can_allocate_zero(self):
        for s in self.plan['shots']:s['source_preference']='online'
        self.assertEqual(library_slots(self.plan,self.policy),[])

    def test_renaming_relabeling_or_reencoding_an_old_source_does_not_make_it_fresh(self):
        state=self.state();online=self.plan['shots'][3]
        for candidate in [dict(source_id='manual:renamed',md5='old-md5'),
                          dict(source_id='manual:renamed',sha256='old-sha'),
                          dict(source_id='manual:reencoded',source_url=self.old['source_url'])]:
            with self.subTest(candidate=candidate):self.assertIsNotNone(source_mix_rejection(state,online,candidate))

    def test_freshness_inventory_does_not_expand_after_online_acquisition(self):
        state=self.state();fresh=dict(source_id='pixabay:new',md5='new-md5',provider='library')
        self.assertFalse(existing_at_start(state,fresh))
        self.assertIsNone(source_mix_rejection(state,self.plan['shots'][3],fresh))
        self.assertEqual(state['source_mix']['initial_library']['md5'],['old-md5'])

    def test_render_gate_counts_shots_and_blocks_old_media_in_online_slot(self):
        state=self.state()
        for s in self.plan['shots'][:3]:state['shots'][s['id']]['selected']=dict(candidate=self.old)
        validate_source_mix(self.plan,state,self.policy)
        state['shots']['S04']['selected']=dict(candidate=self.old)
        with self.assertRaisesRegex(ValueError,'Online shot uses pre-existing'):validate_source_mix(self.plan,state,self.policy)

    def test_changed_inventory_or_allocation_is_rejected(self):
        state=self.state();state['source_mix']['initial_library']['md5'].append('new')
        with self.assertRaisesRegex(ValueError,'inventory changed'):validate_source_mix(self.plan,state,self.policy)
        state=self.state();state['source_mix']['library_shot_ids'].append('S04')
        with self.assertRaisesRegex(ValueError,'allocation differs'):validate_source_mix(self.plan,state,self.policy)

    def test_saved_legacy_selection_is_not_retroactively_reallocated(self):
        policy=copy.deepcopy(self.policy);policy['selection'].pop('source_mix')
        self.assertIsNone(freeze_source_mix(self.plan,policy,[self.old]))
        state=self.state();state.pop('source_mix')
        for s in self.plan['shots']:state['shots'][s['id']]['selected']=dict(candidate=self.old)
        validate_source_mix(self.plan,state,policy)


class SourceMixWorkflowTests(unittest.TestCase):
    setUp=fixtures.WorkflowTests.setUp
    candidate=fixtures.WorkflowTests.candidate
    flow=fixtures.WorkflowTests.flow
    approve_pending=fixtures.WorkflowTests.approve_pending

    def test_four_shots_reuse_only_three_and_fetch_a_fresh_fourth_then_resume(self):
        brief=copy.deepcopy(self.plan);brief['duration']=12.;brief['shots']=[]
        for i in range(4):
            s=copy.deepcopy(self.plan['shots'][0]);s.update(id=f'S{i+1:02}',start=3.*i,end=3.*(i+1),
                source_preference='library' if i<3 else 'online');brief['shots'].append(s)
        self.plan=build_plan(brief,self.profile);write_json(self.plan_path,self.plan)
        old=self.candidate(identity='existing');old_file=self.project/'old.mp4';old_file.write_bytes(b'EXISTING UNIT TEST MEDIA')
        old.update(provider='library',path=str(old_file),md5=file_hash(old_file,'md5'))
        fresh=self.candidate(identity='fresh');pix=fixtures.FakeProvider('pixabay',[old,fresh]);flow=self.flow(pix,handoff=Mock())
        flow.legacy=[old]
        for s in self.plan['shots']:write_json(flow.directory/'library_audits'/(s['id']+'.json'),dict(unit_test=True))
        for s in self.plan['shots'][:3]:flow.add_library_candidate(s['id'],old)
        state=flow.load();self.approve_pending(state);state,_=flow.run()
        self.assertEqual(pix.downloads,1)
        self.assertEqual(state['shots']['S04']['candidates']['pixabay:existing']['status'],'REJECTED')
        self.approve_pending(state);state,_=flow.run()
        self.assertEqual([state['shots'][s['id']]['selected']['candidate_id'] for s in self.plan['shots']],
                         ['pixabay:existing']*3+['pixabay:fresh'])
        saved=copy.deepcopy(state['source_mix']);count=pix.searches
        restarted=self.flow(fixtures.FakeProvider('pixabay',error=AssertionError('must reuse saved selections')),handoff=Mock())
        state,_=restarted.run()
        self.assertEqual(state['source_mix'],saved);self.assertEqual(pix.searches,count)
