"""Shot blocking in real delivery seconds, independent of render rate."""
import math
from math import sin,cos,pi
import numpy as np
from geometry import mtx,rot
from studio import sceneopts
from illustration import bound,ramp,smooth,ease,out,interp
def camera(o,aim,width,look=1,light=0,up=(0,0,1),top=None,bottom=None,shadow=1,exposure=1,p=(),t=0):
    a,b={1:('#aac1c6','#e1dfd5'),2:('#06151d','#14333b'),3:('#280811','#8d1b11'),4:('#04131b','#123239'),5:('#9dc4bf','#eff1eb')}[look]
    return sceneopts(cam=o,at=aim,up=up,width=width,light=light,top=top or a,bottom=bottom or b,shadow=shadow,power=exposure,look=look,p=p,time=t)
SHOT=[('vein',0,4.5),('reveal',4.5,8.0),('detail',8.0,9.95),('arm',9.95,13.9),('tag',13.9,21.0),('difference',21.,26.8),('carriers',26.8,30.9),('diffusion',30.9,34.2),('spectrum',34.2,40),('phone',40,45.1),('motion',45.1,49.3),('unknown',49.3,51.7),('split',51.7,56.5),('close',56.5,60.1)]
def shot(t):
    name,a,b=next(s for s in SHOT if s[1]<=t<s[2]);return name,t-a,(t-a)/(b-a)
def dolly(o,at,width,**kw):
    return camera(np.array(at)+o,at,width,**kw)
def arr(*a):return np.array(a,float)
def option(d=0,s=0,m=0):return (d,s,m)
def hero(t,name,u,k):
    if name=='reveal':
        travel=out(k,-.01,1.4)
        phi=(65-40*travel-8*k)*pi/180
        at=arr(0,-26,171-8*k);width=425+106*out(k,0,1.05)
        r=910+131*travel
        info=dolly(arr(r*sin(phi),-r*cos(phi),374-118*travel),at,width,light=1.1-.98*k,t=t,top='#abc8cb',bottom='#e9e6db')
        return [('Drift',mtx())],info,option(np.linalg.norm(info[:3]-arr(-8,-101,165)),.009,3.7)
    if name=='detail':
        at=arr(39-78*k,-93,93-22*k)
        info=dolly(arr(-241+149*k,-520,66-74*k),at,243+14*k,light=-.25+.44*k,t=t,shadow=1)
        return [('Drift',mtx())],info,option(np.linalg.norm(info[:3]-arr(0,-111,63)),.064,10)
    if name=='arm':
        travel=ease(k,-.11,.81)
        ty=-326*(1-travel)
        z=11.2*(1-ease(k,.24,.85))
        phi=np.deg2rad(53-23*k)
        at=arr(0,-94+59*k,159-5*k)
        width=460-82*k-53*smooth(k,.68,1)
        info=dolly(arr(704*sin(phi),-704*cos(phi),341-59*k),at,width,light=.31-.52*k,t=t,p=(0,0,0,1,ty))
        return [('Drift',mtx()),('Arm',mtx((0,ty,z)))],info,option(np.linalg.norm(info[:3]-arr(0,-103,162)),.012,3.4)
    if name=='unknown':
        info=dolly(arr(-353+118*k,-680,272-42*k),arr(-105+16*k,-72,238-10*k),287-18*k,light=.92-.68*k,t=t,look=2,exposure=.75,shadow=0)
        return [('Drift',mtx())],info,option(np.linalg.norm(info[:3]-arr(-30,-105,267)),.026,5)
    if name=='close':
        phi=np.deg2rad(-28+15*out(k,0,1.45))
        info=dolly(arr(1030*sin(phi),-1030*cos(phi),290-91*k),arr(0,-18,182),557+24*out(k,0,1.45),light=-.45+.70*k,t=t,top='#c1d4d2',bottom='#e8e5d8')
        return [('Drift',mtx())],info,option()
    raise ValueError(name)
