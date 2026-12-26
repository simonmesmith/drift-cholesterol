"""Write an editable shot list & keyframes for native Blender reconstruction."""
import json,sys,math
from pathlib import Path
from choreography import *
from geometry import ROOT
import numpy as np
def export():
    shots=[]
    for i,(key,s,e) in enumerate(SHOT):
        if key=='difference':continue
        a=math.ceil(30*s-1e-8);b=min(1799,math.ceil(30*e-1e-8)-1)
        step=1 if key in ['vein','motion'] else 3
        times=sorted(set([*range(a,b,step),b]))
        obj,cam,fx=block(a/30)
        names=[n for n,m in obj]
        if key=='carriers':names.append('Sterol')
        keys=[]
        for f in times:
            obs,cam,fx=block(f/30)
            if len(obs)!=len(names):
                M=np.eye(4);M[:3,:3]*=.0001;M[:3,3]=[0,-.53,-1.1]
                obs.append(('Sterol',M))
            keys.append({'frame':f-a+1,'camera':np.round(cam[:10].astype(float),6).tolist(),'xforms':np.round(np.array([m[:3].reshape(-1) for n,m in obs]),6).tolist()})
        shots.append({'name':key,'index':i+1,'start':a,'frames':b-a+1,'models':names,'keys':keys})
    info={'fps':30,'shots':shots,'chapters':SHOT}
    (ROOT/'model'/'Blocking.json').write_text(json.dumps(info,indent=None,separators=(',',':')))
    (ROOT/'film'/'shots.json').write_text(json.dumps(SHOT,indent=2))
if __name__=='__main__':export()
