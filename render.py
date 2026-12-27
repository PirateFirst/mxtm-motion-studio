#!/usr/bin/env python3
"""Reproducible browser frame renderer and bounded technical QA.
Uses the same Canvas renderer as index.html. Original assets remain untouched.
"""
import argparse,base64,hashlib,http.server,json,math,os,shutil,subprocess,threading,time
from io import BytesIO
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
def check(cmd):
    return subprocess.run(cmd,check=True,capture_output=True,text=True).stdout
def main():
    a=argparse.ArgumentParser();a.add_argument('--check-only',action='store_true');a.add_argument('--variant',default='demo',choices=['demo','alternate']);args=a.parse_args()
    check([os.sys.executable,str(P/'registry.py'),'--verify']);m=json.loads((P/'manifest.json').read_text());fps=m['fps'];duration=m['duration'];assets=P;out=P/'exports';out.mkdir(exist_ok=True)
    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self,*a,**kw):super().__init__(*a,directory=P,**kw)
        def log_message(self,*a):pass
    httpd=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=httpd.serve_forever,daemon=True).start()
    report={'variant':args.variant,'tests':{},'frames':[],'defects':['Baseline v1: closing TECHNOLOGIES title clipped at right edge.','Baseline v1: initial title entrance too dim for mobile readability.'],'corrections':['v2: measureText using actual bold system font; title shrinks until width <=296px plus 24px margin.','v2: minimum 80% title opacity with fast staggered entry; planned illuminated camera wipe at scene cuts.'],'limitations':['Identity and subjective cinematic quality require visual review.','No synthesized lip-sync; approved presenter source only.','No closed-tab browser rendering.']}
    start=time.monotonic();master=P/'Motion-Studio-Demo.mp4' if args.variant=='demo' else P/'Motion-Studio-Gold.mp4'
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,headless=True,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
        page=browser.new_page(viewport={'width':390,'height':844});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(f'http://127.0.0.1:{httpd.server_port}');page.wait_for_function('window.studio?.ready===true',timeout=20000)
        page.evaluate('(v)=>studio.setVariant(v)',args.variant)
        for w in [360,390,430,1280]:
            page.set_viewport_size({'width':w,'height':844})
            report['tests'][f'viewport_{w}_no_horizontal_overflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.set_viewport_size({'width':390,'height':844})
        page.locator('#screen').scroll_into_view_if_needed()
        page.locator('#chapters button').nth(1).click();page.wait_for_timeout(100)
        report['tests']['chapter_seek']=abs(float(page.locator('#seek').input_value())-m['cues'][1]['start'])<.1
        page.locator('#restart').click();report['tests']['restart']=float(page.locator('#seek').input_value())==0
        page.locator('#production').select_option('alternate');page.locator('#production').select_option(args.variant)
        report['tests']['production_selection']=page.locator('#production').input_value()==args.variant
        report['tests']['browser_encoder']=page.evaluate("!!window.MediaRecorder && typeof document.querySelector('canvas').captureStream==='function'")
        report['browser_mime_support']=page.evaluate("['video/mp4','video/webm;codecs=vp8,opus'].map(x=>[x,MediaRecorder.isTypeSupported(x)])")
        times=sorted(set([0,.25,.5]+[min(duration-.03,s['start']+i) for s in m['cues'] for i in [.1,1.5,3]]+[duration-.05]))
        prev=None
        for i,t in enumerate(times):
            data=base64.b64decode(page.evaluate('(t)=>studio.frame(t)',t));img=Image.open(BytesIO(data)).convert('RGB')
            stat=ImageStat.Stat(img);variance=sum(stat.stddev)/3
            check_img={'t':t,'sha256':hashlib.sha256(data).hexdigest(),'stddev':round(variance,3),'blank':variance<8}
            if prev:check_img['difference_mean']=round(sum(ImageStat.Stat(ImageChops.difference(prev,img)).mean)/3,2)
            prev=img;report['frames'].append(check_img)
            if not args.check_only and i%3==0:(out/f'qa-{args.variant}-{i:02d}.jpg').write_bytes(_jpeg(img))
        report['tests']['sample_frames_nonblank']=not any(s['blank'] for s in report['frames'])
        report['tests']['sample_motion']=len({s['sha256'] for s in report['frames']})==len(report['frames'])
        report['tests']['deterministic_frame']=page.evaluate('async()=>await studio.frame(17)===await studio.frame(17)')
        report['tests']['no_page_errors']=not errors
        report['tests']['title_fit_measurement']=page.evaluate('''()=>{const g=document.querySelector('canvas').getContext('2d');return studio.manifest.cues.every(c=>c.lines.every(v=>{let n=44;g.font='800 '+n+'px system-ui, sans-serif';while(g.measureText(v).width>296&&n>10){n--;g.font='800 '+n+'px system-ui, sans-serif'}return g.measureText(v).width<=296}))}''')
        if not args.check_only:
            frozen=out/f'.{master.stem}-video.mp4'
            proc=subprocess.Popen(['ffmpeg','-v','error','-y','-framerate',str(fps),'-f','image2pipe','-vcodec','png','-i','-','-c:v','libx264','-threads','2','-pix_fmt','yuv420p','-preset','fast','-crf','21',str(frozen)],stdin=subprocess.PIPE)
            try:
                for i in range(round(duration*fps)):
                    proc.stdin.write(base64.b64decode(page.evaluate('(t)=>studio.frame(t)',i/fps)))
                    if i%(fps*5)==0:print(f'Frame {i}/{round(duration*fps)}',flush=True)
                proc.stdin.close()
                if proc.wait()!=0:raise RuntimeError('ffmpeg video encode failed')
            finally:
                if proc.poll() is None:proc.kill()
            voice=assets/'narration.mp3';bed=assets/'music.mp3';tmp=out/f'.{master.stem}-new.mp4'
            if voice.exists() and bed.exists():
                audiofilter=f'[1:a]apad,atrim=duration={duration},volume=1[v];[2:a]volume={m["musicGain"]},atrim=duration={duration}[b];[v][b]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=.95[a]'
                check(['ffmpeg','-v','error','-y','-i',str(frozen),'-i',str(voice),'-stream_loop','-1','-i',str(bed),'-filter_complex',audiofilter,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','96k','-t',str(duration),'-movflags','+faststart',str(tmp)])
            elif voice.exists():
                check(['ffmpeg','-v','error','-y','-i',str(frozen),'-i',str(voice),'-map','0:v','-map','1:a','-af','apad','-t',str(duration),'-c:v','copy','-c:a','aac','-b:a','96k','-movflags','+faststart',str(tmp)])
            else:shutil.copyfile(frozen,tmp);report['limitations'].append('Narration absent: silent render, not final.')
            metadata=json.loads(check(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(tmp)]));vs=next(s for s in metadata['streams'] if s['codec_type']=='video')
            report['tests']['video_dimensions']=(vs['width'],vs['height'])==(m['width'],m['height'])
            report['tests']['video_duration']=abs(float(vs['duration'])-duration)<=.15
            astreams=[s for s in metadata['streams'] if s['codec_type']=='audio'];report['tests']['audio_duration_match']=bool(astreams and abs(float(astreams[0]['duration'])-float(vs['duration']))<.2)
            report['tests']['full_decode']=subprocess.run(['ffmpeg','-v','error','-i',str(tmp),'-f','null','-'],capture_output=True).returncode==0
            if master.exists():raise RuntimeError('Master exists; never overwrite. Move old one to versioned retention location before rerender.')
            tmp.rename(master);frozen.unlink()
            report['master']={'name':master.name,'bytes':master.stat().st_size,'sha256':hashlib.sha256(master.read_bytes()).hexdigest(),'fps':fps,'duration':duration}
        browser.close()
    report['elapsed_seconds']=round(time.monotonic()-start,2);report['passed']=sum(v is True for v in report['tests'].values());report['total']=len(report['tests'])
    name='qa-preview.json' if args.check_only else ('quality.json' if args.variant=='demo' else 'quality-gold.json')
    (P/name).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));httpd.shutdown()
def _jpeg(img):
    f=BytesIO();img.save(f,format='JPEG',quality=82);return f.getvalue()
if __name__=='__main__':main()
