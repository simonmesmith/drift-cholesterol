"""Editable millimetre geometry for Drift | conventional Z-up, front = -Y.
Each part is a separate named indexed triangle mesh. No external geometry files.
"""
from pathlib import Path
import json, math
import numpy as np
from math import sin,cos,pi
from scipy.spatial.transform import Rotation
from scipy.interpolate import CubicSpline
ROOT=Path(__file__).resolve().parent.parent
MOD=ROOT/'model'
f32=np.float32
def unit(x):
    return x/np.maximum(1e-12,np.linalg.norm(x,axis=-1,keepdims=True))
def rot(angles):
    return Rotation.from_euler('xyz',angles,degrees=True).as_matrix()
def normalize_color(clr):
    if isinstance(clr,str):return np.array(list(bytes.fromhex(clr.lstrip('#'))))/255.
    return np.array(clr,float)
def mtx(at=(0,0,0),angles=(0,0,0),scale=1):
    m=np.eye(4)
    m[:3,:3]=rot(angles)*np.array(scale)
    m[:3,3]=at
    return m
def lin(x): return np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
class Build:
    def __init__(self,model):
        self.model=model; self.parts=[];self.mats={};self.group='Casing';self.transform=np.eye(4)
    def material(self,key,c,metal=0.,rough=.45,emit=0.,mode=0,amount=0,texture=0):
        self.mats[key]=[*lin(normalize_color(c)).tolist(),metal,rough,emit,mode,amount,texture]
        return key
    def mesh(self,name,mat,verts,ids,norm=None,uv=None):
        vs=np.array(verts).reshape(-1,3)
        ids=np.array(ids,dtype=np.int32).reshape(-1,3)
        if norm is None:
            a,b,c=vs[ids].transpose(1,0,2)
            face=unit(np.cross(b-a,c-a))
            norm=np.zeros(vs.shape)
            for j in range(3):np.add.at(norm,ids[:,j],face)
        norm=unit(norm.reshape(-1,3))
        if uv is None:uv=np.zeros([len(vs),2])
        M=self.transform[:3,:3]
        v=np.column_stack([vs@M.T+self.transform[:3,3],unit(norm@np.linalg.inv(M)),uv.reshape(-1,2)]).astype(f32)
        if np.linalg.det(M)<0:ids=ids[:,[0,2,1]]
        self.parts.append((self.group,name,mat,v,np.ascontiguousarray(ids,dtype='i')))
    def grid(self,name,mat,p,loopx=True,loopy=False,flip=False,norm=None,uv=None):
        ny,nx=p.shape[:2]
        k=np.arange(ny*nx).reshape(ny,nx)
        a=k;b=np.roll(k,-1,1);c=np.roll(b,-1,0);d=np.roll(a,-1,0)
        ids=np.stack([a,b,c,a,c,d],-1)[:ny-int(not loopy),:nx-int(not loopx)].reshape(-1,3)
        if flip:ids=ids[:,[0,2,1]]
        if norm is not None:
            q=unit(np.cross(p.reshape(-1,3)[ids[::5,1]]-p.reshape(-1,3)[ids[::5,0]],p.reshape(-1,3)[ids[::5,2]]-p.reshape(-1,3)[ids[::5,0]]))
            if (q*norm.reshape(-1,3)[ids[::5,0]]).sum()<0:ids=ids[:,[0,2,1]]
        self.mesh(name,mat,p,ids,norm,uv)
    def save(self,path=None):
        if not path:path=MOD/(self.model+'.npz')
        path.parent.mkdir(exist_ok=True,parents=True)
        meta=[];nv=0;nt=0;v=[];t=[]
        for gr,nn,mat,vs,ids in self.parts:
            meta.append([gr,nn,mat,nv,len(vs),nt,len(ids)])
            nv+=len(vs);nt+=len(ids);v.append(vs);t.append(ids)
        np.savez_compressed(path,verts=np.concatenate(v),faces=np.concatenate(t),meta=json.dumps(meta),mats=json.dumps(self.mats))
        print(path.name,'parts',len(self.parts),'vertices',nv,'triangles',nt)
    def merge(self,name,start):
        parts=self.parts[start:];del self.parts[start:]
        for material in dict.fromkeys(it[2] for it in parts):
            nv=0;verts=[];tris=[]
            for group,nn,mat,v,f in parts:
                if mat!=material:continue
                verts.append(v);tris.append(f+nv);nv+=len(v)
            self.parts.append((group,name,material,np.concatenate(verts),np.concatenate(tris)))
    def tube(self,name,mat,path,r=.5,sides=12,loop=False,spine=None):
        p=np.array(path,float);v=np.roll(p,-1,0)-np.roll(p,1,0)
        if not loop:v[0]=p[1]-p[0];v[-1]=p[-1]-p[-2]
        v=unit(v)
        if spine is None:
            a=np.zeros_like(v)
            w=np.eye(3)[abs(v[0]).argmin()]
            for j in range(len(v)):
                w=w-v[j]*np.dot(v[j],w)
                l=np.linalg.norm(w)
                if l<1e-5:w=np.cross(np.eye(3)[abs(v[j]).argmin()],v[j]);l=np.linalg.norm(w)
                w=w/l;a[j]=w
            if loop:
                last=unit(w-v[0]*np.dot(v[0],w));phi=np.arctan2(np.dot(np.cross(last,a[0]),v[0]),np.dot(last,a[0]))
                t=np.linspace(0,phi,len(v))[:,None]
                a=np.cos(t)*a+np.sin(t)*np.cross(v,a)
        else:a=unit(spine-(v*spine).sum(1,keepdims=True)*v)
        b=np.cross(v,a)
        theta=np.arange(sides)*2*pi/sides
        normal=np.cos(theta)[None,:,None]*a[:,None,:]+np.sin(theta)[None,:,None]*b[:,None,:]
        pts=p[:,None,:]+np.asarray(r).reshape(-1,1,1)*normal
        self.grid(name,mat,pts,True,loop,norm=normal)
    def sphere(self,name,mat,center,r,n=18,m=None,angle=(0,0,0)):
        m=m or (n//2+2)
        u,v=np.meshgrid(np.arange(n)*2*pi/n,np.linspace(-pi/2+.0001,pi/2-.0001,m))
        nm=np.stack([np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)],-1)
        self.grid(name,mat,center+(nm*r)@rot(angle).T,norm=unit(nm/r)@rot(angle).T)
    def block(self,name,mat,center,dims,corner,edge=0.8,n=14,k=5,angle=(0,0,0),steps=1,uv=False):
        # Bevelled extruded rectangle, top in local +Z, x/y plan
        a,b,h=np.array(dims)/2
        edge=max(.0001,min(edge,corner-.0001,h*.999));corner=min(a,b,corner)
        axes=[];tt=[]
        for i,(x,y) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            x=x*(a-corner);y=y*(b-corner)
            ts=np.linspace(pi*i*.5,pi*(i+1)*.5,n+1)
            axes.extend([[x,y]]*len(ts));tt.extend(ts)
            if steps>1:
                xy=np.array([0.,0.]);xy[i%2]=[-x*2,-y*2][i%2]
                axes.extend([np.array([x,y])+xy*t for t in np.linspace(0,1,steps+1)[1:-1]]);tt.extend([ts[-1]]*(steps-1))
        xy=np.array(axes);c=np.stack([np.cos(tt),np.sin(tt)],1)
        p=[];nm=[]
        for sg in (-1,1):
            for f in np.linspace(-pi/2,0,k+1) if sg==-1 else np.linspace(0,pi/2,k+1):
                rr=corner-edge*(1-cos(f));z=(h-edge)*sg+edge*sin(f)
                p.append(np.column_stack([xy+c*rr,np.full(len(c),z)]))
                nm.append(np.column_stack([c*cos(f),np.full(len(c),sin(f))]))
        p=np.array(p);nm=np.array(nm);R=rot(angle)
        tex=p[:,:,:2]/np.array([2*a,-2*b])+.5 if uv else None
        self.grid(name,mat,p@R.T+center,norm=nm@R.T,uv=tex)
        for j in [0,-1]:
            vs=np.vstack([p[j],np.array([0,0,p[j,0,2]])])
            norm=np.tile([0,0,1 if j==-1 else -1],(len(vs),1))
            kk=np.arange(len(c));ids=np.stack([kk,np.roll(kk,-1),np.full(len(c),len(c))],1)
            tc=vs[:,:2]/np.array([2*a,-2*b])+.5 if uv else None
            self.mesh(name+(' / face' if j else ' / back'),mat,vs@R.T+center,ids if j else ids[:,[0,2,1]],norm@R.T,tc)
    def revolved(self,name,mat,prof,center=(0,0,0),n=128,loop=True,angle=(0,0,0),flip=False,start=0,end=2*pi):
        # radius, z, in contour order (outward, up, inward, down)
        prof=np.array(prof);theta=np.linspace(start,end,n,endpoint=not loop)
        r,z=prof[:,:2].T
        q=np.stack([r[:,None]*np.cos(theta),r[:,None]*np.sin(theta),np.broadcast_to(z[:,None],(len(z),n))],2)
        if prof.shape[1]==4:
            a,b=prof[:,2:].T
            norm=np.stack([a[:,None]*np.cos(theta),a[:,None]*np.sin(theta),np.broadcast_to(b[:,None],(len(b),n))],2)@rot(angle).T
        else:norm=None
        self.grid(name,mat,q@rot(angle).T+center,loopx=loop,flip=flip,norm=norm)
