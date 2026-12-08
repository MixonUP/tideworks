"""An original 24-bar piano miniature for the public edition. Source samples are CC BY 3.0."""
from pathlib import Path
import math, json, concurrent.futures, subprocess, hashlib, struct
from functools import lru_cache
import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt
import requests
root=Path(__file__).resolve().parents[1]
folder=root/'audio';folder.mkdir(exist_ok=True,parents=True);sampledir=root/'assets'/'salamander';sampledir.mkdir(exist_ok=True,parents=True)
commit='3382bf9496bba2486f5ab0de55a264d1dfc38404'
rate=48000; rng=np.random.default_rng(81527)
# Bass, three close-voiced harmonic tones, and a cantabile right hand in D-flat.
harmonies=[
 (37,(53,56,60)),(36,(51,56,60)),(34,(49,53,60)),(30,(49,53,58)),
 (39,(49,54,58)),(32,(48,54,58)),(37,(49,53,60)),(32,(48,51,58)),
 (34,(49,53,60)),(29,(48,51,56)),(30,(49,53,58)),(37,(48,53,56)),
 (39,(49,54,58)),(41,(49,56,60)),(30,(49,53,58)),(32,(48,54,58)),
 (37,(53,56,60)),(36,(51,56,60)),(34,(49,53,60)),(30,(49,53,58)),
 (39,(49,54,58)),(32,(48,54,58)),(37,(49,53,60)),(37,(49,53,56))]
melodies=[
 [(.50,65,.66),(1.24,68,.65),(2.00,72,.90)],[(0,70,1.34),(1.50,68,.56),(2.23,63,.68)],
 [(0,65,1.75),(2,68,.60),(2.67,70,.33)],[(0,73,2.1),(2.20,72,.65)],
 [(0,70,1.11),(1.30,66,.66),(2.05,63,.78)],[(0,65,.62),(.72,66,.52),(1.39,68,1.48)],
 [(0,65,1.61),(1.85,63,.78)],[(0,61,1.80),(2.46,63,.38)],
 [(0,65,.66),(.85,68,.56),(1.60,72,.66),(2.42,75,.48)],[(0,72,1.30),(1.50,68,.52),(2.14,65,.76)],
 [(0,70,.64),(.75,73,.65),(1.50,77,1.38)],[(0,75,1.27),(1.5,73,.69),(2.25,68,.63)],
 [(0,70,.62),(.75,73,.65),(1.5,78,.75),(2.32,77,.53)],[(0,77,1.35),(1.5,75,.65),(2.25,72,.60)],
 [(0,73,.66),(.75,70,.63),(1.5,66,1.36)],[(0,68,2.08),(2.51,63,.38)],
 [(.38,77,.75),(1.22,80,.66),(2,84,.82)],[(0,82,1.28),(1.53,80,.53),(2.2,75,.68)],
 [(0,77,1.18),(1.41,72,.68),(2.18,68,.72)],[(0,73,2.04),(2.25,70,.63)],
 [(0,66,.68),(.81,70,.61),(1.52,73,1.32)],[(0,72,1.34),(1.55,68,1.30)],
 [(0,65,1.48),(1.76,63,.98)],[(0,61,2.68)]]
dur=np.array([2.35,2.31,2.32,2.54,2.29,2.31,2.46,2.67,2.29,2.31,2.36,2.31,2.26,2.31,2.41,2.52,2.35,2.32,2.33,2.49,2.40,2.51,2.69,3.55])
dur*=58.1/dur.sum();starts=np.r_[.26,.26+dur.cumsum()]
events=[]
def note(t,midi,length,vel,role):
    events.append((max(0,t),midi,length,int(vel),role))
for bar,((bass,chord),mel) in enumerate(zip(harmonies,melodies)):
    beat=dur[bar]/3;at=starts[bar];exp=np.interp(bar,[0,3,7,10,14,16,19,23],[.81,.94,.76,.98,1.08,1.15,.98,.69])
    note(at,bass,dur[bar]*.85,round(46*exp),'bass')
    if bar in (3,10,16,17):note(at+.014,bass+12,dur[bar]*.37,round(35*exp),'bass')
    pattern=[(.50,0),(1.05,1),(1.53,2),(2.1,1),(2.58,2)]
    if bar%4==3:pattern=[(.55,0),(1.05,1),(1.1,2),(2.1,0)]
    if bar==23:pattern=[(.13,0),(.21,1),(.34,2),(1.04,2)]
    for off,idx in pattern:
        note(at+off*beat+rng.normal(0,.013),chord[idx],min(.96,dur[bar]-off*beat+.05),round((36+4*(idx==1))*exp),'accomp')
    for off,n,beats in mel:
        note(at+off*beat+.022+rng.normal(0,.008),n,beats*beat+.09,round((62+4*np.sin(off+bar*.28))*exp),'melody')
