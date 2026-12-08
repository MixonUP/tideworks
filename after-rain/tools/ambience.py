"""Render location-specific harbour Foley for the three camera moves."""
import json, subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
root=Path(__file__).resolve().parents[1]
folder=root/'audio';folder.mkdir(exist_ok=True,parents=True);rate=48000;length=60
rng=np.random.default_rng(8149)
t=np.arange(rate*length)/rate
foley=np.zeros((len(t),2),dtype=np.float32)
def band(n,lo,hi):
    return sosfilt(butter(3,(lo,hi),btype='bandpass',fs=rate,output='sos'),rng.normal(size=n))
def place(at,x,vol,pan):
    i=round(rate*at);n=min(len(x),len(foley)-i)
    if n<=0:return
    theta=(pan+1)*np.pi/4
    foley[i:i+n]+=x[:n,None]*np.array([np.cos(theta),np.sin(theta)])*vol
def envelope(v,knots,levels):return np.interp(v,knots,levels)
wet_edge=envelope(t,[0,16,19,26,34,41,51,60],[.17,.23,.49,.59,.63,.36,.25,.16])
for pan in (-.77,.68):
    gust=.77+.14*np.sin(t*.68+pan)+.09*np.sin(t*1.41-pan)
    place(0,band(len(t),120,1450)*gust,.025,pan)
    place(0,band(len(t),480,4100)*wet_edge*gust,.040,pan)
for at in np.arange(.49,18.75,.69):
    u=np.arange(round(.34*rate))/rate
    soft=np.sin(2*np.pi*(56*u+2.4*(1-np.exp(-u/.026))))*np.exp(-u/.048)
    grit=band(len(u),410,2700)*np.exp(-u/.059)
    place(at,(soft+1.1*grit)*(1-np.exp(-u/.003)),rng.uniform(.021,.036),rng.uniform(-.31,.27))
for at in rng.uniform(19,41,45):
    u=np.arange(int(rate*rng.uniform(.09,.26)))/rate
    place(at,band(len(u),650,5200)*np.exp(-u/.058)*(1-np.exp(-u/.012)),rng.uniform(.015,.031),rng.uniform(-.87,.85))
fade=envelope(t,[0,.15,58.4,60],[0,1,1,0])
foley*=fade[:,None]
foley-=foley.mean(axis=0)
wavfile.write(folder/'Harbour_Foley.wav',rate,np.asarray(np.clip(foley,-1,1)*32767,dtype='<i2'))