def arc(cx,cy,r,a,b,n=8):
    return [(cx+r*cos(t),cy+r*sin(t),cos(t),sin(t)) for t in np.linspace(a*pi/180,b*pi/180,n+1)]
def sqellipse(t,a,b,p=2):
    x=np.cos(t);z=np.sin(t)
    return np.stack([a*np.sign(x)*abs(x)**(2/p),b*np.sign(z)*abs(z)**(2/p)],-1)
def ellipseunit(t,a,b,p=2):
    x=np.cos(t);z=np.sin(t)
    return unit(np.stack([np.sign(x)*abs(x)**(2-2/p)/a,np.sign(z)*abs(z)**(2-2/p)/b],-1))
def curve_ring(b,name,mat,prof,n=192,cz=175):
    # Rows are horizontal radius, vertical radius, exponent, depth, outward and axial normals.
    t=np.arange(n)*2*pi/n
    coords=[];ns=[]
    for x,z,e,y,out,ax in prof:
        X,Z=sqellipse(t,x,z,e).T
        NX,NZ=ellipseunit(t,x,z,e).T
        coords.append(np.stack([X,np.full_like(X,y),Z+cz],-1))
        ns.append(np.stack([NX*out,np.full_like(X,ax),NZ*out],-1))
    b.grid(name,mat,np.array(coords),norm=np.array(ns))
def r_arc(x,z,e,y,r,a,b,n=9):
    return [(xx,z+xx-x,e,yy,c,s) for xx,yy,c,s in arc(x,y,r,a,b,n)]
def r_fill(x,z,e,y,x1,z1,e1,y1,N,out=0,ax=-1):
    return [(x+(x1-x)*t,z+(z1-z)*t,e+(e1-e)*t,y+(y1-y)*t,out,ax) for t in np.linspace(0,1,N+1)]
def interpolate(p,n=121):
    x=np.arange(len(p))
    return CubicSpline(x,p)(np.linspace(0,x[-1],n))

