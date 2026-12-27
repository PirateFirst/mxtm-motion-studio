import http.server,threading,time,os,json,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
class H(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=P,**kw)
 def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or None,headless=True,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
 page=b.new_page(viewport={'width':390,'height':844},accept_downloads=True)
 page.goto(f'http://127.0.0.1:{s.server_port}');page.wait_for_function('window.studio?.ready===true',timeout=20000)
 with page.expect_download(timeout=80000) as d:
  page.locator('#export').click()
 download=d.value
 f=P/'exports'/download.suggested_filename;download.save_as(f)
 meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]))
 result={'filename':download.suggested_filename,'bytes':f.stat().st_size,'duration':meta['format']['duration'],'streams':[{k:a.get(k) for k in ['codec_type','codec_name','width','height','duration']} for a in meta['streams']],'decode':subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','null','-'],capture_output=True).returncode==0,'status':page.locator('#exportStatus').text_content()}
 (P/'device-export-qa.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2));b.close()
s.shutdown()
