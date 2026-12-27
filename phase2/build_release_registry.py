"""Build a new public-safe registry for the first Phase II procedural proof.
Run only at explicit release assembly, after tests. Never overwrite an existing registry.
"""
import json,hashlib,pathlib,argparse
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parent
p=argparse.ArgumentParser()
p.add_argument('--master',required=True)
p.add_argument('--files',required=True,help='Text file of flat paths relative to phase2/')
args=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def objhash(s):return hashlib.sha256(s.encode()).hexdigest()
output=HERE/'phase2-registry.json'
if output.exists():raise SystemExit('Registry already exists. Make a deliberately versioned new registry.')
names=pathlib.Path(args.files).read_text().splitlines()
assert all(n and '/' not in n and '\\' not in n and n not in {'.','..',output.name} for n in names)
plan=json.loads((HERE/'plan.json').read_text())
prod='m003-phase2-procedural-v1'
assets=[]
dependencies=[]
def add(asset_id,version,type_,path,provenance,approval,dependency=True,status='approved-for-demo',settings=None):
    file=ROOT/path
    a={'id':asset_id,'version':version,'type':type_,'path':path,'sha256':sha(file),'bytes':file.stat().st_size,'provenance':provenance,'visibility':'public-demo','permissions':'MXTM public proof only; no unrestricted redistribution right asserted','status':status,'approval':approval,'supersedes':None,'rejections':[],'lifecycle':'current','usedBy':[prod],'settings':settings or {}}
    assets.append(a)
    if dependency:dependencies.append({k:a[k] for k in ('id','version','path','sha256')})
    return a
accepted={'authority':'Pirate First | MXTM','scope':'Accepted Phase I; authorized Phase II reuse','creativeAcceptance':'Phase I technical baseline accepted only'}
demo={'authority':'Pirate First | MXTM','scope':'Authorized non-destructive Phase II procedural demonstration','creativeAcceptance':'pending owner review; does not authorize image or Flow generation'}
add('mxtm.narration.m003','v3','audio','narration.mp3','Exact previously approved Phase I narration; source registry.json at 0fb9ce1',accepted,settings={'voice':'Kokoro Michael','speed':1.2})
add('mxtm.music.m003','v3','audio','music.mp3','Existing original Phase I score; no new music generation or external music fetching',accepted,settings={'continuous':True})
add('mxtm.m003.phase1.master','v2','video','Motion-Studio-Demo.mp4','Accepted Phase I master; exact source for preserved audio stream',accepted)
add('mxtm.m003.narration.cues','v1','data','narration-cues.json','Time-coded Phase I narration',accepted)
add('mxtm.m003.phase2.plan','v1','storyboard','phase2/plan.json','Narration-driven five-shot storyboard; generation approvals pending',demo)
add('mxtm.m003.phase2.renderer','v1','code','phase2/renderer.js','Original deterministic layered Canvas procedural depth; no generated footage',demo)
add('mxtm.m003.phase2.render_proof','v1','code','phase2/render_proof.py','Reproducible browser frames rendered and encoded by FFmpeg',demo)
master=add('mxtm.m003.phase2.master','v3','video','phase2/'+args.master,'New procedural parallax proof, not a presenter/Flow film',demo,dependency=False,status='qa-verified-owner-review-pending')
def pending(asset_id,type_,provenance,settings=None):
    assets.append({'id':asset_id,'version':'pending','type':type_,'path':None,'sha256':None,'bytes':0,'provenance':provenance,'visibility':'not-distributed','permissions':'No automatic selection or publication','status':'pending','approval':None,'supersedes':None,'rejections':[],'lifecycle':'current','usedBy':[],'settings':settings or {}})
pending('mxtm.presenter.canonical','presenter','Exact approved frontal source identified but bytes unavailable. No silent substitution.')
for s in plan['shots']:
    pending('mxtm.phase2.'+s['id']+'.start','image','GPT starting frame not generated; explicit per-image authorization required',{'shotId':s['id'],'promptSha256':objhash(s['startFrame']['prompt'])})
    pending('mxtm.phase2.'+s['id']+'.flow','video','Flow clip not generated; separate authorization and inspected exact start frame required',{'shotId':s['id'],'promptSha256':objhash(s['flow']['prompt']),'dependsOn':'mxtm.phase2.'+s['id']+'.start'})
# Separate 4s source-reuse study; the new film does not silently embed it.
film_dependencies=list(dependencies)
study_id='m003-phase2-compass-study-v2'
prod=study_id
dependencies=[]
baseline=next(a for a in assets if a['id']=='mxtm.m003.phase1.master')
baseline['usedBy'].append(study_id)
dependencies.append({k:baseline[k] for k in ('id','version','path','sha256')})
add('mxtm.scene.compass','v4','code','studio.js','Accepted Phase I original compass composition code',accepted)
add('mxtm.phase2.compass.source','v1','image','phase2/compass-accepted-source-20s.png','Exact decoded frame 480 at 20.000 seconds of accepted Phase I video',demo)
for label in ['backdrop','foreground-dial','middle-star']:
    add('mxtm.phase2.compass.'+label,'v2','image','phase2/compass-layer-'+label+'.png','Derived layer from the exact Phase I frame for independent depth translation, not a new generated image',demo)
add('mxtm.phase2.compass.renderer','v2','code','phase2/compass_parallax.py','Original three-layer parallax compositing script',demo)
study=add('mxtm.phase2.compass.clip','v2','video','phase2/MXTM-Phase-I-Compass-Parallax-Checkpoint-v2.mp4','4-second silent technical proof using accepted source frame; not Flow footage',demo,dependency=False,status='qa-verified-owner-review-pending',settings={'duration':4,'width':360,'height':640,'sourceTimeSec':20,'depthLayers':3})
study_dependencies=list(dependencies)
prod='m003-phase2-procedural-v1'
dependencies=film_dependencies
reg={'schema':1,'phase1':{'commit':'0fb9ce10776846264c19d7dfcba404dc6c4380d0','registrySha256':sha(ROOT/'registry.json')},'assets':assets,'productions':[{'id':prod,'status':'technical-proof-owner-creative-review-pending','dependencies':dependencies,'master':{k:master[k] for k in ('id','version','path','sha256','bytes')},'presenter':'pending','gpt':'pending','flow':'pending','duration':plan['duration']},{'id':study_id,'status':'technical-proof-owner-creative-review-pending','dependencies':study_dependencies,'master':{k:study[k] for k in ('id','version','path','sha256','bytes')},'duration':4,'role':'narration-relevant silent B-roll study; no automatic replacement of complete film'}],'release_files':{'phase2/'+n:sha(HERE/n) for n in names},'public_scope':'Review only; no private identifiers, secrets or restricted footage'}
output.write_text(json.dumps(reg,indent=2)+'\n')
