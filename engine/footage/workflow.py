"""Restartable per-shot provider selection. Review gates are never synthesized."""
from pathlib import Path
import re

from .approved_library import ApprovedFootageLibrary
from .config import ROOT,file_hash,fingerprint,read_json,write_json
from .locking import file_lock
from .manual_reports import reports
from .metadata import filter_metadata,library_candidates
from .planning import build_plan
from .providers import PROVIDER_TYPES,ManualFootageProvider
from .providers.base import ProviderError,public_record,safe_id,settings as load_settings
from .providers.transport import HTTPClient
from .ranking import append_log,evaluate
from .render_handoff import RenderHandoff,source_options
from .sourcing import scout_library,validate_library_gap
from .visual import make_evidence,probe
from .shared_project import ensure_snapshot,rank_key,project_configuration,read_snapshot,validate_pipeline_configuration
from .source_mix import freeze_source_mix,source_mix_rejection,online_only,validate_source_mix

STATUSES=set(project_configuration()['persistence']['shot_statuses'])


class FootageWorkflow:
    def __init__(self,project,plan_path,profile,config=None,providers=None,library=None,
                 evidence_factory=None,evaluator=None,handoff=None,audit_validator=None,legacy=None):
        self.project=Path(project).resolve();self.directory=self.project/'footage';self.directory.mkdir(parents=True,exist_ok=True)
        self.plan_path=Path(plan_path).resolve();self.plan=read_json(self.plan_path);self.profile=profile
        saved_configuration=read_snapshot(self.project)
        self.policy=saved_configuration[1].get('project',project_configuration()) if saved_configuration else project_configuration()
        rebuilt=build_plan(self.plan,profile,self.policy)
        for shot in self.plan['shots']:safe_id(shot['id'])
        if self.plan.get('profile')!=profile['name'] or any(a.get('fingerprint')!=b['fingerprint'] for a,b in zip(self.plan['shots'],rebuilt['shots'])):
            raise ValueError('Use the existing validated shot plan; it changed or belongs to another profile')
        self.config=config or load_settings();self.library=library or ApprovedFootageLibrary()
        validate_pipeline_configuration(profile,self.config)
        self.legacy=legacy if legacy is not None else library_candidates()
        if providers is None:
            client=HTTPClient(self.config)
            providers={name:PROVIDER_TYPES[name](client,self.config) for name in self.config['provider_order']}
        self.providers=providers;self.provider_order=self.config['provider_order'];self.manual=ManualFootageProvider(self.project/self.policy['manual_fallback']['directory'],self.policy);self.manual.ensure_manifest(self.plan['shots'])
        self.evidence_factory=evidence_factory or make_evidence;self.evaluator=evaluator or evaluate
        self.handoff=handoff or RenderHandoff();self.audit_validator=audit_validator or validate_library_gap
        self.path=self.directory/'progress.json';self.log=self.directory/'reports/decisions.jsonl'

    def load(self):
        if self.path.exists():
            state=read_json(self.path)
            if state['plan_fingerprint']!=fingerprint(self.plan) or state['profile_fingerprint']!=fingerprint(self.profile) or state.get('provider_order',self.provider_order)!=self.provider_order:
                raise ValueError('Persisted plan/profile changed; do not reset successful footage or regenerate lyrics')
            if any(s['status'] not in STATUSES for s in state['shots'].values()):raise ValueError('Unknown saved shot status; inspect state instead of resetting it')
            snapshot=ensure_snapshot(self.project,self.profile,self.config)
            if state.get('configuration_snapshot_id') not in (None,snapshot['snapshot_id']):raise ValueError('Saved configuration snapshot mismatch')
            if 'configuration_snapshot_id' not in state:state['legacy_configuration_adoption']='Existing plan/profile matched; selections and searches retained. Earlier provider parameters were not recorded.'
            state.update(configuration_snapshot_id=snapshot['snapshot_id'],configuration_version=snapshot['configuration_version'])
            validate_source_mix(self.plan,state,self.policy)
            return state
        snapshot=ensure_snapshot(self.project,self.profile,self.config)
        return dict(schema_version=1,project=self.project.name,plan_path=str(self.plan_path),plan_fingerprint=fingerprint(self.plan),provider_order=self.provider_order,
            configuration_snapshot_id=snapshot['snapshot_id'],configuration_version=snapshot['configuration_version'],
            profile_fingerprint=fingerprint(self.profile),shots={shot['id']:dict(status='PENDING',provider_index=0,
                attempts={p:[] for p in self.provider_order},candidates={},selected=None,library_audit_verified=None) for shot in self.plan['shots']},
            source_mix=freeze_source_mix(self.plan,self.policy,self.legacy+self.library.candidates()),
            render=dict(status='NOT_STARTED'))

    def save(self,state):write_json(self.path,state)

    def event(self,**data):append_log(self.log,public_record(data))

    def preflight_audits(self,state):
        # Validate the library snapshot before approving new clips in this run.
        # Internal additions to the approved index must not restart other shots.
        for shot in self.plan['shots']:
            progress=state['shots'][shot['id']]
            if progress['library_audit_verified']:continue
            path=self.directory/'library_audits'/(shot['id']+'.json')
            if path.exists():
                try:
                    if online_only(state,shot):self.audit_validator(read_json(path),self.plan,shot,self.profile,True)
                    else:self.audit_validator(read_json(path),self.plan,shot,self.profile)
                    progress['library_audit_verified']=file_hash(path)
                except ValueError as error:progress['library_review_needed']=str(error)
            else:
                report=scout_library(self.plan,shot,self.profile,self.directory/'library_reports'/(shot['id']+'.json'))
                write_json(path,report['audit_template'])
                progress['library_review_needed']='Inspect library and fill the gap audit before online search'

    def candidate_folder(self,shot,row):
        return self.directory/'reviews'/shot['id']/re.sub(r'[^a-zA-Z0-9_-]+','_',row['candidate']['candidate_id'])

    def materialize(self,state,shot,row,index):
        candidate=row['candidate'];provider=row['search_provider']
        try:
            reason=source_mix_rejection(state,shot,candidate)
            if reason:raise ValueError(reason)
            if not candidate.get('path'):
                target=self.directory/provider/(re.sub(r'[^a-zA-Z0-9_-]+','_',candidate['candidate_id'])+'.mp4')
                row['status']='DOWNLOADING';self.save(state)
                held=next((c for c in self.legacy+self.library.candidates() if c['source_id']==candidate['source_id'] and c.get('path')),None)
                candidate=dict(candidate,**{k:held[k] for k in ('path','md5','prior_reels') if k in held},provider='library',source_provider=provider) if held else self.providers[provider].download(candidate,target)
            info=probe(candidate['path'])
            candidate.update(width=info['width'],height=info['height'],duration=info['duration'],
                             md5=file_hash(candidate['path'],'md5'),sha256=file_hash(candidate['path']))
            reason=source_mix_rejection(state,shot,candidate)
            if reason:raise ValueError(reason)
            row['candidate']=candidate
            candidate.update(visual_verification_status='awaiting_review_for_current_shot',quality_score=None,acceptance_reason=None)
            if candidate.get('provenance_complete') is False:raise ValueError(candidate.get('rejection_reason') or 'manual source URL missing')
            contract_path=self.directory/'render.json'
            options=row.get('source_options') or (source_options(read_json(contract_path),index,info) if contract_path.exists() else {})
            decision=filter_metadata(candidate,shot,self.profile,self.plan.get('previous_reel'),source_options=options)
            if decision['reasons']:raise ValueError('; '.join(decision['reasons']))
            folder=self.candidate_folder(shot,row);evidence_path=folder/'evidence.json'
            if evidence_path.exists():
                evidence=read_json(evidence_path)
                valid=(evidence['clip_sha256']==candidate['sha256'] and evidence['shot_fingerprint']==shot['fingerprint']
                    and (not options or all(evidence.get(k)==v for k,v in options.items())))
            else:valid=False
            if not valid:evidence=self.evidence_factory(candidate['path'],shot,folder,self.profile,**options)
            row.update(status='AWAITING_VISUAL_VERIFICATION',evidence_path=str(evidence_path),review_path=str(folder/'review.json'))
            write_json(folder/'candidate.json',candidate)
            self.event(stage='evidence_ready',shot_id=shot['id'],candidate_id=candidate['candidate_id'],folder=str(folder))
        except (ValueError,OSError,ProviderError) as error:
            row.update(status='REJECTED',reasons=[str(error)])
            if isinstance(error,ProviderError):row['technical_error']=error.record()
            self.event(stage='media_rejected',shot_id=shot['id'],candidate_id=candidate['candidate_id'],reasons=row['reasons'])
        self.save(state)

    def inspect_reviews(self,state,shot,index):
        progress=state['shots'][shot['id']];eligible=[]
        for row in progress['candidates'].values():
            reason=source_mix_rejection(state,shot,row['candidate'])
            if reason:
                row.update(status='REJECTED',reasons=[reason]);continue
            if row['status'] in ('SHORTLISTED','DOWNLOADING'):
                self.materialize(state,shot,row,index)
            if row['status']!='AWAITING_VISUAL_VERIFICATION':continue
            review_path=Path(row['review_path'])
            if not review_path.exists():continue
            try:
                evaluation=self.evaluator(row['candidate'],shot,self.profile,read_json(row['evidence_path']),read_json(review_path),self.plan.get('previous_reel'))
            except (OSError,ValueError,KeyError):
                row['reasons']=['review_or_evidence_unreadable'];continue
            row['evaluation']=evaluation;row['reasons']=evaluation['reasons']
            folder=self.candidate_folder(shot,row);write_json(folder/'evaluation.json',evaluation)
            self.event(stage='visual_evaluation',shot_id=shot['id'],candidate_id=row['candidate']['candidate_id'],
                       status=evaluation['status'],score=evaluation['score'],reasons=evaluation['reasons'])
            if evaluation['status']=='eligible_for_selection':eligible.append((evaluation['score'],row))
            elif evaluation['status']=='rejected':row['status']='REJECTED'
        if eligible:
            _,winner=min(eligible,key=lambda item:rank_key(item[0],item[1]['candidate']['candidate_id']))
            selection=winner['evaluation'];selection['candidate'].update(visual_verification_status='verified',
                quality_score=selection['score'],acceptance_reason=selection['reasons'])
            winner['status']='APPROVED';progress.update(status='APPROVED',selected=selection)
            winner['candidate']=selection['candidate']
            self.library.add(selection,shot,self.project.name)
            self.event(stage='shot_approved',shot_id=shot['id'],candidate_id=selection['candidate_id'],score=selection['score'])
            self.save(state);return True
        return False

    def add_library_candidate(self,shot_id,candidate,options=None):
        with file_lock(self.directory/'progress.lock'):
            state=self.load();shot=next(s for s in self.plan['shots'] if s['id']==shot_id)
            reason=source_mix_rejection(state,shot,candidate)
            if reason:raise ValueError(reason)
            candidate=dict(candidate,source_provider=candidate.get('source_provider',candidate['provider']),provider='library')
            row=dict(candidate=candidate,search_provider='library',status='SHORTLISTED',source_options=options or {})
            state['shots'][shot_id]['candidates'][candidate['candidate_id']]=row
            self.materialize(state,shot,row,self.plan['shots'].index(shot));self.save(state)

    def seed_approved_library(self,state,shot,index):
        progress=state['shots'][shot['id']]
        if progress.get('approved_library_checked'):return
        progress['approved_library_checked']=True;ranked=[]
        if online_only(state,shot):return
        for candidate in self.library.candidates():
            decision=filter_metadata(candidate,shot,self.profile,self.plan.get('previous_reel'))
            if not decision['reasons'] and decision['query_matches']:ranked.append((decision['retrieval_priority'],candidate))
        for _,candidate in sorted(ranked,key=lambda item:(-item[0],item[1]['candidate_id']))[:self.config['candidates_per_search']]:
            progress['candidates'].setdefault(candidate['candidate_id'],dict(candidate=candidate,search_provider='library',status='SHORTLISTED'))

    def search_attempt(self,state,shot,provider,number):
        progress=state['shots'][shot['id']];attempts=progress['attempts'][provider]
        if len(attempts)<=number:
            attempts.append(dict(query=shot['search_queries'][number%len(shot['search_queries'])],complete=False))
        attempt=attempts[number]
        progress['status']='SEARCHING_'+provider.upper();self.save(state)
        try:
            candidates=self.providers[provider].search(attempt['query'],number)
            ranked=[]
            for candidate in candidates:
                identity=candidate['candidate_id']
                if identity in progress['candidates']:continue
                decision=filter_metadata(candidate,shot,self.profile,self.plan.get('previous_reel'))
                reason=source_mix_rejection(state,shot,candidate)
                if reason:decision['reasons'].append(reason);decision['status']='rejected'
                rejected=bool(decision['reasons']) or not decision['query_matches']
                row=dict(candidate=candidate,search_provider=provider,status='REJECTED' if rejected else 'NOT_SHORTLISTED',
                         reasons=decision['reasons'] or ([] if decision['query_matches'] else ['no_physical_scene_metadata_match']))
                progress['candidates'][identity]=row
                self.event(stage='metadata',shot_id=shot['id'],candidate_id=identity,**decision)
                if not rejected:ranked.append((decision['retrieval_priority'],row))
            for _,row in sorted(ranked,key=lambda item:(-item[0],item[1]['candidate']['candidate_id']))[:self.config['candidates_per_search']]:row['status']='SHORTLISTED'
            attempt.update(complete=True,result_count=len(candidates),eligible_metadata_count=len(ranked),
                           outcome='candidates_retrieved' if ranked else 'no_eligible_metadata_candidates')
        except ProviderError as error:
            if error.kind=='cache_request_in_progress':
                progress['provider_paused']=True
                self.save(state);return
            attempt.update(complete=True,outcome='technical_error',error=error.record())
            # Rate/auth/quota failures should not waste the remaining search budget.
            progress['provider_index']+=1
            self.event(stage='provider_error',shot_id=shot['id'],**error.record())
        self.save(state)

    def advance_shot(self,state,shot,index):
        progress=state['shots'][shot['id']]
        if progress['status']=='APPROVED':
            selected=progress['selected']
            stored_row=progress['candidates'].get(selected['candidate_id'],{})
            try:
                current=self.evaluator(selected['candidate'],shot,self.profile,
                    read_json(stored_row['evidence_path']),read_json(stored_row['review_path']),self.plan.get('previous_reel'))
            except (OSError,ValueError,KeyError):current=dict(status='unverified',reasons=['approved_media_changed_or_missing'])
            if current['status']=='eligible_for_selection':
                current['candidate'].update(quality_score=current['score'],visual_verification_status='verified')
                progress['selected']=current;return
            progress.update(status='REJECTED',selected=None,manual_failure='Previously approved media/evidence changed; revalidation required')
            if selected['candidate_id'] in progress['candidates']:
                progress['candidates'][selected['candidate_id']]['status']='REJECTED' if current['status']=='rejected' else 'AWAITING_VISUAL_VERIFICATION'
        self.sync_manual(progress,shot,index)
        self.seed_approved_library(state,shot,index)
        while True:
            if self.inspect_reviews(state,shot,index):return
            if any(row['status']=='AWAITING_VISUAL_VERIFICATION' for row in progress['candidates'].values()):
                progress['status']='AWAITING_VISUAL_VERIFICATION';return
            if progress['provider_index']>=len(self.provider_order):break
            if not progress['library_audit_verified']:
                progress['status']='PENDING';return
            provider=self.provider_order[progress['provider_index']];attempts=progress['attempts'][provider]
            incomplete=next((i for i,a in enumerate(attempts) if not a['complete']),None)
            number=incomplete if incomplete is not None else len(attempts)
            if number>=self.config['search_attempts'][provider]:progress['provider_index']+=1;continue
            progress['provider_paused']=False
            self.search_attempt(state,shot,provider,number)
            if progress.get('provider_paused'):return
        row=self.sync_manual(progress,shot,index)
        if row:
            progress['status']='MANUAL_FOOTAGE_RECEIVED'
            if self.inspect_reviews(state,shot,index):return
            if row['status']=='AWAITING_VISUAL_VERIFICATION':progress['status']='AWAITING_VISUAL_VERIFICATION';return
            progress.update(status='REJECTED',manual_failure='Manual clip unsuitable: '+'; '.join(row.get('reasons',[])))
        else:progress['status']='MISSING_FOOTAGE'

    def sync_manual(self,progress,shot,index):
        if progress['provider_index']<len(self.provider_order):return None
        candidate=self.manual.find(shot,index)
        if not candidate:return None
        identity=candidate['candidate_id']
        for old_id,old in progress['candidates'].items():
            if old['search_provider']=='manual' and old_id!=identity and old['candidate'].get('path')==candidate['path']:
                old.update(status='REJECTED',reasons=['manual_file_replaced'])
        row=progress['candidates'].get(identity)
        if row is None or row['candidate'].get('source_url')!=candidate.get('source_url') or row['candidate'].get('author')!=candidate.get('author'):
            row=dict(candidate=candidate,search_provider='manual',status='SHORTLISTED')
            progress['candidates'][identity]=row
            progress['status']='MANUAL_FOOTAGE_RECEIVED'
        return row

    def run(self):
        with file_lock(self.directory/'progress.lock'):
            state=self.load();self.preflight_audits(state);self.save(state)
            for index,shot in enumerate(self.plan['shots']):
                self.advance_shot(state,shot,index);self.save(state)
            try:self.handoff.continue_if_ready(self.project,self.plan,state,self.profile)
            except (ValueError,OSError,KeyError) as error:
                state['render'].update(status='BLOCKED_RENDER_CONTRACT',reason=str(error))
            self.save(state)
            summary=reports(self.plan,state,self.directory/'reports',self.manual.directory,self.policy)
        return state,summary
