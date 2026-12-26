"""Original ergonomic placement study. Non-anatomical materials identify this
as a demonstration model. Hand transitions from a tapered forearm to four
swept fingers and an opposed thumb with visible joint and nail landmarks.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
from geometry import *
def sm(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k
    return np.minimum(a,b)-h*h*k*.25
def profile(P,x):return PchipInterpolator(np.array(P)[:,0],np.array(P)[:,1:],axis=0)(x)
def make(s=.99):
    b=Build('Arm')
    b.material('Arm study · bisque','#c68668',.0,.59,mode=5)
    b.material('Nail · satin','#e4b095',.02,.38,mode=5)
    b.material('Transverse fold','#976550',.00,.64,mode=5)
    b.material('Surface · clay','#dac7b2',.02,.65,mode=5)
    b.group='Arm and hand'
    # Dorsal aspect uppermost, fingers toward +Y, arm entering from -Y.
    x=np.arange(-78.,81.,s,dtype='f');y=np.arange(-473.,335.,s,dtype='f');z=np.arange(104.,241.,s,dtype='f')
    X=x[:,None,None];Y=y[None,:,None];Z=z[None,None,:]
    # y, center x, center z, half width & height
    keys=[[-510,4,178,45,47],[-384,4,177,45,47],[-342,3,172,46,45],[-280,2,171,45,44],[-212,1,168,46,43],[-160,0,164,45.4,40],[-84,0,159,42.2,35],[0,0,154,38.6,29.9],[49,0,150,34,26],[83,0,146.2,31,22],[109,0,145.5,31,21.5],[125,1,145.8,32,21.5],[139,2,145.9,36,21.6],[158,2,145.4,39.5,21.3],[179,1,144.1,40.8,19.6],[190,-.2,143.8,40,18.8],[198,-1.6,143.3,39,17.5],[208,-3,143,33.8,13.4],[215,-2,143,19.8,10.2],[220,-3,143,1.5,2.4]]
    p=profile(keys,np.clip(y,-500,220)).astype('f')
    cx,cz,rx,rz=[a[None,:,None] for a in p.T];u=(X-cx)/rx;v=(Z-cz)/rz
    # Tendons along the back of the hand, broad rounding at the wrist
    creases=.55*np.exp(-((Y-107)/1.6)**2)+.24*np.exp(-((Y-101)/1.22)**2)
    tend=0
    for i in range(4):
        mid=(i-1.5)*18*(1+(Y-193)*.007)
        tend=tend+1.26*np.exp(-((X-mid)/3.2)**2-((Y-168)/41)**2)
    v=(Z-cz-(tend-creases)*np.clip(v,0,1))/rz
    powp=2.1+.42*np.exp(-((Y-175)/67)**2)
    d=((abs(u)**powp+abs(v)**powp)**(1/powp)-1)*rz
    d=np.maximum(d,Y-220)
    # Add swept anatomical primitives only in their bounding boxes.
    def limb(P,k=3):
        nonlocal d
        P=np.array(P)
        lo=P[:,:3].min(0)-20;hi=P[:,:3].max(0)+20
        ix,iy,iz=[slice(np.searchsorted(vec,a),np.searchsorted(vec,b)) for vec,a,b in zip((x,y,z),lo,hi)]
        xx=X[ix];yy=Y[:,iy];zz=Z[:,:,iz]
        ds=1e5
        for a,b1 in zip(P[:-1],P[1:]):
            v=b1-a
            qx=xx-a[0];qy=yy-a[1];qz=zz-a[2]
            f=np.clip((qx*v[0]+qy*v[1]+qz*v[2])/np.dot(v[:3],v[:3]),0,1)
            dd=np.sqrt((qx-f*v[0])**2+(qy-f*v[1])**2+((qz-f*v[2])*.951)**2)-(a[3]+f*v[3])
            ds=sm(ds,dd,1.76)
        d[ix,iy,iz]=sm(d[ix,iy,iz],ds,k)
    fingers=[]
    for x0,dx,length,r,yy in [(-28.75,-8,74,9.1,200),(-10.0,-3.6,84.5,9.7,202),(9.5,2.8,78.6,9.25,199),(27.5,8.4,61,8,191)]:
        p=[[x0,yy-11,146.6,r*1.15],[x0,yy,146,r*1.11],[x0+.12*dx,yy+length*.19,145.6,r],[x0+.35*dx,yy+length*.43,143.7,r*.94],[x0+.43*dx,yy+length*.50,143,r*.973],[x0+.63*dx,yy+length*.63,141,r*.86],[x0+.75*dx,yy+length*.74,140.1,r*.89],[x0+.98*dx,yy+length*.92,137.6,r*.813],[x0+dx,yy+length,137,r*.75]]
        fingers.append(p)
        limb(p,k=4.8)
    thumb=[[ -20,137,145,14],[-28,149,143,16.5],[-36,165,141.6,14],[-44,178,139,12],[-50,190,137,10.9],[-55,196,136,10.8],[-61,207,135.4,9.8],[-65,216,135.2,8.6]]
    limb(thumb,k=8.2)
    # Styloid processes.
    limb([[-23.9,106,155,5.2],[-22,115,155.8,6]],3.4)
    limb([[23.0,93,155,5.2],[23.,103,154.1,5.7]],3.7)
    d=gaussian_filter(d,.75/s)
    verts,faces,normals,_=marching_cubes(d,0,spacing=(s,s,s),step_size=1,allow_degenerate=False)
    verts+=[x[0],y[0],z[0]]
    a,bb,c=verts[faces].transpose(1,0,2)
    nm=-normals
    if np.sum(np.cross(bb-a,c-a)*nm[faces[:,0]])<0:faces=faces[:,[0,2,1]]
    b.mesh('Dorsal right hand and forearm','Arm study · bisque',verts,faces,nm)
    for j,fin in enumerate(fingers):
        xx,yy,zz,r=fin[-1];ang=-np.degrees(np.arctan2(xx-fin[2][0],yy-fin[2][1]))
        b.sphere('Nail %02d'%j,'Nail · satin',(xx*.987,yy-1.5,zz+r*1.108),(r*.75,r*.95,1.52),32,18,(-9,0,ang))
        for idx in (4,6):
            xx,yy,zz,r=fin[idx]
            t=np.linspace(-.58,.58,22)
            b.tube('Knuckle crease','Transverse fold',np.stack([xx+np.sin(t)*r,yy+.3*np.cos(t*4),zz+np.cos(t)*r*1.068],1),.099,6)
    b.sphere('Thumb nail','Nail · satin',(-70.56,214,141.8),(6.1,8.20,1.74),32,18,(-4,-43,31))
    return b
def vein_center(q):
    v=np.array(q)
    return np.stack([5+5*np.sin(v*.019),v,182.1-.139*v+1.15*np.sin(v*.019)],-1)
def vein():
    b=Build('Vessel');b.group='Venous path / enlarged for clarity'
    b.material('Vein · teal','#218580',.43,.3,.16,12)
    p=np.linspace(-168,110,180)
    b.tube('Illustrative superficial vein','Vein · teal',vein_center(p),r=2.55,sides=24)
    for u,xv in [(-38,1),(55,-1)]:
        vv=np.linspace(0,58,40)
        p=vein_center(vv+u);p[:,0]+=xv*(1.4*vv**.7+.11*vv);p[:,2]-=.01*vv**1.86
        b.tube('Tributary','Vein · teal',p,r=1.21,sides=14)
    return b
if __name__=='__main__':
    make().save();vein().save()