def sample_choice(n,vel):
    key=min(range(21,109,3),key=lambda k:abs(n-k))
    layer=3 if vel<39 else 6 if vel<56 else 9
    pc=['C','Cs','D','D#','E','F','F#','G','Gs','A','As','B'][key%12]
    return key,f'{pc}{key//12-1}v{layer}.flac'
keys={sample_choice(n,v)[1] for _,n,_,v,_ in events}
api='https://api.github.com/repos/sfzinstruments/SalamanderGrandPiano/git/trees/'+commit
meta=requests.get(api,params={'recursive':'1'},timeout=30);meta.raise_for_status()
tree={v['path'].split('/')[-1]:v for v in meta.json()['tree'] if v['path'].endswith('.flac')}
def fetch(k):
    if k not in tree:raise ValueError((k,list(tree)[:5]))
    spec=tree[k];dest=sampledir/k
    if not dest.exists():
        r=requests.get('https://raw.githubusercontent.com/sfzinstruments/SalamanderGrandPiano/'+commit+'/'+requests.utils.quote(spec['path'],safe='/'),timeout=80);r.raise_for_status();dest.write_bytes(r.content)
    data=dest.read_bytes()
    if hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()!=spec['sha']:raise ValueError(k)
with concurrent.futures.ThreadPoolExecutor(max_workers=7) as pool:list(pool.map(fetch,sorted(keys)))
@lru_cache(maxsize=64)
def sample(k):
    r=subprocess.run(['ffmpeg','-v','error','-i',str(sampledir/k),'-t','8','-f','f32le','-c:a','pcm_f32le','-ar',str(rate),'-ac','2','pipe:1'],check=True,capture_output=True)
    return np.frombuffer(r.stdout,dtype='<f4').reshape(-1,2)
audio=np.zeros((rate*60,2),np.float64)
for at,n,hold,v,role in events:
    base,k=sample_choice(n,v);data=sample(k)
    factor=2**((n-base)/12)
    release=.48 if role!='bass' else .78
    if at>starts[-2]-.1:release=1.55
    start=round(at*rate);length=min(len(audio)-start,int((hold+release*3.1)*rate),int((len(data)-1)/factor))
    ix=np.arange(length)*factor;ii=ix.astype(int);frac=(ix-ii)[:,None]
    snd=data[ii]*(1-frac)+data[ii+1]*frac
    ref=np.sqrt(np.mean(data[1200:9500]**2))+.00001
    target=.037*(v/48)**1.65*(1.10 if role=='melody' else .80 if role=='accomp' else 1.0)
    env=np.exp(-np.maximum(np.arange(length)/rate-hold,0)/release)
    audio[start:start+length]+=snd*(target/ref)*env[:,None]
# Short early reflections preserve the attack and cross-feed the stereo room.
irlen=int(rate*.98);tt=np.arange(irlen)/rate
for ch in range(2):
    ir=sosfilt(butter(2,[120,5600],fs=rate,btype='bandpass',output='sos'),rng.normal(size=irlen))*np.exp(-tt*7.7)
    ir[:int(.022*rate)]=0;ir=ir/np.linalg.norm(ir)*.11
    audio[:,ch]+=fftconvolve(audio[:,ch]*.79+audio[:,1-ch]*.21,ir,mode='full')[:len(audio)]
audio*=np.minimum(1,np.maximum(0,(60-np.arange(len(audio))/rate)/.70))[:,None]
audio*=.81/max(abs(audio).max(),1e-9)
wavfile.write(folder/'Glassworks_Nocturne.wav',rate,(audio*32767).astype('<i2'))
# Standard MIDI file for anyone wishing to perform or rearrange the cue.
def vlq(val):
    a=[val&127];val>>=7
    while val:a.insert(0,(val&127)|128);val>>=7
    return bytes(a)
msgs=[]
for at,n,hold,v,role in events:
    msgs.append((round(at*960),bytes((0x90,n,v))));msgs.append((round((at+hold)*960),bytes((0x80,n,0))))
buf=bytearray(b'\x00\xff\x51\x03\x0f\x42\x40\x00\xc0\x00');last=0
for tick,msg in sorted(msgs):buf+=vlq(tick-last)+msg;last=tick
buf+=b'\x00\xff\x2f\x00'
(folder/'Glassworks_Nocturne.mid').write_bytes(b'MThd'+struct.pack('>IHHH',6,0,1,960)+b'MTrk'+struct.pack('>I',len(buf))+buf)
(folder/'piano_credits.json').write_text(json.dumps(dict(composition='Glassworks Nocturne',measures=24,notes=len(events),instrument='Salamander Grand Piano V3, Yamaha C5',author='Alexander Holm',license='CC BY 3.0',source='https://sfzinstruments.github.io/pianos/salamander/',revision=commit,samples_used=sorted(keys)),indent=2))
print('Completed',len(events),'notes',len(keys),'verified samples')
