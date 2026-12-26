"""Generate camera-original plates that can be used in the supplied timeline without titles."""
from photography import *
import argparse, subprocess
def run():
    parser=argparse.ArgumentParser()
    parser.add_argument('names',nargs='*',help="render only these named shots, or all")
    parser.add_argument('--fps',type=int,default=30)
    parser.add_argument('--width',type=int,default=1080)
    parser.add_argument('--samples',type=int,default=0)
    parser.add_argument('--folder',type=Path,default=ROOT/'work'/'plates')
    parser.add_argument('--overwrite',action='store_true')
    parser.add_argument('--only',type=float,nargs='*')
    args=parser.parse_args()
    st=Production(4)
    w=args.width;h=round(w*1.25);fps=args.fps
    folder=args.folder;folder.mkdir(exist_ok=True,parents=True)
    start=time.time();a=0
    print('Target resolution',w,h,'fps',fps)
    samples={'vein':4,'reveal':8,'detail':8,'arm':6,'tag':7,'difference':1,'carriers':7,'diffusion':7,'spectrum':7,'phone':7,'motion':4,'unknown':5,'split':6,'close':8}
    for n in range(60*fps):
        t=n/fps
        name,_,_=shot(t)
        if args.names and name not in args.names:continue
        if args.only is not None and n not in [round(x*fps) for x in args.only]:continue
        filename=folder/f'{n:04d}.png'
        if filename.exists() and not args.overwrite:continue
        frame,info,dep=st.plate(t,w,h,args.samples or samples[name])
        tmp=filename.with_suffix('.part.png')
        save(tmp,frame)
        tmp.rename(filename)
        a+=1
        if a<4 or a%60==0:
            print(f'{n}  {name}  t = {t:0.2f}, frames this pass {a}, seconds per frame {(time.time()-start)/a:.2f}',flush=True)
    print('Completed',a,'frames in',time.time()-start)
if __name__=='__main__':run()

