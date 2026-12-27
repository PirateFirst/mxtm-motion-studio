"""Registry lifecycle: default verification is read-only, never auto-approves or rewrites.
Register, approve and bind require distinct explicit owner/delegated operations.
"""
import argparse,datetime,hashlib,json,re,shutil
from pathlib import Path
P=Path(__file__).resolve().parent
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(root=P):return json.loads((root/'registry.json').read_text())
def write(reg,root=P):
 p=root/'registry.json';tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(reg,indent=2)+'\n');tmp.replace(p)
def record(reg,id,version):
 return next((a for a in reg['assets'] if (a['id'],a['version'])==(id,version)),None)
def verify_manifest(reg,m,root=P,new=False):
 for ref in m['assetDependencies']:
  a=record(reg,ref['id'],ref['version'])
  if not a or a['status']!='approved' or not a.get('approval') or a['sha256']!=ref['sha256']:raise ValueError('Unapproved dependency '+ref['id'])
  if new and a['lifecycle']!='current':raise ValueError('Not eligible for new production '+ref['id'])
  # Historical manifests resolve exact bytes from immutable copies; current deployment verifies active files.
  loc=root/ref['path']
  if not loc.is_file() or digest(loc)!=ref['sha256']:raise ValueError('Pinned bytes missing or changed '+ref['id'])
 for path in (m['narration'],m['music'],'studio.js'):
  if path not in [r['path'] for r in m['assetDependencies']]:raise ValueError('Unbound asset '+path)
 return True
def register(reg,root,id,path,expected,provenance,permissions):
 if not re.fullmatch(r'[a-zA-Z0-9._-]+',id):raise ValueError('Invalid asset ID')
 path=Path(path);path=path if path.is_absolute() else root/path
 if not path.is_file() or digest(path)!=expected:raise ValueError('Exact expected hash required')
 existing=[a for a in reg['assets'] if a['id']==id]
 if any(a['sha256']==expected for a in existing):raise ValueError('Version already exists; do not duplicate')
 n=max([int(a['version'][1:]) for a in existing]+[0])+1;version='v'+str(n)
 target=root/f'{id}-{version}-{expected[:12]}{path.suffix.lower()}'
 if target.exists():raise FileExistsError(target)
 shutil.copyfile(path,target)
 a={'id':id,'version':version,'sha256':expected,'bytes':target.stat().st_size,'path':target.name,'type':'file','visibility':'restricted pending review','permissions':permissions,'provenance':provenance,'status':'pending','approval':None,'supersedes':None,'usedBy':[],'lifecycle':'candidate'}
 reg['assets'].append(a);return a
def approve(reg,root,id,version,expected,author,scope,visibility):
 a=record(reg,id,version)
 if not a or a['status']!='pending' or a['sha256']!=expected or digest(root/a['path'])!=expected:raise ValueError('Pending exact hash required; no implicit replacement')
 if not author.strip() or not scope.strip():raise ValueError('Explicit authority and scope mandatory')
 for v in reg['assets']:
  if v['id']==id and v['lifecycle']=='current':v['lifecycle']='superseded';a['supersedes']=v['version']
 a.update(status='approved',lifecycle='current',visibility=visibility,approval={'author':author,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':scope})
 return a
def bind(reg,root,production_id,manifest_path):
 if any(p['id']==production_id for p in reg['productions']):raise ValueError('Production ID already bound; create a new version')
 path=root/manifest_path;m=json.loads(path.read_text())
 if m['productionId']!=production_id:raise ValueError('Manifest production ID mismatch')
 verify_manifest(reg,m,root,new=True)
 if any(record(reg,r['id'],r['version'])['visibility']!='public demo' for r in m['assetDependencies']):raise ValueError('Nonpublic dependency prohibited in demo')
 entry={'id':production_id,'manifest':manifest_path,'manifest_sha256':digest(path),'dependencies':m['assetDependencies']}
 reg['productions'].append(entry)
 for ref in m['assetDependencies']:
  a=record(reg,ref['id'],ref['version']);a['usedBy']=sorted(set(a['usedBy']+[production_id]))
 return entry
def main():
 parser=argparse.ArgumentParser();sub=parser.add_subparsers(dest='action')
 a=sub.add_parser('register');a.add_argument('id');a.add_argument('path');a.add_argument('expected_sha256');a.add_argument('--provenance',required=True);a.add_argument('--permissions',required=True)
 a=sub.add_parser('approve');a.add_argument('id');a.add_argument('version');a.add_argument('expected_sha256');a.add_argument('--author',required=True);a.add_argument('--scope',required=True);a.add_argument('--visibility',choices=['public demo','restricted'],required=True)
 a=sub.add_parser('bind');a.add_argument('production_id');a.add_argument('manifest')
 parser.add_argument('--verify',action='store_true')
 args=parser.parse_args();r=read()
 if args.action=='register':register(r,P,args.id,args.path,args.expected_sha256,args.provenance,args.permissions);write(r)
 elif args.action=='approve':approve(r,P,args.id,args.version,args.expected_sha256,args.author,args.scope,args.visibility);write(r)
 elif args.action=='bind':bind(r,P,args.production_id,args.manifest);write(r)
 else:verify_manifest(r,json.loads((P/'manifest.json').read_text()));print('PASS: exact manifest dependencies verified; no state changed')
if __name__=='__main__':main()
