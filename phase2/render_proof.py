#!/usr/bin/env python3
"""Deterministic Phase II visuals; video stream replaces visuals only, audio stream copy."""
import argparse, base64, hashlib, io, json, os, re, shutil, subprocess, tempfile, threading, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image, ImageChops, ImageDraw, ImageStat
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
def out(*cmd, text=True):
    return subprocess.check_output(cmd,text=text)
def hashfile(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def stream_hash(p):
    # Compressed frame hashes, not solely a codec/duration comparison.
    return out('ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-c:a','copy','-f','hash','-hash','SHA256','-').strip()
def sample_decode(p,t):
    return out('ffmpeg','-v','error','-ss',str(t),'-i',str(p),'-an','-frames:v','1','-c:v','png','-f','image2pipe','-',text=False)
def draw_label(img,xy,v):
    ImageDraw.Draw(img).text(xy,v,fill='#dfbd93')
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--name',default='MXTM-Mandate-003-Phase-II-Parallax-Proof-v3')
    parser.add_argument('--check-only',action='store_true')
    args=parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_-]+',args.name): parser.error('Use one safe versioned output basename.')
    master=ROOT/(args.name+'.mp4')
    if master.exists() and not args.check_only: parser.error('Master already exists; choose a new version name.')
    baseline=ROOT.parent/'Motion-Studio-Demo.mp4'
    plan=json.loads((ROOT/'plan.json').read_text())
    duration=plan['duration']; width,height,fps=[plan['format'][k] for k in ('width','height','fps')]
    assert all(shot['media'] is None for shot in plan['shots']), 'This proof intentionally uses only procedural geometry, never media.'
    init=f"""<!doctype html><meta charset=utf-8><canvas id="c" width="{width}" height="{height}"></canvas><script src="/renderer.js"></script>
<script>
const ctx=document.querySelector('#c').getContext('2d',{{alpha:false}});
window.frame=(t,p)=>{{window.MXTMPhase2Renderer.draw(ctx,t,p,{{}});return ctx.canvas.toDataURL('image/jpeg',.95).split(',')[1]}};
window.drawInfo=(t,p)=>window.MXTMPhase2Renderer.draw(ctx,t,p,{{}});
</script>"""
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*_): pass
        def do_GET(self):
            if self.path not in ('/','/renderer.js'):self.send_error(404);return
            data=init.encode() if self.path=='/' else (ROOT/'renderer.js').read_bytes()
            self.send_response(200);self.send_header('Content-Type','text/html;charset=utf-8' if self.path=='/' else 'text/javascript');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    start=time.monotonic()
    baseline_hash=hashfile(baseline)
    report={'refinement':['Lifted scenic midtones, added warm and cool scene-directed lighting and made the opening sunlit window read clearly at phone size.','Raised source label type size for small mobile screens.','Renderer now distinguishes an approved moving clip from a single-plane move on an approved still. Neither is presented as authored parallax.'],'visualMethod':'Original procedural 2.5D parallax geometry; no authorized presenter, GPT image or Flow clip integrated','inputs':{'rendererSha256':hashfile(ROOT/'renderer.js'),'planSha256':hashfile(ROOT/'plan.json'),'retainedOriginalMasterSha256':baseline_hash},'tests':{},'scenes':[]}
    tests=report['tests']; errors=[]
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
        page=b.new_page(viewport={'width':360,'height':640})
        page.on('pageerror',lambda x:errors.append(str(x)))
        page.goto(f'http://127.0.0.1:{server.server_port}/')
        def frame(t):return base64.b64decode(page.evaluate('([t,p])=>window.frame(t,p)',[t,plan]))
        samples=[]
        for s in plan['shots']:
            times=[round(s['start']+i*(s['end']-s['start']),3) for i in (.24,.71)]
            a,z=[Image.open(io.BytesIO(frame(t))).convert('RGB') for t in times]
            mean=sum(ImageStat.Stat(ImageChops.difference(a,z)).mean)/3
            std=min(sum(ImageStat.Stat(im).stddev)/3 for im in [a,z])
            info=page.evaluate('([t,p])=>window.drawInfo(t,p)',[times[0],plan])
            report['scenes'].append({'id':s['id'],'start':s['start'],'end':s['end'],'sampleSeconds':times,'meanPixelDifference':round(mean,3),'stddev':round(std,3),**info})
            samples.append((s['id'],times[1],z))
        tests['deterministic_frame_at_same_timestamp']=frame(4.5)==frame(4.5)
        tests['each_shot_moving_and_nonblank']=all(s['meanPixelDifference']>3 and s['stddev']>10 for s in report['scenes'])
        tests['each_shot_uses_four_procedural_depth_layers']=all(s['layers']==4 and s['source']=='procedural_parallax' for s in report['scenes'])
        tests['cue_overlay_samples_choose_correct_shots']=all(s['shotId']==s['id'] for s in report['scenes'])
        tests['shots_contiguous_for_exact_42_seconds']=plan['shots'][0]['start']==0 and all(a['end']==b['start'] for a,b in zip(plan['shots'],plan['shots'][1:])) and plan['shots'][-1]['end']==duration==42
        if not args.check_only:
            total=round(duration*fps)
            with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
                work=Path(tmp)/'x.mp4'
                proc=subprocess.Popen(['ffmpeg','-v','error','-nostdin','-f','image2pipe','-framerate',str(fps),'-vcodec','mjpeg','-i','-','-i',str(baseline),'-filter_threads','2','-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','2','-preset','fast','-crf','21','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=in_range=jpeg:out_range=mpeg:out_color_matrix=bt709','-c:a','copy','-movflags','+faststart','-t',str(duration),str(work)],stdin=subprocess.PIPE)
                try:
                    for offset in range(0,total,12):
                        ts=[x/fps for x in range(offset,min(offset+12,total))]
                        frames=page.evaluate('([ts,p])=>ts.map(t=>window.frame(t,p))',[ts,plan])
                        from_base64=[base64.b64decode(f) for f in frames]
                        proc.stdin.write(b''.join(from_base64))
                        if offset%(fps*6)==0: print(f'Encoded frames {offset}/{total}',flush=True)
                    proc.stdin.close()
                    if proc.wait()!=0:raise RuntimeError('ffmpeg exit failure')
                    if master.exists():raise RuntimeError('Master already exists; refusing to overwrite')
                    work.rename(master)
                finally:
                    if proc.poll() is None:proc.terminate();proc.wait()
        tests['no_browser_errors']=not errors
        b.close()
    server.shutdown()
    if master.exists() and not args.check_only:
        meta=json.loads(out('ffprobe','-v','error','-show_streams','-show_format','-of','json',str(master)))
        v=next(x for x in meta['streams'] if x['codec_type']=='video'); a=next(x for x in meta['streams'] if x['codec_type']=='audio')
        baseline_hash_a=stream_hash(baseline); proof_hash_a=stream_hash(master)
        tests['identical_compressed_aac_audio_payload']=baseline_hash_a==proof_hash_a
        tests['original_master_unmodified']=baseline_hash==hashfile(baseline)
        tests['video_h264_bt709_phone_safe']=v['codec_name']=='h264' and v['width']==width and v['height']==height and v['pix_fmt']=='yuv420p' and v.get('color_space')=='bt709'
        tests['exact_video_frame_count_and_audio_video_duration']=int(v['nb_frames'])==round(duration*fps) and abs(float(v['duration'])-duration)<.002 and abs(float(a['duration'])-duration)<.002 and v['start_time']==a['start_time']=='0.000000'
        out('ffmpeg','-v','error','-xerror','-i',str(master),'-f','null','-')
        tests['full_container_decode']=True
        report['master']={'filename':master.name,'width':width,'height':height,'fps':fps,'duration':duration,'bytes':master.stat().st_size,'sha256':hashfile(master),'baselineAudioStreamSha256':baseline_hash_a,'proofAudioStreamSha256':proof_hash_a}
        # Contacts are taken from decoded H.264, not raw Canvas frames.
        sheet=Image.new('RGB',(5*176+32,334),'#0b171f')
        for i,(sid,t,_) in enumerate(samples):
            im=Image.open(io.BytesIO(sample_decode(master,t))).convert('RGB').resize((162,288),Image.Resampling.LANCZOS)
            x=16+i*176;sheet.paste(im,(x,16));draw_label(sheet,(x,310),f'{sid} / {t:.2f}s')
        sheet.save(ROOT/(args.name+'-Contact.jpg'),quality=91)
    report['elapsedSeconds']=round(time.monotonic()-start,2);report['passed']=sum(tests.values());report['total']=len(tests)
    (ROOT/(args.name+('-Preview-QA.json' if args.check_only else '-QA.json'))).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
    if not all(tests.values()):raise SystemExit(2)
if __name__=='__main__':
    main()
