import numpy as np,wave,subprocess
from clips import CLIPS
SR=48000;r=np.random.default_rng(3)
def souffle():
    n=int(.22*SR);t=np.linspace(0,1,n);x=np.convolve(r.standard_normal(n),np.ones(9)/9,'same');return x*np.sin(np.pi*t)**2*.34
def pop():
    n=int(.09*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*np.cumsum(900*np.exp(-t*28)+260)/SR)*np.exp(-t*45)*.36
for n,c in CLIPS.items():
    w=wave.open(f'out/m_{n}.wav');a=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32767*.8;a=a.copy()
    def add(t,s):
        i=max(0,int(t*SR));s=s[:len(a)-i];a[i:i+len(s)]+=s[:,None]
    for s in c['scenes'][1:]: add(s['t']-.11,souffle())
    add(c['tfin']-.11,souffle())
    for s in c['scenes']:
        for x in s.get('a',[]): add(x['t'],pop())
    a=np.clip(a,-.97,.97)
    with wave.open('out/x.wav','wb') as o:o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((a*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'out/{n}.mp4','-i','out/x.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',f'out/Clip_{n}.mp4'],check=True)
