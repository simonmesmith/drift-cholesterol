from geometry import *
from pathlib import Path
import cv2, time, os
try:
    import optics
except ImportError:
    optics=None   # finishing and scene export work without the optional CPU renderer
import json
cv2.setNumThreads(3)
def color(name):return lin(normalize_color(name))
def sceneopts(cam=(570,-900,456),at=(0,-20,153),up=(0,0,1),width=580,focus=0,time=0,power=1,light=0,shadow=1,look=1,top='#adc2c6',bottom='#e4dfd5',p=()):
    return np.array([*cam,*at,*up,width,focus,time,power,light,shadow,look,*color(top),*color(bottom),*p,*([0.]*(12-len(p)))],dtype='f')
def project(pos,info,w=1080,h=1350):
    cam=info[:3];at=info[3:6];up=info[6:9];f=unit(at-cam);right=unit(np.cross(f,up));u=np.cross(right,f)
    v=pos-cam;factor=w*np.linalg.norm(at-cam)/(info[9]*(v@f))
    return np.stack([w/2+(v@right)*factor,h/2-(v@u)*factor],-1)
def addmodel(st,name,accept=None,ray=0,radius=70,tag='',patch=None):
    f=np.load(MOD/(name+'.npz'))
    v=f['verts'];t=f['faces'];meta=json.loads(str(f['meta']));mat=json.loads(str(f['mats']))
    if patch:mat=patch(mat)
    allv=[];allt=[];imat=[];offs=0
    for group,part,ma,vo,vc,to,tc in meta:
        if accept and not accept(group,part,ma):continue
        ids=list(mat.keys()).index(ma)
        allv.append(v[vo:vo+vc]);allt.append(t[to:to+tc]+offs);offs+=vc;imat.append(np.full(tc,ids,dtype='i'))
    key=st.add(np.concatenate(allv),np.concatenate(allt),np.concatenate(imat),np.array(list(mat.values()),dtype='f'))
    af=MOD/(name+tag+'-ao.npy')
    if ray:
        s=time.time();a=st.bake(key,ray,radius);print('Baking occlusion',name+tag,len(a),round(time.time()-s,3),a.min(),a.mean())
        np.save(af,a)
    elif af.exists():st.ao_in(key,np.load(af))
    return key
def device(st,ray=0):return addmodel(st,'Drift',lambda g,*_:int(g[:2])<6 or int(g[:2])==10,ray,110)
def arrange(st,parts):
    st.arrange(np.array([x for x,v in parts],dtype='i'), np.array([v for x,v in parts],dtype='f'))
def save(file,img):
    Path(file).parent.mkdir(parents=True,exist_ok=True)
    ok=cv2.imwrite(str(file),cv2.cvtColor(img,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_PNG_COMPRESSION,2])
    if not ok:raise OSError(f'Failed to write {file}')
if __name__=='__main__':
    import sys
    st=optics.Studio(4);k=device(st,96 if '--bake' in sys.argv else 0)
    arrange(st,[(k,mtx())])
    for n,info in enumerate([
        sceneopts(cam=(537,-890,477),at=(0,-28,145),width=490,light=.17),
        sceneopts(cam=(-265,-825,318),at=(0,-36,151),width=540,light=-.08),
        sceneopts(cam=(0,-840,166),at=(0,-20,164),width=435,light=.38),
        sceneopts(cam=(533,-479,380),at=(114,-95,164),width=214,light=.44),
        sceneopts(cam=(-200,-580,435),at=(0,-122,273),width=233,light=.27),
        sceneopts(cam=(640,-670,679),at=(0,-25,147),width=548,power=1.1,light=-.18)
        ]):
        t=time.time()
        img,depth=st.frame(950,850,info,2)
        print(n,round(time.time()-t,3))
        save(str(ROOT/'work'/'previews')+'/product'+str(n)+'.png',img)

