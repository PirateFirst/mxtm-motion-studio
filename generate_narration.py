import sys, os, json, subprocess, wave
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('--model',required=True)
parser.add_argument('--voices',required=True)
args=parser.parse_args()
from kokoro_onnx import Kokoro
import numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
p.mkdir(exist_ok=True,parents=True)
parts=[
("The atelier that learns to move","A workshop is not defined by the tools it possesses, but by what it can do with them. Welcome to the MXTM Motion Studio."),
("A repository becomes a workshop","Here, a script becomes a sequence. A sequence becomes a scene. And a scene becomes a film, composed from instruments we already own."),
("Memory in motion","A single timeline conducts the typography, the camera, the light, the voice and the music. Every frame has a purpose."),
("The improvement loop","When a production fails, we preserve the lesson. When it succeeds, we preserve the technique. The next film inherits both."),
("The atelier continues","We are not trying to produce mediocrity faster. We are building an atelier that learns to move. MXTM Technologies. We are better at getting better faster.")]
k=Kokoro(args.model,args.voices)
audio=[]; cues=[]; pos=0
for title, speech in parts:
    s,rate=k.create(speech,voice='am_michael',speed=1.2,lang='en-us')
    s=np.asarray(s,dtype=np.float32)
    # Fixed 0.38-second air before next scene
    a=np.concatenate((np.zeros(int(rate*.18),np.float32),s,np.zeros(int(rate*.38),np.float32)))
    cues.append(dict(title=title,spoken=speech,start=round(pos/rate,3),end=round((pos+len(a))/rate,3)))
    pos+=len(a); audio.append(a)
    print(title, cues[-1],flush=True)
out=np.concatenate(audio)
with wave.open('/tmp/mxtm-narration.wav','wb') as f:
 f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes(np.int16(np.clip(out,-1,1)*32767).tobytes())
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/mxtm-narration.wav','-codec:a','libmp3lame','-b:a','80k',str(p/'narration.mp3')],check=True)
(p/'narration-cues.json').write_text(json.dumps({'voice':'Kokoro am_michael v1.0; Pirate First narration, speed 1.2','duration':round(len(out)/rate,3),'scenes':cues},indent=2))
(p/'transcript.txt').write_text('\n\n'.join(speech for title,speech in parts)+'\n')
print('DURATION:',len(out)/rate)
