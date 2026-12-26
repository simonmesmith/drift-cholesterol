"""Restrained editorial cues, synchronized to the one-minute version. Run after master_audio.py."""
import numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import resample_poly,sosfilt,butter
base=Path(__file__).resolve().parents[1]/"audio"
dry,rate=sf.read(base/'Effects.wav')
assert rate==48000
stem=np.zeros((60*rate,2))
def insert(first,last,at,peak,stretch=1.,pan=0.):
    y=dry[round(rate*first):round(rate*last)].copy()
    if stretch!=1:y=resample_poly(y,round(stretch*100),100,axis=0)
    fade=np.linspace(0.,1.,round(.013*rate))[:,None]**2
    y[:len(fade)]*=fade;y[-len(fade):]*=fade[::-1]
    y=y/max(1.e-8,np.max(abs(y)))*10**(peak/20)
    y*=np.array([1-max(0,pan),1+min(0,pan)])
    i=round(at*rate)
    stem[i:i+len(y)]+=y
# Short filtered pulse on opening and return to the bloodstream
insert(0,2.15,.035,-27,.79)
insert(0,2.15,45.08,-28,.86)
# The magnetic tag and its downstream pickup
insert(4.96,5.57,16.09,-21,1.09,-.21)
insert(7.37,7.94,19.61,-23,1.56,.20)
# A soft detail on the status display, then the phone haptic
insert(2.48,2.95,8.01,-27,1.27)
insert(9.71,10.32,43.026,-19,1.04)
sf.write(base/'Foley-60.wav',stem,rate,subtype='PCM_24')
narr=sf.read(base/'Voice-60.wav')[0]
music=sf.read(base/'Music-60.wav')[0]
out=narr[:,None]+music+stem
assert np.max(abs(out))<.88, np.max(abs(out))
sf.write(base/'Mix.wav',out,rate,subtype='PCM_24')
print('Effect peak',np.max(abs(stem)),'stereo L/R peak',np.max(abs(out),axis=0))
