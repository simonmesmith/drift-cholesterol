"""Photography and render passes. Run from the root of the edit package."""
from studio import *
from choreography import *
from illustration import Draw,WIDTH,HEIGHT,measure,paint,TEXT,MINT,GOLD,INK,PALE
import phone as mobile
import sys
def camera_blur(img,depth,opt):
    focus,amount,cap=opt
    if not focus:return img
    W=img.shape[1];scale=W/1080.
    # Multi-band circle of confusion. Foreground and screen edges are oversampled.
    radius=np.minimum(cap,np.abs(depth-focus)*amount)
    radius[depth>9e5]=min(cap,amount*focus)
    co=np.array([0,1.25,3.9,8,17.5])
    out=img.copy()
    for r0,r in zip(co,co[1:]):
        if r0>cap:break
        if r*scale<.38:continue
        if r<3.8:
            blur=cv2.GaussianBlur(img,(0,0),.74*r*scale)
        else:
            sf=max(1,int(np.round(r*scale*.45)))
            v=cv2.resize(img,(W//sf,img.shape[0]//sf),interpolation=cv2.INTER_AREA) if sf>1 else img
            v=cv2.GaussianBlur(v,(0,0),.79*r*scale/sf)
            blur=cv2.resize(v,(W,img.shape[0]),interpolation=cv2.INTER_LINEAR) if sf>1 else v
        alpha=np.minimum(1.,np.maximum(0.,(radius-r0)/(r-r0))).astype('f')
        out=cv2.blendLinear(out,blur,1-alpha,alpha)
    return out
def bloom(img,amt=.23,threshold=191,sigma=10):
    h,w=img.shape[:2]
    bright=cv2.resize(img,(w//4,h//4),interpolation=cv2.INTER_AREA)
    hi=cv2.subtract(bright,(threshold,threshold,threshold,0))
    b=cv2.GaussianBlur(hi,(0,0),max(.4,sigma*w/4320))
    return cv2.addWeighted(img,1,cv2.resize(b,(w,h)),amt,0.)
def fog(t,im,phase):
    # Sparse bokeh on separate physical planes. A visual depth cue, not assay data.
    dc=Draw(im.shape[1],im.shape[0],src=im)
    rng=np.random.default_rng(108)
    if phase=='vein' or phase=='motion':
        fast=phase=='motion'
        u=t-45.1 if fast else t
        dc.gradient(0,0,0,430,['#20050D']*2,[.73,0])
        dc.gradient(0,865,0,1350,['#21060c']*2,[0,.6])
        dc.radial(862,383,583,'#f77528',.099)
        for j in range(187):
            r=rng.uniform(.5,3.8)
            xx,yy=(rng.uniform(-100,1220),rng.uniform(-170,1550))
            v=(r+2)*(121 if fast else 40)
            x=((xx+u*v+40)%1200)-40
            y=yy-.24*x+35*np.sin(r+u*.88)
            alpha=.15+.26*sin(1.55*u+r*9+xx)**2
            if j<25:dc.circle(x,y,r*3,'#ffc4a5',alpha*.38,blur=5.5)
            else:dc.circle(x,y,r*.69,'#ffd3a8',alpha,blur=r*.4)
    else:
        for j in range(195):
            z=rng.uniform(1.1,4.7);r=1.45*z
            x,y=rng.uniform(-140,1180),rng.uniform(-162,1460)
            u=t-26.8
            x=(x+u*10+16*cos(u*.43+y)+80)%1240-80;y+=14*sin(u*.61+x)
            alpha=rng.uniform(.03,.24)*(.63+.38*sin(u+x))
            if j<24:dc.circle(x,y,r*1.68,MINT,alpha*.66,blur=6)
            else:dc.circle(x,y,.35*r,MINT,alpha,blur=.9)
    return dc.pixels()
class Production:
    def __init__(self,threads=4):
        self.st=optics.Studio(threads)
        self.cache={}
    def key(self,name):
        if name not in self.cache:
            if name=='Drift':self.cache[name]=device(self.st)
            elif name=='RF':self.cache[name]=addmodel(self.st,'Drift',lambda g,p,m:int(g[:2]) in [8,9] and not p.startswith(('Shielded feed','Travel carriage','Depth slide')),tag='-rf')
            else:self.cache[name]=addmodel(self.st,name)
        return self.cache[name]
    def plate(self,t,w,h,samples=2,fx=True):
        n,u,k=shot(t);blocks,info,opt=block(t)
        if n=='phone':mobile.tex(self.st,u,2 if w<=1180 else 3)
        arrange(self.st,[(self.key(part),m) for part,m in blocks])
        rgb,dep=self.st.frame(w,h,info,samples)
        if fx:
            rgb=camera_blur(rgb,dep,opt)
            if n in ('motion','vein'):
                rgb=bloom(rgb,.44,141,17)
                rgb=fog(t,rgb,n)
            elif n in ('carriers','diffusion','spectrum','split','difference'):
                rgb=bloom(rgb,.50,179,14);rgb=fog(t,rgb,n)
            elif n in ('tag','arm','detail','reveal','unknown','close'):
                rgb=bloom(rgb,.31,201,8)
        return rgb,info,dep
if __name__=='__main__':
    st=Production()
    for stamp in sys.argv[1:]:
        t=float(stamp);start=time.time()
        im,info,d=st.plate(t,560,700,2)
        print(stamp,shot(t)[0],round(time.time()-start,3))
        save(str(ROOT/'work'/'previews')+'/shot'+stamp+'.png',im)

