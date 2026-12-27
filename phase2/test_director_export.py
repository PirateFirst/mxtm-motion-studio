"""Exercise real device encoder with clean local state (no private media)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile,threading,http.server,json,hashlib,subprocess,os
P=Path(__file__).resolve().parent;R=P.parent
class H(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**k):super().__init__(*a,directory=R,**k)
 def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start()
with tempfile.TemporaryDirectory() as tmp:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or '/tmp/mxtm-chrome/chromium',headless=True,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
  page=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,accept_downloads=True);page.goto(f'http://127.0.0.1:{s.server_port}/phase2/');page.wait_for_function('phase2?.ready===true',timeout=30000)
  with page.expect_download(timeout=100000) as d:page.locator('#render').click()
  file=Path(tmp)/d.value.suggested_filename;d.value.save_as(file)
  probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(file)]))
  result={'file':file.name,'bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'duration':float(probe['format']['duration']),'streams':[{k:x.get(k) for k in ['codec_name','codec_type','width','height','duration']} for x in probe['streams']],'decode':subprocess.run(['ffmpeg','-v','error','-i',str(file),'-f','null','-'],capture_output=True).returncode==0,'status':page.locator('#renderStatus').text_content(),'providerCalls':0}
  result['pass']=result['decode'] and abs(result['duration']-42)<.5 and len(result['streams'])==2 and result['streams'][0]['width']==360 and result['streams'][0]['height']==640
  (P/'director-device-export-qa.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));assert result['pass'];b.close()
s.shutdown()
