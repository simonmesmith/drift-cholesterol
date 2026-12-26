"""Information hierarchy, shot typography and the two-channel assay illustration.
All elements are drawn on a 1080 x 1350 design grid before export.
"""
from illustration import *
from studio import project
from choreography import block,shot
from math import sqrt
CUES=json.loads((ROOT/'film'/'captions.json').read_text())
def caption(d,t):
    for j,(start,end,s) in enumerate(CUES):
        if start<=t<end:
            lines=s.split('\n')
            fs=46.75
            k=-1.21
            maxw=max(measure(q,fs,500,k) for q in lines)
            y=1184 if len(lines)==1 else 1134
            # center on a dynamic-width deep translucent ink strip
            if maxw>914:
                fs*=913/maxw
                maxw=max(measure(q,fs,500,k) for q in lines)
            d.rect(540-maxw/2-26,y-5,maxw+52,54*len(lines)+32,19,'#051114',.86)
            for i,q in enumerate(lines):
                d.text(q,540,y+54.6+i*54,fs,500,'#ffffff','c',kern=k)
            break
def letters(d,x,y,clr=TEXT,scale=1,opacity=1):
    d.logo(x+40*scale,y-39*scale,50.2*scale,clr,opacity)
    d.text('Drift',x+108*scale,y,101*scale,'g700',clr,op=opacity,kern=-5.2*scale)
def traceword(d,x,y,text,sz,style,clr,local,align='l',op=1,kern=None):
    f=out(local,0,.56);h=smooth(local,0,.29)*op
    if f<.001:return
    d.c.save()
    d.c.clipRect(skia.Rect.MakeLTRB(0,y-sz*1.4,1080,y+sz*.35))
    d.text(text,x,y+sz*.28*(1-f),sz,style,clr,align,h,kern)
    d.c.restore()
def page(d,t,s,num,op=1):
    # Small locator in the title safe area
    d.credit(76,100,s,op,PALE,size=25)
def hero_title(d,t,n,u,k):
    if n=='vein':
        a=1-smooth(u,3.68,4.35)
        d.gradient(0,0,0,525,['#1b040d','#26070f'],[.66*a,0])
        d.text('A cholesterol test',66,193-8*k,121,500,'#fff8ea','l',a,-5.0)
        # The hook is fully readable less than half a second after playback starts.
        traceword(d,69,337-8*k,'without a needle?',146,'i','#ffdaba',u+.275,op=a,kern=-2.7)
    elif n=='reveal':
        m=out(u,0,.65);a=smooth(u,.03,.32)
        letters(d,373,182+26*(1-m),INK,1.07,a)
        a2=smooth(u,.44,.84)
        d.text('Forearm scanner',540,248+14*(1-out(u,.44,.96)),45,500,INK,'c',a2,kern=-1.35)
        d.credit(540,297,'RESEARCH CONCEPT',a2,INK,'c',28)
    elif n=='detail':
        # The real product's inset display is in focus.
        a=smooth(u,.02,.32)*(1-smooth(k,.81,1))
        d.gradient(0,0,0,460,[INK,INK],[.80*a,0])
        d.text('Two minutes',540,156+23*(1-out(u,0,.47)),78,500,TEXT,'c',a,kern=-2.93,shadow=8.0)
        d.credit(540,216,'SCAN TIME TARGET',a,MINT,'c',29)
    elif n=='arm':
        a=smooth(u,.03,.37)*(1-smooth(k,.69,.92))
        d.text('Through intact skin',70,141,64,500,INK,op=a,kern=-2.7)
        # transition at the end suggests the magnetic survey, an illustration
        z=smooth(k,.69,.92)
        if z>.002:
            d.gradient(0,0,0,410,[INK,INK],[.11*z,0])
            # Anatomical locator, displayed only while the arm is still
            info=block(t)[1]
            px,py=project(arr3(-10,-171,198),info)
            a=smooth(k,.69,.83)*(1-smooth(k,.94,1))
            wave=(u*1.31)%1
            d.circle(px,py,11,MINT,a);d.circle(px,py,25,MINT,.89*a,2.7)
            d.circle(px,py,31+wave*39,MINT,(1-wave)*a,2.5)
            d.circle(px,py,16+wave*20,MINT,(1-wave)*a,1.7)
    elif n=='close':
        a=smooth(u,0,.32)
        letters(d,387,170+22*(1-out(u,0,.65)),INK,1,a)
        d.credit(540,236,'RESEARCH CONCEPT',a,GRAY,'c',27)
        traceword(d,540,311,'Next, a blinded clinical study',66,500,INK,u-.11,'c',1,-2.4)

    elif n=='unknown':
        d.gradient(32,85,1053,902,['#021018','#07171c'],[.93,.49])
        d.text('Lab accuracy',70,503-8*k,131,500,TEXT,op=smooth(u,0,.2),kern=-5.2)
        traceword(d,74,677-8*k,'is unproven.',163,'i',MINT,u-.26,kern=-2.8)
        a=smooth(u,.71,1.13);d.credit(79,791,'NO CLINICAL VALIDATION',a,TEXT,'l',26)
