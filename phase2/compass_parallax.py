#!/usr/bin/env python3
"""Three-depth checkpoint derived from the exact retained Phase I compass frame."""
import io,json,hashlib,subprocess as sp
from pathlib import Path
from PIL import Image, ImageDraw,ImageFilter,ImageFont
import numpy as np

P=Path(__file__).resolve().parent
F=P.parent/'Motion-Studio-Demo.mp4'
OUT=P/'MXTM-Phase-I-Compass-Parallax-Checkpoint-v2.mp4'
SOURCE=P/'compass-accepted-source-20s.png'
TIME=20.000
W,H=360,640
FPS,SECONDS=24,4
def sha(b):return hashlib.sha256(b).hexdigest()
source_bytes=sp.check_output(['ffmpeg','-v','error','-i',str(F),'-ss','20.000','-frames:v','1','-f','image2pipe','-vcodec','png','-'])
im=Image.open(io.BytesIO(source_bytes)).convert('RGB')
assert im.size==(W,H)
if OUT.exists(): raise FileExistsError(f'{OUT.name} already exists; retain exact approved derivative.')
SOURCE.write_bytes(source_bytes)
rgb=np.array(im).astype(np.float32)
y,x=np.mgrid[:H,:W]
u,v=(x-180)/123,(y-341)/59
r=np.sqrt(u*u+v*v)
def clamp(a):return np.clip(a,0,1)
def rgba(rgb,alpha):
    out=np.dstack((rgb,alpha*255)).clip(0,255).astype(np.uint8)
    return Image.fromarray(out,'RGBA')
# Fit the source's own smooth distant sky around the encoded ring before filling the
# region underneath the layers. Preserve exact source outside the feathered aperture.
terms=np.stack([np.ones_like(u),u,v,u*u,u*v,v*v,u**3,u*u*v,u*v*v,v**3],axis=2)
fit=(r>1.10)&(r<1.68)&(y>236)&(y<449)&(x>20)&(x<339)
coef=np.linalg.lstsq(terms[fit],rgb[fit],rcond=None)[0]
background=np.clip(terms@coef,0,255)
patch=clamp((1.13-r)*19)[:,:,None]
restored=rgb*(1-patch)+background*patch
# Resolve the original star outline by an explicitly reviewed hand matte.
l=Image.new('L',(W,H));ld=ImageDraw.Draw(l)
ld.polygon([(70,339),(160,311),(150,281),(184,310),(210,294),(204,309),(278,307),(215,325),(249,339),(201,343),(220,379),(181,344),(158,357),(164,337)],fill=255)
mask=np.asarray(l.filter(ImageFilter.GaussianBlur(.65)),dtype=float)/255
R,G,B=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
err=rgb-background
pos=np.maximum(np.linalg.norm(err,axis=2),0)
star_alpha=mask*clamp((pos-14)/30)
gold=((R-B)>13)&(R>92)&(G>70)
outer=clamp((.127-np.abs(r-1))/.04)*clamp((pos-19)/32)*gold*(1-star_alpha)
inner=clamp((.83-r)*15)*clamp((pos-15)/36)*(1-star_alpha)*clamp((np.abs(err[:,:,2])+np.abs(err[:,:,1])-15)/28)
star=rgba(rgb,star_alpha)
# Warm support under the translucent source rim to close gaps exposed by separating planes.
# The captured brass ticks and pixels still composite on top, untouched before encoding.
support=Image.new('RGBA',(W,H));sd=ImageDraw.Draw(support)
sd.ellipse((56.5,283.4,303.0,398.4),outline=(201,161,96,143),width=1)
dial=Image.alpha_composite(support,rgba(rgb,np.maximum(outer,inner*.57)))
base=Image.fromarray(restored.clip(0,255).astype(np.uint8),'RGB').convert('RGBA')
# Four stop architecture: distant restored sky (0.14), exact star middle (0.72),
# exact brass ring near (1.35). Non-image typography overlays remain screen fixed.
def shift(a,k,m,pivot=(180,341)):
    # PIL expects inverse matrix. Pivot is the optical center of the approved source.
    s=1+k*m[2];dx=k*m[0];dy=k*m[1]
    cx,cy=pivot
    return a.transform((W,H),Image.Transform.AFFINE,(1/s,0,cx-(cx+dx)/s,0,1/s,cy-(cy+dy)/s),Image.Resampling.BICUBIC)
