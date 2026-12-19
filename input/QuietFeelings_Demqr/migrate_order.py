from pathlib import Path
import sys,copy,shutil,subprocess
p=Path(__file__).resolve().parent;root=p.parents[1];sys.path.insert(0,str(root/"engine"))
from footage.config import read_json,write_json,file_hash,load_profile,fingerprint
from footage.planning import build_plan
from footage.visual import make_evidence
assert read_json(p/"opening_preflight.json")["status"]=="PASS"
rev=p/"revisions/approved_source_order_refinement";assert not rev.exists();rev.mkdir(parents=True)
for name in ["shot_selection.json","selected_sources.json","shot_plan.json","visual_brief.json","source_authorization.json","composition.json","approved_assets.json","validation_baseline.json"]:shutil.copy2(p/name,rev/name)
shutil.copytree(p/"footage",rev/"footage")
selection=read_json(p/"shot_selection.json");original=selection["shots"]
sources=[copy.deepcopy(original[i]) for i in [2,1,0]]
starts=[0,3.98,7.94];ends=[3.98,7.94,15.256916]
for i,s in enumerate(sources):s.update(shot_id=f"S0{i+1}",start=starts[i],end=ends[i])
sources[0]["reason"]="Strongest eligible clean opening: actual coherent leaf/camera movement, open right sky and phone-readable text; gamma.5 exposure fit passes actual composed first-second gates."
sources[1]["reason"]="Warm lived-in courtyard and bicycle support lingering in the beloved city."
sources[2]["reason"]="Original dark rain atmosphere supports lingering romantic words without damaging exposure lift."
selection.update(version="1.1.0",shots=sources,stage="APPROVED_THREE_SOURCES_ORDER_REFINED_BEFORE_PRODUCTION_APPROVAL",opening_comparison="Rain gamma1 failed contrast/colour; gamma.25 rejected visually for block artifacts. Courtyard gamma1 failed contrast/motion; .5 nearlypassedmotion but exposedskyblocks, rejected. Palehouseflowers gamma.5 clean/readable with genuine movement and numericpass. Same three user-approved exactsourcebytes, no re-selection/no settings relaxation.")
write_json(p/"shot_selection.json",selection)
brief=read_json(p/"visual_brief.json");bshots=brief["shots"];new=[copy.deepcopy(bshots[i]) for i in [2,1,0]]
lyrics=[x["lyrics"] for x in bshots]
for i,s in enumerate(new):s.update(id=f"S0{i+1}",start=starts[i],end=ends[i],lyrics=lyrics[i],emotional_intent=sources[i]["reason"],lyric_region=[[.46,.10,.96,.30],[.12,.19,.9,.38],[.10,.33,.9,.52]][i])
brief["shots"]=new;brief["analysis"]["story"]="Pale flowers against night sky, a warm inhabited courtyard, then intimate night rain.";write_json(p/"visual_brief.json",brief)
plan=build_plan(brief,load_profile(),read_json(p/"footage/configuration/project.json"));write_json(p/"shot_plan.json",plan)
state=read_json(p/"footage/progress.json");assert all(x["status"]=="PENDING" for x in state["shots"].values());state["plan_fingerprint"]=fingerprint(plan);write_json(p/"footage/progress.json",state)
auth=read_json(p/"source_authorization.json");auth.update(version="1.1.0",scope={s["id"]:dict(sha256=src["sha256"],shot_fingerprint=s["fingerprint"],native_width=720) for s,src in zip(plan["shots"],sources)},order_refinement="Within same user-approved threeclip edit, before any source/sequence productionapproval. Originalorder/failedtests preserved; no exception expanded.");write_json(p/"source_authorization.json",auth)
oldselected=read_json(p/"selected_sources.json");lookup={s["sha256"]:s for s in oldselected};selected=[]
for i,src in enumerate(sources):
 s=copy.deepcopy(lookup[src["sha256"]]);s.update(shot_id=f"S0{i+1}",reel_start=starts[i],reel_end=ends[i]);selected.append(s)
write_json(p/"selected_sources.json",selected)
comp=read_json(p/"composition.json");comp.update(version="1.1.0",shots=[[0,"library_03.mp4",0,1,.5,.5],[3.98,"library_02.mp4",0,1,.5,1],[7.94,"library_01.mp4",0,1,.5,1]],lyric_positions="Upperright.20 on flowers / .28 above vines / .44 on darkrain; fixedwatermark unchanged",exposure="Existinggamma.5 floweropener, others1, before unchangedhousegrade. Failed/rejectedrainlift andcourtyardopening preserved.");write_json(p/"composition.json",comp)
assets=read_json(p/"approved_assets.json");assets["files"]["composition.json"]=file_hash(p/"composition.json");write_json(p/"approved_assets.json",assets)
base=read_json(p/"validation_baseline.json");base.update(version="1.1.0",renderer_sha256=file_hash(root/"engine/render_quiet_feelings.py"),composition_sha256=file_hash(p/"composition.json"),source_authorization_sha256=file_hash(p/"source_authorization.json"));write_json(p/"validation_baseline.json",base)
effective=copy.deepcopy(load_profile());effective["minimum_crop_width"]=720
for shot,src in zip(plan["shots"],selected):make_evidence(p/"picks"/src["pick"],shot,p/"footage/reviews"/shot["id"],effective,in_point=0,speed=1)
write_json(p/"order_refinement_receipt.json",dict(status="SAME_APPROVED_SOURCES_REFINED_BEFORE_PRODUCTION_APPROVAL",source_sha256_set_preserved=sorted(s["sha256"] for s in sources)==sorted(s["sha256"] for s in original),original_state=str(rev),all_initial_library_inventory_preserved=state["source_mix"]==read_json(rev/"footage/progress.json")["source_mix"],source_parameters="in0/speed1/fullportrait",configuration_snapshot_id=state["configuration_snapshot_id"]))
subprocess.run([sys.executable,str(p/"revise_preflight.py")],check=True)