def arr3(a,b,c):return np.array([a,b,c],float)
def magnetics(d,t,u,k,info):
    # Matched to the projected perspective of the two local resonators.
    on=out(u,-.14,.6);a=smooth(u,-.04,.31)*(1-smooth(k,.955,1))
    d.gradient(0,0,0,380,['#051219',BG],[.48,0])
    d.credit(73,100,'MAGNETIC RESONANCE',a,PALE,'l',25)
    pa=1-smooth(t,18.32,18.72)
    traceword(d,68,220,'Tag the blood',101,500,TEXT,u,'l',a*pa,kern=-4.2)
    traceword(d,68,220,'Listen downstream',101,500,TEXT,t-18.54,'l',a*(1-pa),kern=-4.7)
    p=np.linspace(125,-134,360)
    # X-ray view. A path at roughly the appropriate depth, stylized for legibility
    path=project(np.stack([5+5*np.sin(.019*p),p,178.8-.139*p+1.15*np.sin(.019*p)],1),info)
    path[:,1]+=92.
    def point(y):
        return np.array([np.interp(-y,-p,c) for c in path.T])
    left=project(arr3(3,14,209),info);right=project(arr3(3,-14,209),info)
    p1=point(14);p2=point(-14)
    d.poly(path,'#041d29',55,a*.76)
    d.poly(path,'#4eabad',47,a*.75)
    d.poly(path,'#0c3441',42,a)
    d.poly(path,'#1a5960',28,a*.88)
    # Subtle flow particles stay the same colour when the tag switches.
    for j in range(19):
        q=74-((u*18.9+j*8.9)%160)
        px,py=point(q)
        if px<-20 or px>1100:continue
        d.ellipse(px,py+5*cos(j*6.1),19+2*sin(7*j),9,'#76c8c8',a*.30)
    # Short-lived packet of magnetization travels along the same vessel.
    progress=ease(t,16.18,19.81)
    q=14-28*progress
    amp=smooth(t,15.48,16.13)*(1-smooth(t,20.19,20.87))
    sub=np.stack([point(q+v) for v in np.linspace(-4.6,4.6,30)])
    d.poly(sub,GOLD,46,amp*.45,blur=13);d.poly(sub,GOLD,24,amp*.88);d.poly(sub,'#fff5c4',5.2,amp*.8)
    for idx,(src,dst,c,txt,active) in enumerate([(left,p1,GOLD,'TAG',math.exp(-((t-16.28)/.85)**2)),(right,p2,MINT,'READ',math.exp(-((t-19.72)/.71)**2))]):
        amp0=(.38+.62*active)*a
        d.radial(*src,180,c,.24*active)
        # Pulses are projected into the vessel along an axial plane
        origin=src+(dst-src)*.32
        if not idx:phase=(t-14.13)*1.42
        else:phase=(t-18.64)*1.36
        if active>.001:
            pa1=np.array([origin+[-61,0],origin+[61,0],dst+[38,0],dst+[-38,0]])
            d.poly(pa1,c,1,active*.095,True)
            for i in range(5):
                f=(phase+.2*i)%1
                if idx:f=1-f
                p0=origin+(dst-origin)*f
                d.ellipse(*p0,121-52*f,22-9*f,c,sin(f*pi)*.79*active,2.9)
            d.circle(*dst,28,c,.8*active,2.8)
        tagx=213 if idx==0 else 856
        q0=np.array([tagx,375])
        end=src+np.array([-29 if idx==0 else 30,-36])
        d.linepath([q0,[tagx,413],end],c,2.05,amp0,on)
        d.circle(*end,4.5,c,amp0)
        d.text(txt,tagx,351,35,'m',c,'c',a*(.62+.38*active),kern=2.45)
    pt=point(-2)
    d.text('Venous flow',pt[0]-7,pt[1]+105,36,500,TEXT,'r',a,kern=-.9)
    d.arrow(pt[0]+46,pt[1]+92,47,MINT,a)
    d.credit(540,1087,'SLOW MOTION  /  SPACING ENLARGED',.85*a,PALE,'c',21)
