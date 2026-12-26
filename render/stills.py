"""Render publication stills and the optional 4:5 cover. All geometry is shared with the film."""
from photography import *
from titles import letters
import argparse
def shoot(which='all',res=1):
    out=ROOT/'design'/'stills';out.mkdir(parents=True,exist_ok=True)
    st=optics.Studio(2)
    def render(label,w,h,cam,n=8,poster=False):
        if which not in [label,'all']:return
        a,b=round(w*res),round(h*res)
        image,depth=st.frame(a,b,cam,n if res>.59 else 2)
        image=bloom(image,.29,204,9)
        save(out/(label+'.png'),image)
        if poster:
            d=Draw(a,b,src=image)
            d.text('A cholesterol test',540,162,118,500,INK,'c',kern=-5.)
            d.text('without a needle?',540,309,147,'i','#125759','c',kern=-2.77)
            letters(d,82,1252,INK,.83,1.)
            d.credit(1002,1243,'RESEARCH CONCEPT',1,INK,'r',27)
            cv2.imwrite(str(ROOT/'design'/'Cover.jpg'),cv2.cvtColor(d.pixels(),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,96])
        print('Still',label,a,b,flush=True)
    if which in ['all','Hero','Portrait']:
        k=device(st);arrange(st,[(k,mtx())])
        render('Hero',1800,1020,sceneopts(cam=(534,-1053,478),at=(-39,-43,147),width=745,light=.15,top='#afcdcc',bottom='#f3eee0'),12)
        render('Portrait',1440,1800,sceneopts(cam=(436,-928,451),at=(0,-24,193),width=525,light=.16,top='#b9d8d5',bottom='#f2eddf'),12,True)
    if which in ['all','Mechanism']:
        components=[]
        # Exploded side view in the same millimetre coordinate system.
        for group,displacement in [((2,),-287),((7,),-233),((8,9,10),-113),((6,),0),((1,3),244),((4,),244),((5,),-412)]:
            k=addmodel(st,'Drift',lambda g,p,m:int(g[:2]) in group,tag='-exploded-'+str(group[0]),ray=48 if res>.6 else 0)
            components.append((k,mtx((0,displacement,0))))
        arrange(st,components)
        render('Mechanism',1980,851,sceneopts(cam=(1840,-1570,965),at=(0,-104,150),width=1184,top='#a8c8cc',bottom='#e5e4db',light=.28,shadow=0,power=1.03),8)
    if which in ['all','Monitor']:
        k=addmodel(st,'Phone');arrange(st,[(k,mtx(angles=(85,-3,-9)))])
        mobile.tex(st,2.82,3)
        render('Monitor',786,1250,sceneopts(cam=(11,-457,27),at=(0,0,0),width=111,light=.21,look=5,shadow=0),9)
    if which in ['all','Pair']:
        objects=[(addmodel(st,'LDL'),mtx((-.73,.03,.04),(-7,38,6),.72)),
                 (addmodel(st,'HDL'),mtx((.72,0,0),(59,-23,-94),.72*10/22))]
        arrange(st,objects)
        render('Pair',1472,759,sceneopts(cam=(.02,-9,.2),at=(-.15,0,.07),width=3.53,look=4,shadow=0,top='#04131b',bottom='#123239',p=(10.,15.)),9)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--only',default='all');parser.add_argument('--res',default=1.,type=float)
    args=parser.parse_args()
    shoot(args.only,args.res)