def coils(t):
    """Display-only slow motion. An exaggerated separation makes the two planes legible."""
    k=bound((t-13.9)/7.1)
    # Partial rotation from the patient's right to a side-on representation.
    yr=-.44+.61*k
    surface=arr(2,3-9*smooth(k,.31,.81),194)
    direction=arr(-156,yr*156,83-28*smooth(k,0,.85))
    width=158-34*out(k,0,1.45)
    tag=math.exp(-((t-16.6)/.32)**2)+.47*math.exp(-((t-15.39)/.35)**2)
    rx=math.exp(-((t-19.63)/.56)**2)
    info=dolly(direction,surface,width,look=2,t=t,p=(0,0,tag,rx))
    data=[('Arm',mtx()),('RF',mtx()),('Vessel',mtx((0,0,-3.3)))]
    return data,info,option()
def phone(t):
    k=(t-40)/5.1
    angle=16*(1-out(k,-.02,.88))-5*k
    rot=mtx((0,0,0),(87+3*k,-7*(1-out(k,0,.65)),angle))
    width=153+15*out(k,-.04,.64)-6*smooth(k,.62,.97)
    at=arr(0,0,-10+1.5*k)
    info=dolly(arr(60*(1-out(k,-.02,.54))-6,-397,20-19*k),at,width,look=5,light=-.44+.77*k,shadow=0,t=t)
    return [('Phone',rot)],info,option()
def blood(t,fast=False):
    # The chamber is in units of one red cell radius.
    u=t-(45.1 if fast else 0);k=u/(4.2 if fast else 4.5)
    objs=[]
    rng=np.random.default_rng(970461 if fast else 92731)
    # Staggered, non-intersecting flow layers. Each plane occupies its own
    # depth band. Relative velocities vary between planes, as in shear flow.
    for band in range(4):
        depth=4.02+band*2.58
        for row in range(6):
            for col in range(6):
                dz=(row-2.5)*2.84+rng.uniform(-.14,.14)
                dx=(col-2.5)*3.66+row*1.73+rng.uniform(-.32,.32)
                v=.73+.14*band+.037*row
                radius=rng.uniform(.72,1.04)
                advance=(u*1.71 if not fast else u*3.15+u*u*.34)*v
                x=(dx+advance+10.98)%21.96-10.98
                z=dz+.17*x+.088*sin(u+dx)
                ry=depth+.12*cos(.73*u+row+band)
                a=rng.uniform(10,177);b=rng.uniform(-50,50);c=rng.uniform(-90,90)
                # The cylindrical field is wider than the camera frustum.
                m=mtx((x,ry,z),(a+10*u,b+12*u,c-11*u),radius)
                objs.append(('Erythrocyte',m))
    # Foreground cells deliberately composed on staggered depth planes
    if not fast:
        principal=[
          (-.66,-.11,-.35,1.33,(59,-12,-25),(.408,.012,-.058),(4.4,7.1,8.3)),
          (2.14,.85,1.54,1.08,(26,14,-29),(.54,.115,.23),(19,-5.6,9)),
          (-3.94,1.58,1.74,1.17,(39,11,42),(.88,.052,.096),(-7,9.4,3.1)),
          (1.5,1.06,-1.95,1.16,(30,-5,15),(.64,.05,.05),(14,9.8,1)),
          (-5.2,-.89,-1.94,1.11,(77,-26,35),(.55,-.032,.077),(4,6,-4)),
          (1.94,-1.78,-1.46,1.23,(50,-26,24),(1.03,.13,.29),(8,13,5)),
          (-2.99,-2.14,1.55,1.17,(-20,35,22),(.39,.071,.39),(-9,8,2))]
        for px,py,pz,r,angles,v,w in principal:
            p=arr(px,py,pz)+np.array(v)*u
            objs.append(('Erythrocyte',mtx(p,np.array(angles)+np.array(w)*u,r)))
    else:
        for band in range(2):
            for row in range(3):
                for col in range(5):
                    dz=(row-1)*2.94+(.72 if band else -.47)+rng.uniform(-.10,.10)
                    dx=col*3.7+1.1*row+3*band+rng.uniform(-.41,.41)
                    depth=-.72+band*2.43+rng.uniform(-.07,.07)
                    radius=rng.uniform(.75,1.06)
                    x=(dx+(u*2.27+u*u*.64)*(1.23-.21*band+.037*row)+9.25)%18.5-9.25
                    z=dz+x*.32
                    objs.append(('Erythrocyte',mtx((x,depth,z),(rng.uniform(0,95)+30*u,rng.uniform(-65,34)+14*u,13),radius)))
    drift=arr(.34*k,0,.12*k) if not fast else arr(0,0,.17)
    wd=(5.0+1.72*k) if fast else (4.22+.78*k-.26*ease(k,.8,1.1))
    info=dolly(arr(0,-5.45,.37-.47*k),drift,wd,look=3,up=(.15 if fast else .068,0,1),t=t,p=(5.4 if not fast else 5.1,16.8))
    focus=(4.72+.22*k+.34*smooth(k,.74,1)) if not fast else (5.05-.65*k)
    return objs,info,option(focus,4.7 if not fast else 3.3,16)