def waves(t):
    x=np.linspace(0,1,490)
    def bump(m,s):return np.exp(-((x-m)/s)**2)
    tissue=.04*np.sin(10*x+1.5)+.13*bump(.12,.053)+.69*bump(.28,.039)+.28*bump(.34,.047)+.067*bump(.76,.061)+.34*bump(.87,.019)
    blood=.056*bump(.415,.017)+.32*bump(.562,.024)+.44*bump(.60,.014)+.15*bump(.646,.023)+.105*bump(.745,.018)
    return x,tissue,blood
def differ(d,t,u,k):
    # Matched example. Off minus On leaves the inverted blood component.
    d.credit(73,100,'ILLUSTRATIVE SIGNALS',1,PALE,'l',25)
    traceword(d,69,222,'Subtract the scans',98,500,TEXT,u-.01,kern=-4.3)
    x,tissue,blood=waves(t)
    y0=514;y1=811;yr=1035
    shown=smooth(u,2.83,3.63)
    tshow=out(u,3.1,4.14)
    for j,(label,y,trace,clr) in enumerate([('Tag off',y0,tissue+blood,GOLD),('Tag on',y1,tissue-blood,MINT)]):
        c=out(u,.13+j*.69,1.42+j*.89)
        y=y+shown*(-61 if j==0 else -111)
        a=(1-shown*.28)
        d.text(label,74,y-127,43,500,clr,op=a)
        d.line((75,y),(1000,y),PALE,1.5,.29*a)
        coords=np.stack([76+x*924,y-trace*208],1)
        d.linepath(coords,clr,4.4,a,c)
    # Bring the two common tissue peaks together; mark cancellation.
    axis=76+.283*924
    v=out(u,1.88,2.69)*(1-smooth(u,3.36,4.1))
    if v>.002:
        d.rect(axis-55,y0-198-61*shown,110,545-53*shown,15,PALE,.09*v)
        d.line((axis,y0-137-61*shown),(axis,y1-133-111*shown),PALE,1.5,.6*v)
        d.text('Tissue',axis+88,y0-147-61*shown,34,500,PALE,op=v,kern=-.72)
    if shown>.002:
        d.line((73,854),(1002,854),PALE,1.7,.53*shown)
        d.text('Blood signal',74,947,45,500,TEXT,op=shown,kern=-1.65)
        d.text('Off minus on',74,1000,29,500,PALE,op=shown,kern=-.41)
        d.line((75,yr),(1000,yr),PALE,1.5,.27*shown)
        coords=np.stack([76+x*924,yr-2*blood*128],1)
        d.linepath(coords,MINT,13,.24,tshow)
        d.linepath(coords,TEXT,4.9,1,tshow)
        if tshow>.68:
            d.radial(629,955,123,MINT,.16*smooth(tshow,.68,.96))
    else:
        d.text('Same tissue, two scans',540,1010,58,'i',TEXT,'c',smooth(u,.22,.65)*(1-smooth(u,2.25,2.78)),kern=-.46)
