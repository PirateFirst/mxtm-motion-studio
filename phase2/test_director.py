"""Phase II director acceptance. Uses temporary synthetic fixtures, no provider calls."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile,threading,http.server,json,hashlib,subprocess,os
from PIL import Image
P=Path(__file__).resolve().parent;R=P.parent
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=R,**kwargs)
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start()
checks={}
with tempfile.TemporaryDirectory() as t:
 t=Path(t);fixture=t/'qa.png';Image.new('RGB',(360,640),(31,93,127)).save(fixture)
 clip=t/'qa.mp4';subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=blue:s=360x640:d=2','-c:v','libx264','-pix_fmt','yuv420p',str(clip)],check=True)
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or '/tmp/mxtm-chrome/chromium',headless=True,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
  page=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(f'http://127.0.0.1:{server.server_port}/phase2/');page.wait_for_function('window.phase2?.ready===true',timeout=30000)
  for width in (360,390,430,1280):
   page.set_viewport_size({'width':width,'height':844});checks[f'viewport_{width}']=page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.set_viewport_size({'width':390,'height':844});checks['five_shots']=page.locator('.shot').count()==5
  page.locator('.shot').nth(2).click();checks['seek_shot']=float(page.locator('#seek').input_value())>16
  page.locator('#reviewer').fill('Synthetic QA reviewer')
  page.locator('#approvePrompt').click();checks['gpt_blocked_without_consent']='tick' in page.locator('#promptApproval').text_content()
  page.locator('#promptConsent').check();page.locator('#approvePrompt').click();page.wait_for_function('phase2.ledger.promptApprovals.length===1')
  checks['gpt_does_not_approve_flow']=page.evaluate("phase2.ledger.promptApprovals[0].stage==='gpt'")
  with page.expect_download() as d:page.locator('#package').click()
  path=t/'package.json';d.value.save_as(path);pkg=json.loads(path.read_text());checks['package_draft_separate_scopes']=pkg['gpt']['approval'] is not None and pkg['flow']['approval'] is None and not pkg['readyForManualReview']
  page.locator('#flowConsent').check();page.locator('#approveFlow').click();page.wait_for_function('phase2.ledger.promptApprovals.length===2')
  page.locator('#file').set_input_files(str(fixture));page.wait_for_function('phase2.ledger.assets.length===1');page.wait_for_function("!document.querySelector('#approveClip').disabled")
  checks['image_pending_not_bound']=page.evaluate("phase2.ledger.assets[0].status==='pending'&&Object.keys(phase2.ledger.bindings).length===0")
  page.locator('#rights').fill('Synthetic fixture, created by test');page.locator('#clipConsent').check();page.locator('#approveClip').click();page.wait_for_function("phase2.ledger.assets[0].status==='approved'")
  checks['gpt_start_frame_not_bound']=page.evaluate("Object.keys(phase2.ledger.bindings).length===0")
  with page.expect_download() as d:page.locator('#package').click()
  path=t/'package2.json';d.value.save_as(path);pkg=json.loads(path.read_text());checks['package_reviewed_exact']=pkg['readyForManualReview'] and pkg['startFrame']['sha256']==hashlib.sha256(fixture.read_bytes()).hexdigest()
  page.locator('#file').set_input_files(str(clip));page.wait_for_function('phase2.ledger.assets.length===2');page.wait_for_function("!document.querySelector('#approveClip').disabled")
  page.locator('#rights').fill('Synthetic clip, created by test');page.locator('#clipConsent').check();page.locator('#approveClip').click();page.wait_for_function("Object.keys(phase2.ledger.bindings).length===1")
  checks['approved_exact_clip_bound']=page.evaluate("phase2.ledger.bindings.S03.sha256===phase2.ledger.assets[1].sha256")
  original=page.evaluate("phase2.ledger.bindings.S03.sha256")
  another=t/'qa2.png';Image.new('RGB',(360,640),(80,10,120)).save(another)
  page.locator('#file').set_input_files(str(another));page.wait_for_function('phase2.ledger.assets.length===3');page.wait_for_function("!document.querySelector('#rejectClip').disabled");page.locator('#rejectClip').click();page.wait_for_function("phase2.ledger.assets[2].status==='rejected'")
  checks['rejection_preserves_bound_clip']=page.evaluate("phase2.ledger.bindings.S03.sha256") == original
  page.reload();page.wait_for_function('phase2.ready===true');checks['local_persistence']=page.evaluate("phase2.ledger.bindings.S03.sha256") == original and page.evaluate("phase2.plan.shots[2].media.status")== 'approved'
  page.locator('[data-tab=assets]').click();page.locator('#assetSearch').fill('local.S03');checks['asset_discovery_search']=page.locator('.asset').count()==3
  page.locator('#evaluate').click();page.wait_for_function('phase2.quality!==null');report=page.evaluate('phase2.quality');checks['evaluation']=all(x['pass'] for x in report['checks'])
  page.locator('#stop').click();page.locator('#play').click();page.wait_for_timeout(900);checks['preview_advances']=float(page.locator('#seek').input_value())>0.2
  page.locator('#play').click();checks['no_page_errors']=not errors
  page.screenshot(path=str(P/'director-mobile-qa.jpg'),type='jpeg',quality=80);b.close()
server.shutdown()
result={'tests':checks,'passed':sum(checks.values()),'total':len(checks),'providerCalls':0,'fixture':'Synthetic local media only; not public or user media.', 'limits':'Android viewport/touch emulation, not physical device.'}
(P/'director-qa.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));assert all(checks.values())
