"""Verify release-specific master and inventory using real release registry."""
import http.server,threading,json,hashlib,os,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent;R=P.parent
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**k):super().__init__(*a,directory=R,**k)
 def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or '/tmp/mxtm-chrome/chromium',headless=True,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
 page=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(f'http://127.0.0.1:{s.server_port}/phase2/');page.wait_for_function('window.phase2?.ready===true',timeout=30000)
 checks={}
 checks['release_registry_verified']=page.locator('#previewStatus').text_content()=='VERIFIED RELEASE'
 if (P/'phase2-registry.json').exists():
  reg=json.loads((P/'phase2-registry.json').read_text());master=reg['productions'][0]['master']
  page.wait_for_selector('#phase2Master',state='visible')
  with page.expect_download() as d:page.locator('#phase2Master').click()
  path=Path(tmp)/d.value.suggested_filename;d.value.save_as(path)
  checks['master_exact_download']=hashlib.sha256(path.read_bytes()).hexdigest()==master['sha256']
 else:checks['master_hidden_until_verified']=not page.locator('#phase2Master').is_visible()
 page.locator('[data-tab=assets]').click()
 checks['inventory_has_325']='325 indexed clips' in page.locator('#flowInventoryStatus').text_content()
 checks['inventory_first_page_25']=page.locator('#flowList .asset').count()==25
 page.locator('#flowNext').click();checks['inventory_pagination']='2 /' in page.locator('#flowPage').text_content()
 data=json.loads((P/'FLOW-INVENTORY.json').read_text());target=data['records'][0]['title']
 page.locator('#flowSearch').fill(target)
 checks['inventory_title_search']=page.locator('#flowList .asset').count()>0 and target in page.locator('#flowList').text_content()
 page.locator('#flowFilter').select_option('playable');checks['inventory_no_false_playable']=page.locator('#flowList .asset').count()==0
 page.locator('#flowFilter').select_option('metadata_only');checks['metadata_no_play_controls']=page.locator('#flowList a, #flowList video, #flowList button').count()==0
 page.locator('#flowSearch').fill('');page.locator('#flowSearch').scroll_into_view_if_needed();page.screenshot(path=str(P/'director-flow-inventory-mobile.jpg'),quality=80,type='jpeg')
 checks['no_page_errors']=not errors;b.close()
s.shutdown()
result={'checks':checks,'passed':sum(checks.values()),'total':len(checks)};(P/'release-ui-qa.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
assert all(v for k,v in checks.items() if k!='release_registry_verified' or (P/'phase2-registry.json').exists())