def carriers(t,name,u,k):
    o=[]
    if name=='carriers':
        q=out(k,-.04,.61)
        separate=smooth(k,.27,.65)
        # Identical coordinate scale, LDL diameter 22 nm, HDL diameter 10 nm
        width=4.37+q*.40+separate*.24
        info=dolly(arr(.23-.43*k,-8.2,.54-.49*k),arr(0,0,.07),width,look=4,p=(8.9,16.4),t=t)
        o.append(('LDL',mtx((-1.07+.08*q-.17*separate,.23,.36+.45*separate),(-25+18*k,18+5*u,-92+24*u),1)))
        o.append(('HDL',mtx((1.03+.15*q+.13*separate,-.03,.05+.43*separate),(8+13*u,14-9*u,-30-16*u),10/22)))
        m=smooth(k,.41,.66)
        if m>.001:o.append(('Sterol',mtx((0,-.52,-1.12+.23*m),(48+3*u,21-3*u,-30+15*u),.76*m)))
        return o,info,option(7.79,.79,5)
    if name=='diffusion':
        info=dolly(arr(0,-10,.3),arr(0,0,0),5.2+.35*k,look=4,p=(10.85,16.),t=t)
        o.append(('LDL',mtx((-1.32,.08,.052),(-7+4.3*u,38+5*u,6+20*u),.427)))
        o.append(('HDL',mtx((1.32,.03,.052),(59+13*u,-23-9*u,-94-16*u),.427*10/22)))
        return o,info,option()
    if name=='spectrum':
        info=dolly(arr(.21*k,-9,.21),arr(0,0,0),4.45,look=4,p=(10.5,15.),t=t)
        o.append(('LDL',mtx((-1.25,.4,1.04),(-4+5*u,38+8*u,55+14*u),.44)))
        o.append(('HDL',mtx((1.25,.4,1.04),(60+14*u,-30-9*u,-147-16*u),.44*10/22)))
        return o,info,option()
    if name=='split':
        info=dolly(arr(0,-9,.21),arr(0,0,0),4.45,look=4,p=(10.5,15.),t=t)
        o.append(('LDL',mtx((1.89,.2,1.52),(-8+3*u,38+5*u,6+22*u),.76)))
        o.append(('HDL',mtx((1.08,-.12,1.21),(0+13*u,-23-9*u,-94-16*u),.76*10/22)))
        return o,info,option()
    raise RuntimeError(name)
def block(t):
    name,u,k=shot(t)
    if name in ['vein','motion']:return blood(t,name=='motion')
    if name in ['arm','reveal','detail','unknown','close']:return hero(t,name,u,k)
    if name=='tag':return coils(t)
    if name=='phone':return phone(t)
    if name in ['carriers','diffusion','spectrum','split']:return carriers(t,name,u,k)
    return [],dolly(arr(0,-10,0),arr(0,0,0),5,look=4,t=t),option()