def newton(d,t,u,k,info):
    # LDL and HDL are shown at ~22 and ~10 nm respectively. Cholesterol is enlarged separately.
    parts=block(t)[0];centers={name:project(tm[:3,3],info) for name,tm in parts}
    a=smooth(u,.01,.25)
    d.credit(540,109,'TWO CARRIERS',a,PALE,'c',25)
    for j,(n,c) in enumerate([('LDL',GOLD),('HDL',MINT)]):
        x,y=centers[n]
        e=smooth(u,.04+j*.33,.38+j*.33)
        d.text(n,x,246+18*(1-e),77,600,c,'c',e,kern=-3.25)
        stop=[y-242,y-133][j];start=275
        if stop>start+15:
            d.line((x,start),(x,stop),c,2,e*.55)
            d.circle(x,stop,4,c,e)
    f=smooth(u,1.71,2.42)
    if 'Sterol' in centers:
        p=centers['Sterol']
        for j,(n,c) in enumerate([('LDL',GOLD),('HDL',MINT)]):
            x,y=centers[n];r=188 if j==0 else 89;z=1 if j==0 else -1
            pt=np.array([x+.22*r*z,y+1.24*r])
            target=p+np.array([-177*z,11])
            d.linepath([pt,[pt[0],target[1]],target],c,2.45,.74*f,out(u,1.57,2.44))
            d.circle(*target,5,c,f)
    d.text('Cholesterol',540,1070+16*(1-f),62,'i',TEXT,'c',f,kern=-.88)
def spread_paths(seed=98):
    rng=np.random.default_rng(seed)
    p=np.cumsum(rng.normal(size=(52,130,2)),axis=1)
    p=p/np.sqrt(np.arange(1,131)[:,None].clip(6,130))[None,:,:]**.28
    norm=np.std(p[:,-1,:])
    return p/norm
PATHS=spread_paths()
def diffusion(d,t,u,k,info):
    a=smooth(u,0,.26)
    d.credit(75,100,'BROWNIAN MOTION',a,PALE,'l',25)
    traceword(d,68,216,'In the same time',98,500,TEXT,u-.02,kern=-4.35)
    objs=block(t)[0]
    for j,(n,c,sz) in enumerate([('LDL',GOLD,'22 nm'),('HDL',MINT,'10 nm')]):
        px,py=project(objs[j][1][:3,3],info)
        sigma=66*(math.sqrt(22/10) if j else 1)
        i=min(128,int(129*smooth(k,-.21,1.17)))
        fi=ramp(k,-.03,1.03)
        d.text(n,px,354,59,600,c,'c',a,kern=-2.3)
        d.text(sz,px,399,31,'mr',PALE,'c',a,kern=.54)
        for q in PATHS:
            pts=q[:i]*sigma+[px,py]
            if i>1:
                d.poly(pts,c,1.7,.13*a)
                d.circle(*pts[-1],3.9,c,.76*a)
        # Radius for a one-standard-deviation proxy in a 2D projection
        r=1.75*sigma*sqrt(fi)
        d.circle(px,py,r,c,.36*a,1.7)
        d.circle(px,py,r*1.46,c,.21*a,1.5)
    d.text('HDL spreads farther.',540,1029+15*(1-out(u,.36,.92)),73,'i',TEXT,'c',smooth(u,.42,.88),kern=-1.1)
    d.credit(540,1092,'ILLUSTRATIVE SIZES  /  MOTION ENLARGED',a*.94,PALE,'c',21)
