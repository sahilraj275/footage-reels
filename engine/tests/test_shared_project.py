"""Shared-agent rules, configuration freezing and deterministic generation guards."""
import copy
import re
import tempfile
import unittest
from pathlib import Path

from footage.config import ROOT,read_json,write_json,load_profile,file_hash
from footage.providers.base import settings
from footage.shared_project import (configuration,project_configuration,validate_repository,reference_path,rank_key,
    ensure_snapshot,read_snapshot,cli_configurations,validate_pipeline_configuration,validate_renderer_parameters,renderer_parameters)


class SharedProjectTests(unittest.TestCase):
    def test_single_canonical_agent_file_and_claude_import(self):
        self.assertEqual((ROOT/'CLAUDE.md').read_text(encoding='utf-8'),'@AGENTS.md\n')
        self.assertEqual(list(ROOT.rglob('AGENTS.md')),[ROOT/'AGENTS.md'])
        self.assertEqual(list(ROOT.rglob('CLAUDE.md')),[ROOT/'CLAUDE.md'])
        instructions=(ROOT/'AGENTS.md').read_text(encoding='utf-8')
        for number in range(1,11):self.assertRegex(instructions,rf'(?m)^{number}\. ')

    def test_shared_repository_and_generation_baseline_pass(self):
        result=validate_repository();self.assertEqual(result['errors'],[])
        self.assertGreater(result['protected_artifacts'],20)

    def test_shared_document_links_resolve(self):
        paths=[ROOT/'AGENTS.md',ROOT/'references/README.md',*(ROOT/path for path in project_configuration()['documents'].values())]
        for path in paths:
            text=path.read_text(encoding='utf-8')
            for link in re.findall(r'\[[^\]]*\]\(([^)]+)\)',text):
                if '://' in link or link.startswith('#'):continue
                target=(path.parent/link.split('#')[0]).resolve()
                self.assertTrue(target.exists(),f'{path.name}: broken link {link}')

    def test_reference_registry_and_legacy_alias_use_same_bytes(self):
        profile=load_profile();self.assertEqual(file_hash(reference_path(profile)),profile['reference']['sha256'])
        registry=configuration('references')
        for item in registry['references']:
            self.assertFalse(item['production_source'])
            self.assertEqual(file_hash(ROOT/item['path']),item['sha256'])
            for alias in item.get('legacy_aliases',[]):self.assertEqual(file_hash(ROOT/alias),item['sha256'])

    def test_configuration_snapshot_freezes_exact_values_and_versions(self):
        with tempfile.TemporaryDirectory(prefix='shared_snapshot_test_') as temp:
            profile=load_profile();providers=settings();providers['search_attempts']['pixabay']=1
            first=ensure_snapshot(temp,profile,providers);second=ensure_snapshot(temp,profile,providers)
            self.assertEqual(first['snapshot_id'],second['snapshot_id'])
            manifest,values=read_snapshot(temp)
            self.assertEqual(values['providers']['search_attempts']['pixabay'],1)
            self.assertEqual(manifest['configuration_version'],project_configuration()['configuration_version'])
            self.assertEqual(set(values),{'project','visual','providers','generation','references'})

    def test_next_agent_loads_frozen_budget_instead_of_new_defaults(self):
        with tempfile.TemporaryDirectory(prefix='shared_resume_test_') as temp:
            providers=settings();providers['search_attempts']['pixabay']=1
            ensure_snapshot(temp,load_profile(),providers)
            _,resumed=cli_configurations(temp)
            self.assertEqual(resumed['search_attempts']['pixabay'],1)
            with self.assertRaises(ValueError):
                cli_configurations(temp,providers_path=ROOT/'engine/footage/provider_settings.json')

    def test_tampered_snapshot_or_changed_override_blocks(self):
        with tempfile.TemporaryDirectory(prefix='shared_tamper_test_') as temp:
            profile=load_profile();providers=settings();ensure_snapshot(temp,profile,providers)
            altered=copy.deepcopy(providers);altered['search_attempts']['coverr']=1
            with self.assertRaises(ValueError):ensure_snapshot(temp,profile,altered)
            path=Path(temp)/'footage/configuration/visual.json';value=read_json(path);value['acceptance_threshold']=1;write_json(path,value)
            with self.assertRaises(ValueError):read_snapshot(temp)

    def test_configuration_snapshot_never_persists_credential_fields(self):
        with tempfile.TemporaryDirectory(prefix='shared_credential_test_') as temp:
            providers=settings();providers['COVERR_API_KEY']='UNIT_TEST_NOT_A_REAL_KEY'
            with self.assertRaises(ValueError):ensure_snapshot(temp,load_profile(),providers)
            self.assertFalse((Path(temp)/'footage/configuration/manifest.json').exists())

    def test_silent_quality_and_provider_priority_changes_block(self):
        profile=load_profile();providers=settings()
        altered=copy.deepcopy(profile);altered['acceptance_threshold']=79
        with self.assertRaises(ValueError):validate_pipeline_configuration(altered,providers)
        altered=copy.deepcopy(providers);altered['provider_order']=['coverr','pixabay']
        with self.assertRaises(ValueError):validate_pipeline_configuration(profile,altered)

    def test_stable_score_tie_is_ascending_candidate_id(self):
        rows=[(91,'z'),(88,'a'),(91,'a')]
        self.assertEqual(sorted(rows,key=lambda row:rank_key(*row)),[(91,'a'),(91,'z'),(88,'a')])

    def test_all_existing_renderers_match_shared_generation_values(self):
        generation=configuration('generation')
        renderers=list((ROOT/'engine').glob('render_*.py'))
        protected=read_json(ROOT/generation['execution']['protected_artifacts'])['files']
        expected={Path(p).name for p in protected if Path(p).parent==Path('engine') and Path(p).name.startswith('render_')}
        self.assertTrue(expected.issubset({p.name for p in renderers}))
        for renderer in renderers:
            # Frozen CRF renderers retain their historical export contract; new
            # two-pass renderers must satisfy the approved upload-only policy.
            upload_only=bool(renderer_parameters(renderer)['flags'].get('-pass'))
            actual=validate_renderer_parameters(renderer,generation,enforce_output_policy=upload_only)
            self.assertEqual(actual['fps'],30);self.assertEqual(actual['seeds'],[7])

    def test_changed_renderer_dimensions_are_rejected_without_execution(self):
        source=(ROOT/'engine/render_phirse.py').read_text(encoding='utf-8')
        with tempfile.TemporaryDirectory(prefix='shared_render_test_') as temp:
            path=Path(temp)/'render.py';path.write_text(source.replace('W, H, FPS = 1080, 1920, 30','W, H, FPS = 720, 1280, 30'),encoding='utf-8')
            with self.assertRaises(ValueError):validate_renderer_parameters(path,configuration('generation'))

    def test_upload_only_binding_rejects_master_but_preserves_frozen_legacy_export(self):
        generation=configuration('generation')
        renderer=ROOT/'engine/render_phirse.py'
        self.assertEqual(generation['output_policy']['video_artifacts_per_reel'],1)
        with self.assertRaisesRegex(ValueError,'separate CRF master rendering is disabled'):
            validate_renderer_parameters(renderer,generation,enforce_output_policy=True)
        frozen=copy.deepcopy(generation)
        frozen.pop('output_policy')
        actual=validate_renderer_parameters(renderer,frozen,enforce_output_policy=True)
        self.assertEqual(actual['fps'],30)


if __name__=='__main__':unittest.main()
