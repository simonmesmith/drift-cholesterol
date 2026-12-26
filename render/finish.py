"""Finish the 60 s film. Run without parameters to use the supplied textless plates.
For the initial build use --frames /path/to/pngs --store-plates.
This script doesn't need the native ray tracer. It accepts the original 1080 x 1350
PNGs, or a 30 fps 1080 x 1350 picture master without screen graphics.
"""
from pathlib import Path
import argparse, subprocess as sp, sys, time, os, json
import numpy as np, cv2
from illustration import ROOT,Draw
from titles import draw_overlays,caption,CUES
cv2.setNumThreads(1)
FILM=ROOT/'film'
W,H,N,FPS=1080,1350,1800,30
RAW=['-f','rawvideo','-pix_fmt','rgb24','-s:v',f'{W}x{H}','-r',str(FPS),'-i','pipe:0']
HEADER=['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y','-filter_threads','1']
MIX=ROOT/'audio'/'Mix.wav'
def encoder(dest,crf=14,audio=False,share=False):
    cm=HEADER+RAW
    if audio:cm+=['-i',str(MIX),'-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','192k','-ar','48000','-ac','2']
    else:cm+=['-an']
    cm+=['-vf','scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1','-c:v','libx264','-preset','fast','-profile:v','high','-level:v','4.1','-crf',str(crf),'-g','60','-threads:v','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv']
    if share:cm+=['-maxrate','12M','-bufsize','16M']
    cm+=['-metadata','title=Drift | A cholesterol test without a needle?','-metadata','comment=Research concept. Simulated data. Clinical accuracy is unproven.','-movflags','+faststart',str(dest)]
    return sp.Popen(cm,stdin=sp.PIPE)
def plate_reader(p,length=N):
    # Explicit 709 conversion prevents a double Rec.601 / Rec.709 transform on re-edits.
    dec=sp.Popen(HEADER+['-threads','2','-i',str(p),'-frames:v',str(length),'-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24','-an','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
    try:
        for f in range(length):
            b=dec.stdout.read(W*H*3)
            if len(b)!=W*H*3:raise ValueError(f'Textless plate was short at {f}')
            yield np.frombuffer(b,'u1').reshape((H,W,3))
    finally:
        if f+1<length and dec.poll() is None:dec.terminate()
        dec.stdout.close();dec.wait()
def pngs(path):
    for f in range(N):
        p=path/f'{f:04d}.png'
        if not p.exists():raise FileNotFoundError(p)
        raw=cv2.imread(str(p))
        if raw is None or raw.shape!=(H,W,3):raise ValueError('wrong plate: '+str(p))
        yield cv2.cvtColor(raw,cv2.COLOR_BGR2RGB)
def srt_time(t):
    k=round(t*1000);return f'{k//3600000:02d}:{k//60000%60:02d}:{k//1000%60:02d},{k%1000:03d}'
def captions_to_srt():
    body='\n\n'.join(f'{i+1}\n{srt_time(a)} --> {srt_time(b)}\n{t}' for i,(a,b,t) in enumerate(CUES))
    (FILM/'Drift.srt').write_text(body+'\n',encoding='utf-8')
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--frames',type=Path,help='folder containing 0000.png ... 1799.png')
    parser.add_argument('--plates',type=Path,default=FILM/'Plates.mp4',help='textless plate movie used when --frames is omitted')
    parser.add_argument('--store-plates',action='store_true',help='write a textless master when rendering from frames')
    parser.add_argument('--output',type=Path,default=ROOT/'masters')
    parser.add_argument('--preview-count',type=int,default=N,help='encode the first N frames for a timing check, limited to silent intermediate files')
    args=parser.parse_args()
    if args.store_plates and not args.frames:parser.error('Use --store-plates only with --frames')
    out=args.output;out.mkdir(parents=True,exist_ok=True)
    if not 0 < args.preview_count<=N:parser.error('Invalid preview frame count')
    final=args.preview_count==N
    vc=encoder(out/'Drift.mp4',15,audio=final,share=True)
    pt=encoder((FILM if final else out)/'Picture.mp4',13)
    outputs=[vc,pt]
    if args.store_plates:
        txt=encoder((FILM if final else out)/'Plates.mp4',13)
        outputs.append(txt)
    dest=pngs(args.frames) if args.frames else plate_reader(args.plates,args.preview_count)
    tick=time.time()
    startup=True
    try:
        for i,img in enumerate(dest):
            t=i/FPS
            if args.store_plates:txt.stdin.write(img.data)
            d=Draw(W,H,src=img)
            draw_overlays(d,t)
            pt.stdin.write(d.pixels().data)
            caption(d,t)
            vc.stdin.write(d.pixels().data)
            if (i+1)%100==0 or i in (0,9):print('frame',i+1,'of',args.preview_count,round((i+1)/(time.time()-tick),2),'fps',flush=True)
            if i+1>=args.preview_count:break
        startup=False
    finally:
        dest.close()
        for proc in outputs:proc.stdin.close()
        status=[proc.wait() for proc in outputs]
        if any(status) and not startup:raise RuntimeError('Encoder failed '+str(status))
    if final:
        sp.run(HEADER+['-i',str(FILM/'Picture.mp4'),'-i',str(MIX),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-movflags','+faststart',str(out/'Drift-clean.mp4')],check=True)
        captions_to_srt()
    print('Finished in',round(time.time()-tick,1),'seconds',flush=True)
if __name__=='__main__':main()
