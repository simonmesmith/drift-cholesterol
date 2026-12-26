"""Stereo master. Edits happen at 64s and conform to 60 seconds at delivery."""
import subprocess as sp, numpy as np, soundfile as sf
from scipy import signal as ss
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from pathlib import Path
base=Path(__file__).resolve().parents[1]/"audio"
sr=48000
def db(x):return 10**(x/20)
def highpass(x,hz):return ss.sosfilt(ss.butter(2,hz,fs=sr,btype='highpass',output='sos'),x,axis=0)
def smooth(x,t):
 return uniform_filter1d(x,int(sr*t),axis=0,mode='nearest')
a,_=sf.read(base/'Narration.wav')
a=highpass(a,82)
b,a1=ss.iirpeak(3750,0.85,fs=sr);a+=0.16*ss.lfilter(b,a1,a)
b,a1=ss.iirpeak(480,1.1,fs=sr);a-=.1*ss.lfilter(b,a1,a)
env=np.sqrt(abs(smooth(a*a,.075)))
dyn=smooth(maximum_filter1d(env,int(.085*sr)),.15)
gain=np.interp(dyn,db(np.array([-56,-42,-34,-25,-16,-10.])),db(np.array([-4,2,2.5,1,-2.0,-4.5])))
a=a*gain*db(5.2)
music,_=sf.read(base/'Score.wav')
music=highpass(music,30)
t=np.arange(len(music))/sr
duck=np.clip(smooth(maximum_filter1d(np.abs(a),int(.55*sr)),.22)*6,0,1)
volume=np.interp(t,[0,.34,4.4,5.7,6,7,14,15,27.5,28.5,30,39,43,47.5,48,50,51,53.7,54.3,58.4,60.4,63.5,64],[1.5,0,0,.8,-1,-3,-3,-4,-4,-2,-3.5,-4,-3,-3,-3,0,3,3,-1,-1,0,0,0])
music*=db(volume-3.7*duck)[:,None]
mixed=music+a[:,None]
lim=max(1,np.abs(mixed).max()/.9);print('narration rms',20*np.log10(np.mean(a*a)**.5),'bed',20*np.log10(np.mean(music**2)**.5),'peak',20*np.log10(np.max(abs(mixed))), 'lim',lim)
# Short lookahead peak control
lim=smooth(np.maximum(1,maximum_filter1d(np.max(np.abs(mixed),axis=1),round(sr*.026))/.82),.017)
mixed/=lim[:,None]
sf.write(base/'Mix64.wav',mixed,sr,subtype='PCM_24')
sp.run(['ffmpeg','-loglevel','error','-y','-i',str(base/'Mix64.wav'),'-af','atempo=1.066666667,apad=whole_dur=60,atrim=end=60,afade=t=out:st=59.72:d=0.28','-c:a','pcm_s24le',str(base/'Mix.wav')],check=True)

# Package timeline stems. Force a single shared time-stretch decision for
# both voices and music. Two full-scale master channels set the alignment.
# The three auxiliary signals travel at low amplitude in floating point.
from tempfile import TemporaryDirectory
with TemporaryDirectory() as td:
    d=Path(td)
    stem=np.column_stack([a,music])/lim[:,None]
    sf.write(d/'tracks.wav',np.column_stack([sf.read(base/'Mix64.wav')[0],stem/65536]),sr,subtype='FLOAT')
    sp.run(['ffmpeg','-loglevel','error','-y','-i',str(d/'tracks.wav'),'-af','atempo=1.066666667,apad=whole_dur=60,atrim=end=60,afade=t=out:st=59.72:d=0.28','-c:a','pcm_f32le',str(d/'print.wav')],check=True)
    r,fs=sf.read(d/'print.wav');split=r[:,2:]*65536
    summ=split[:,:1]+split[:,1:]
    actual,_=sf.read(base/'Mix.wav')
    dif=summ-actual
    print('Alignment on stereo vs multichannel conform, peak / RMS difference:',np.max(abs(dif)),np.mean(dif**2)**.5)
    for name,x in [('Voice-60',split[:,0]),('Music-60',split[:,1:])]:
        sf.write(base/(name+'.wav'),x,sr,subtype='PCM_24')

