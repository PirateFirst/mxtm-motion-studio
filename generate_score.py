"""Original deterministic instrumental score, no samples or external tracks."""
import numpy as np, wave, subprocess
from scipy.signal import butter,sosfilt
from pathlib import Path
sr=24000; dur=60; N=sr*dur
t=np.arange(N)/sr; stereo=np.zeros((N,2),dtype=np.float32)
rng=np.random.default_rng(203)
def add(s,at,amplitude,pan=0):
 i=int(at*sr); n=min(len(s),N-i)
 if n<=0:return
 stereo[i:i+n,0]+=s[:n]*amplitude*np.sqrt((1-pan)/2)
 stereo[i:i+n,1]+=s[:n]*amplitude*np.sqrt((1+pan)/2)
def hz(m):return 440*2**((m-69)/12)
def tone(m,d,attack=.5,release=1.1):
 tt=np.arange(int(sr*d))/sr; f=hz(m)
 env=np.minimum(tt/attack,1)*np.minimum((d-tt)/release,1)
 sig=np.sin(2*np.pi*f*tt+0.12*np.sin(2*np.pi*.24*tt))
 sig+=.21*np.sin(2*np.pi*f*2.003*tt)+.10*np.sin(2*np.pi*f*3*tt)
 return (sig*env).astype(np.float32)
# An original, restrained minor/modal cycle with sparse open voicings.
chords=[(45,57,60,64,67),(41,53,60,65,69),(48,55,60,62,67),(43,55,59,62,66)]
beat=.72; bar=beat*8
for j,start in enumerate(np.arange(0,dur,bar)):
 ch=chords[j%len(chords)]
 for k,m in enumerate(ch): add(tone(m,bar+1.1,1.25,1.6),start,.033 if k else .055,(k-2)*.22)
 for q in range(8):
  if q in (0,2,4,6):
   note=ch[1+(q//2)%4]+12
   tt=np.arange(int(sr*1.4))/sr
   bell=(np.sin(2*np.pi*hz(note)*tt)+.22*np.sin(2*np.pi*hz(note)*2.01*tt))*np.minimum(tt/.018,1)*np.exp(-tt*3.4)
   add(bell,start+q*beat,.023,(-1)**q*.4)
  if q%2==0:
   tt=np.arange(int(sr*.4))/sr
   kick=np.sin(2*np.pi*(54*tt+1.3*(1-np.exp(-tt*22))))*np.exp(-tt*15)*np.minimum(tt/.006,1)
   add(kick,start+q*beat,.052)
# Short fade-in/out on overall score, no narration-triggered ducking.
stereo*=np.minimum(t/.7,1)[:,None]*np.minimum((dur-t)/1.4,1)[:,None]
peak=np.max(np.abs(stereo)); stereo*=.34/max(peak,.01)
with wave.open('/tmp/mxtm-original-score.wav','wb') as f:
 f.setnchannels(2);f.setsampwidth(2);f.setframerate(sr);f.writeframes(np.int16(np.clip(stereo,-1,1)*32767).tobytes())
p=Path(__file__).resolve().parent / 'music.mp3'
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/mxtm-original-score.wav','-c:a','libmp3lame','-b:a','96k',str(p)],check=True)
print(p)
