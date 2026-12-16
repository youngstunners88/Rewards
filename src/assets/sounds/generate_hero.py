"""Builds hero-fanfare.mp3: heroic brass-like fanfare + rising sweep + shimmer. Needs numpy + ffmpeg."""
import numpy as np, subprocess, wave, os
SR = 44100
def tone(f, d, vol=0.5, brass=True):
    t = np.arange(int(SR*d))/SR
    w = sum((1/h)*np.sin(2*np.pi*f*h*t) for h in (range(1,8) if brass else (1,2)))
    env = np.minimum(1, t/0.03) * np.exp(-1.2*np.maximum(0, t-d*0.55)) * np.minimum(1,(d-t)/0.08)
    return vol*w*env/ (3 if brass else 1.5)
def place(buf, sig, at):
    i = int(at*SR); buf[i:i+len(sig)] += sig[:len(buf)-i]
total = 4.2
buf = np.zeros(int(SR*total))
# rising sweep
t = np.arange(int(SR*0.9))/SR
sweep = 0.25*np.sin(2*np.pi*(200*t + 700*t**2))*np.minimum(1,t/0.1)*np.minimum(1,(0.9-t)/0.1)
place(buf, sweep, 0.0)
# fanfare: G4 G4 G4 C5 (held) then E5 G5 C6 chord
notes = [(392,0.18,0.9),(392,0.18,1.1),(392,0.18,1.3),(523.25,0.7,1.5)]
for f,d,at in notes: place(buf, tone(f,d), at)
for f in (523.25, 659.25, 783.99, 1046.5):
    place(buf, tone(f, 1.6, 0.45), 2.3)
# shimmer sparkles
rng = np.random.default_rng(7)
for k in range(14):
    f = rng.choice([1568, 1760, 2093, 2349, 2637]); at = 2.4 + k*0.1
    tt = np.arange(int(SR*0.35))/SR
    place(buf, 0.12*np.sin(2*np.pi*f*tt)*np.exp(-9*tt), at)
buf = buf/np.max(np.abs(buf))*0.85
pcm = (buf*32767).astype('<i2')
with wave.open('/tmp/hero.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
out = os.path.join(os.path.dirname(__file__), 'hero-fanfare.mp3')
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/hero.wav','-b:a','128k',out], check=True)
print('wrote', out)