grad=clamp((y-143)/58)*clamp((496-y)/49)
grad_image=Image.fromarray((grad*255).astype(np.uint8),'L')
source_font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',10)
for name,layer in [('backdrop',base),('middle-star',star),('foreground-dial',dial)]:
  layer.save(P/f'compass-layer-{name}.png')
claims=[]
proc=sp.Popen(['ffmpeg','-v','error','-nostdin','-f','rawvideo','-pixel_format','rgb24','-video_size','360x640','-framerate',str(FPS),'-i','-','-an','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709','-pix_fmt','yuv420p','-c:v','libx264','-crf','18','-movflags','+faststart','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(OUT)],stdin=sp.PIPE)
for n in range(FPS*SECONDS):
    p=n/(FPS*SECONDS-1);s=p*p*(3-2*p)
    move=(-11+22*s,4-8*s,.15*s)
    back=Image.composite(shift(base,.16,move),base,grad_image)
    # Slight horizon bloom, not an independent asset and not sold as Flow footage.
    bloom=np.exp(-(((x-(204+19*s))/157)**2+((y-325)/104)**2)*2.5)*grad
    arr=np.array(back).astype(np.float32);arr[:,:,:3]=arr[:,:,:3]+bloom[:,:,None]*[14,17,21]
    back=Image.fromarray(arr.clip(0,255).astype(np.uint8),'RGBA')
    back=Image.alpha_composite(back,shift(star,.70,move))
    back=Image.alpha_composite(back,shift(dial,1.34,move))
    d=ImageDraw.Draw(back)
    d.rectangle((20,605,340,630),fill='#0e1b27')
    d.text((25,612),'APPROVED COMPASS / THREE DEPTH PLANES',font=source_font,fill='#efcaaa')
    proc.stdin.write(back.convert('RGB').tobytes())
    if n in [0,48,95]:
       claims.append({'frame':n,'camera':move,'translations':{name:[round(k*move[0],3),round(k*move[1],3)] for name,k in [('backdrop',.16),('mid_compass',.70),('foreground_ring',1.34)]}})
proc.stdin.close()
if proc.wait()!=0:raise RuntimeError('MP4 encoding failed')
sp.run(['ffmpeg','-v','error','-xerror','-i',str(OUT),'-f','null','-'],check=True)
video=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(OUT)]))['streams'][0]
assert video['codec_name']=='h264' and str(video['nb_frames'])=='96' and float(video['duration'])==4
report={'file':OUT.name,'sha256':sha(OUT.read_bytes()),'scope':'Technical acceptance only; silent B-roll intended under its existing Phase I narration; not public release or presenter approval. No Flow, GPT image or new soundtrack.',
        'model':'Separate depth planes with a retouched source sky; exact source RGB incorporated in foreground and midground mattes, with a subtle drawn support under the brass ring; approved typography held fixed.',
        'source':{'asset':'mxtm.scene.compass','version':'v4','authorization':'approved technical demo, not an unrestricted public reuse grant','retainedPhaseIMaster':'../Motion-Studio-Demo.mp4','retainedPhaseIMasterSha256':sha(F.read_bytes()),'sourceFrameTimeSeconds':TIME,'zeroBasedFrame':480,'sourceExtractedPng':SOURCE.name,'sourceExtractedPngSha256':sha(source_bytes),'registeredCodeSha256':sha((P.parent/'studio.js').read_bytes())},
        'narrationPlacement':{'shot':'S03','alignmentSeconds':TIME,'cue':'A single timeline conducts the typography, the camera, the light, the voice and the music.'},
        'output':{k:video[k] for k in ['codec_name','width','height','r_frame_rate','nb_frames','duration','color_space']},'layerPixelCounts':{'mid_compass':int(np.sum(star_alpha>.2)),'foreground_dial':int(np.sum(outer>.2))},'sampledMotion':claims,'verifiedFullDecode':True}
(P/'compass-parallax-checkpoint-v2-qa.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