def spectral(d,t,u,k,info):
    a=smooth(u,0,.26);s=smooth(u,2.57,3.2)
    traceword(d,66,179,'Motion',92,500,TEXT,u-.02,op=a,kern=-3.96)
    traceword(d,372,179,'+',88,400,PALE,u+.02,op=a,kern=-3.5)
    traceword(d,459,179,'chemistry',99,'i',MINT,u-.25,op=a,kern=-1.08)
    # Forward curves on a small oblique stack of spectra.
    xx=np.linspace(-1.,1.,470)
    def L(m,ww):return ww**2/((xx-m)**2+ww**2)
    E=.39*L(-.65,.042)+.23*L(-.54,.026)+.25*L(-.24,.031)+.93*L(-.12,.033)+.66*L(.24,.029)+.13*L(.57,.036)
    H=.26*L(-.68,.038)+.17*L(-.56,.038)+.41*L(-.265,.048)+.61*L(-.17,.036)+.63*L(.20,.032)+.16*L(.51,.041)
    reveal=out(u,.02,2.88)
    rise=out(u,2.68,3.89)
    for j in range(9,-1,-1):
        b=j/9.
        # Distinct illustrative attenuation, not an inverted human trace.
        eh=H*np.exp(-1.88*b);el=E*np.exp(-.86*b)
        h=eh+el
        x=493+391*xx+92*b
        y=986-254*b-119*h-61*rise
        op=(.24+.72*(1-b))*smooth(reveal,b*.68,min(.99,b*.68+.18))
        v=out(u,.04+.048*j,1.37+.15*j)
        d.linepath(np.stack([x,y],1),PALE,1.8,op*(1-.53*s),v)
        if rise>0:
            d.linepath(np.stack([x,986-254*b-119*(h*(1-rise)+eh*rise)-61*rise],1),MINT,2.65,op*rise,v)
            d.linepath(np.stack([x,986-254*b-119*(h*(1-rise)+el*rise)-61*rise],1),GOLD,2.65,op*rise,v)
    for j,(n,clr) in enumerate([('LDL',GOLD),('HDL',MINT)]):
        obj=block(t)[0][j]
        x,y=project(obj[1][:3,3],info)
        e=smooth(u,0,.29)
        d.text(n,x,610,47,600,clr,'c',a*(1-smooth(u,2.6,2.86)),kern=-1.35)
        d.text(n+'-C',x,610+9*(1-s),56,600,clr,'c',smooth(u,2.86,3.12),kern=-1.9)
        d.linepath([[x,639],[x,664],[x*.7+164,701]],clr,2.2,.82*e*(1-.56*s),reveal)
    d.text('Cholesterol in each carrier',540,1021,54,500,TEXT,'c',s,kern=-1.68)
    d.credit(540,1093,'DIFFUSION NMR  /  ILLUSTRATION',a,PALE,'c',22)
def challenge(d,t,u,k):
    dark='#18070f'
    d.gradient(0,0,0,1180,[dark,dark,dark],[.56,.32,.71])
    traceword(d,69,208,'The catch?',118,'i',TEXT,u-.03,op=1,kern=-1.6)
    a=smooth(u,.69,1.11)
    d.credit(74,342,'IN 50 MILLISECONDS',a,'#fff2e5',size=27)
    # Simplified, calculated 1D RMS motion at 310K, 1.2 mPa s and 22 nm diameter.
    for j,(label,num,unit,cn) in enumerate([('Blood flow','1,000','µm','#ffb8a5'),('LDL diffusion','1.3','µm',GOLD)]):
        at=.84+j*.85;z=out(u,at,at+.74);op=smooth(u,at,at+.32)
        y=507+j*249
        d.text(label,75,y,53,500,TEXT,op=op,kern=-1.54)
        d.text(num,850,y+6+20*(1-z),90,500,cn,'r',op,kern=-3.6)
        d.text(unit,879,y+5,48,'g600',cn,op=op,kern=-1.42)
        d.line((79,y+60),(1001,y+60),TEXT,4,.30*op)
        d.line((79,y+60),(79+(913 if j==0 else 1.2)*z,y+60),cn,9,op)
        d.circle(79+(913 if j==0 else 1.2)*z,y+60,8.3,cn,op)
    d.credit(74,993,'EXAMPLE   /   20 mm/s FLOW',smooth(u,1.48,1.98),'#f1d0c7',size=24)
    d.credit(74,1043,'1D RMS DIFFUSION   /   22 nm LDL',smooth(u,1.55,2.09),'#f1d0c7',size=23)
def split(d,t,u,k):
    d.gradient(0,0,857,329,['#061822','#061822'],[.72,0])
    d.credit(72,101,'PROPOSED BENCH TEST',1,PALE,'l',25)
    traceword(d,66,245,'Same total.',103,500,TEXT,u-.02,kern=-4.9)
    traceword(d,68,359,'Different split.',104,'i',MINT,u-.25,kern=-1.5)
    # A deliberately diagnostic example, with all non-LDL/non-HDL cholesterol fixed.
    # Smoothly split out the first two categories while holding the total exact.
    a=smooth(u,.14,.48)
    for j,(x,w,c,n) in enumerate([(82,178,GOLD,'LDL-C'),(311,184,MINT,'HDL-C'),(541,175,'#849ba9','Other')]):
        d.circle(x+9,488,9,c,a);d.text(n,x+32,500,36,500,PALE,op=a,kern=-.81)
    
    for j,(ald,ahd) in enumerate([(130,40),(100,70)]):
        x=150;y=573+196*j;total=190;W=850
        b=out(u,.36+.12*j,1.46+.12*j);pulse=out(u,1.3,2.49)
        d.text('A' if j==0 else 'B',77,y+69,54,600,TEXT,op=a,kern=-2.65)
        d.c.save()
        d.c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,W*b,100),15,15),True)
        d.rect(x,y,W,100,0,'#cad9d6',b)
        offset=0
        for i,(sz,c) in enumerate([(ald,GOLD),(ahd,MINT),(20,'#849ba9')]):
            w=W*sz/total
            op=smooth(u,1.49,2.02)
            if pulse>0:
                d.rect(x+offset,y,w-3.1,100,0,c,pulse)
                d.text(str(sz),x+offset+.5*w-1.55,y+65,44,600,INK,'c',op,kern=-1.8)
            offset+=w
        d.text('190',x+W*.5,y+68,54,600,INK,'c',1-smooth(u,1.20,1.56),kern=-1.8)
        d.c.restore()
    d.text('190 mg/dL',74,1008,69,500,TEXT,op=smooth(u,1.24,1.61),kern=-2.7)
    d.text('in both samples',446,1008,55,'i',PALE,op=smooth(u,1.34,1.75),kern=-.6)
    d.credit(75,1080,'HYPOTHETICAL VALUES',.94,PALE,'l',24)
def draw_overlays(d,t,info=None):
    n,u,k=shot(t)
    if info is None and n in ('tag','carriers','diffusion','spectrum'):info=block(t)[1]
    if n in ('vein','reveal','detail','arm','unknown','close'):hero_title(d,t,n,u,k)
    elif n=='tag':magnetics(d,t,u,k,info)
    elif n=='difference':differ(d,t,u,k)
    elif n=='carriers':newton(d,t,u,k,info)
    elif n=='diffusion':diffusion(d,t,u,k,info)
    elif n=='spectrum':spectral(d,t,u,k,info)
    elif n=='motion':challenge(d,t,u,k)
    elif n=='split':split(d,t,u,k)
def make_frame(src,t,sub=True,info=None):
    h,w=src.shape[:2]
    d=Draw(w,h,src=src)
    draw_overlays(d,t,info)
    if sub:caption(d,t)
    return d.pixels()
if __name__=='__main__':
    from studio import save
    from photography import Production
    import sys
    st=Production(2)
    for key in sys.argv[1:]:
        t=float(key);p=(ROOT/'work'/'plates')/(f'{round(t*30):04d}.png')
        if p.exists():im=cv2.imread(str(p))[:,:,::-1];info=None
        else:im,info,_=st.plate(t,500,625,1)
        img=make_frame(im,t,info=info)
        save(str(ROOT/'work'/'previews')+'/overlay'+key+'.png',img)
        print(t,shot(t)[0])

