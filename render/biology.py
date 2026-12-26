"""Illustrative biological meshes. Red cells and lipoproteins are two distinct scales.
Normalized radius = 1, rescaled in the shot. Particles show characteristic surface
topology, not atom-level structures. Modelled from parametric surfaces and curves.
"""
from geometry import *
def cell():
    b=Build('Erythrocyte');b.material('Red cell · membrane','#c32213',.02,.32,mode=7)
    # Evans–Fung style biconcave profile. Radius is the local unit.
    theta=np.linspace(0,2*pi,85,endpoint=False);phi=np.linspace(-pi/2+.00012,pi/2-.00012,68)
    theta,phi=np.meshgrid(theta,phi);rr=np.cos(phi)
    h=.5*np.sin(phi)*(.207+2.003*rr**2-1.123*rr**4)
    # Gently deform a freely tumbling disc
    X=rr*np.cos(theta);Y=rr*np.sin(theta)
    p=np.stack([X*1.009,Y*.993,h+.053*(X**2-Y**2)+.025*X*Y],-1)
    b.grid('Biconcave membrane','Red cell · membrane',p)
    return b
def radical_sphere(n):
    j=np.arange(n)
    t=j*((5**.5-1)*pi);z=(j+.5)*2/n-1
    return np.stack((np.cos(t)*np.sqrt(1-z*z),np.sin(t)*np.sqrt(1-z*z),z),1)
def balls(b,name,material,positions,radius,seg=10,rows=7,scale=(1,1,1)):
    p=np.array(positions)
    if len(p)==0:return
    u,v=np.meshgrid(np.arange(seg)*2*pi/seg,np.linspace(-pi/2+.0001,pi/2-.0001,rows))
    nm=np.stack([np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)],-1)
    vs=p[:,None,None,:]+np.asarray(radius).reshape(-1,1,1,1)*nm*scale
    k=np.arange(seg*rows).reshape(rows,seg)
    j=np.roll(k,-1,axis=1)
    f=np.stack([k[:-1],j[:-1],j[1:],k[:-1],j[1:],k[1:]],-1).reshape(-1,3)
    faces=f[None,:,:]+np.arange(len(p))[:,None,None]*(seg*rows)
    b.mesh(name,material,vs,faces,np.broadcast_to(unit(nm/scale),vs.shape))
def helix(b,path,width=.055,pitch=.108,flip=1,mat='Protein · backbone',name='Protein helix'):
    h=np.array(path)
    T=unit(np.gradient(h,axis=0));up=unit(h)
    a=unit(np.cross(T,up));c=unit(np.cross(T,a))
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(h,axis=0),axis=1))]
    theta=2*pi/pitch*l*flip
    envelope=np.clip((l[-1]-l)/(.72*pitch),0,1)*np.clip(l/(.72*pitch),0,1)
    hel=h+width*(.53+.47*envelope[:,None])*(np.cos(theta)[:,None]*a+np.sin(theta)[:,None]*c)
    b.tube(name,mat,hel,width*.51,10)
    b.tube('Amino acid ribbon',mat,h,width*.6,9)
def particles(hdl=False):
    b=Build('HDL' if hdl else 'LDL')
    palette=(['#218b8f','#34c6c0','#6eefda','#397b94','#4ce4d2','#c0fff0','#a5ffe9','#d7ffef','#4abbb6'] if hdl else
             ['#c46c22','#f69b41','#ffc460','#d2561f','#ffb932','#ffe7a4','#ffeab9','#fff3e0','#ffad6c'])
    mats=['Surface · base','Surface · phospholipid A','Surface · phospholipid B','Surface · phospholipid C','Surface · phospholipid D','Surface · phospholipid E','Protein · backbone','Protein · folded','Protein · accent']
    for i,(m,c) in enumerate(zip(mats,palette)):b.material(m,c,.21 if i in [3,4,7] else .08,.32 if i<6 else .5,.015 if i>=6 else .002,8+int(hdl))
    b.material('Neutral core · gold','#ffb04c',.25,.29,.031,10)
    b.material('Neutral core · amber','#f68f20',.19,.34,.02,10)
    b.group='01  •  Core'
    b.sphere('Core','Surface · base',(0,0,0),.902 if hdl else .94,84,52)
    b.group='02  •  Surface monolayer'
    rnd=np.random.default_rng(274 if hdl else 184)
    n=545 if hdl else 1924
    sphere=radical_sphere(n)
    rad=(.077 if hdl else .043)
    sphere=unit(sphere+rnd.normal(size=sphere.shape)*(.015 if hdl else .008))
    scale=rad*rnd.uniform(.87,1.13,size=n)
    pos=sphere*((.927 if hdl else .96)+rnd.normal(size=(n,1))*(.019 if hdl else .011))
    bucket=rnd.choice(np.arange(1,6),size=n,p=[.34,.20,.13,.24,.09])
    for j in range(1,6):
        mask=bucket==j
        balls(b,'Head groups %d'%j,mats[j],pos[mask],scale[mask],12 if hdl else 11,8)
    b.group='03  •  Protein scaffold'
    if hdl:
        # Two curved helices, representative of an ApoA-I belt
        for i in range(2):
            t=np.linspace(-1.06+i*pi*.8,5.2+i*pi*.8,940)
            phi=.47*np.sin(2*t+.4)+.39*np.sin(t-1.7)+(-.068 if i else .068)
            path=np.stack([np.cos(phi)*np.cos(t),np.cos(phi)*np.sin(t),np.sin(phi)],1)
            helix(b,1.01*path,.049,.115,(-1)**i,mats[6+i],name='ApoA-I • helix %d'%(i+1))
        t=np.linspace(-1.65,2.1,473)
        phi=.84+.29*np.sin(1.7*t+.44)+.24*np.sin(3.8*t-.6)
        path=np.stack([np.cos(phi)*np.sin(t),-np.cos(phi)*np.cos(t),np.sin(phi)],1)
        helix(b,1.014*path,.042,.096,1,mats[8],name='Folded protein • cap')
    else:
        # Stylised single, long, irregular wrap for ApoB-100.
        t=np.linspace(-pi*.55,pi*3.45,2550)
        phi=.66*np.sin(.5*t-.12)+.38*np.sin(1.5*t+.23)+.13*np.sin(4.8*t-1)+.22*np.cos(2.9*t+.3)
        path=np.stack([np.cos(phi)*np.sin(t),-np.cos(phi)*np.cos(t),np.sin(phi)],1)
        helix(b,1.008*path,.035,.086,1,mats[6],name='ApoB-100 • continuous wrap')
        for i in range(4):
            t=np.linspace(-1,1,340)
            ang=[1.23,-.81,2.65,.02][i]+t*.86
            phi=[-.61,.69,-.42,-.67][i]+.24*np.sin(5*t+i)+.22*t
            path=np.stack([np.cos(phi)*np.sin(ang),-np.cos(phi)*np.cos(ang),np.sin(phi)],1)
            helix(b,1.012*path,.029,.075,1,mats[7 if i%2 else 8],name='ApoB-100 • domain %d'%(i+1))
    return b
def tracer():
    b=Build('Tracer');b.material('Marker','#b9fbef',0,.7,.22,11)
    b.sphere('Ink','Marker',(0,0,0),1,10,6)
    return b
def carrier():
    b=Build('Sterol')
    b.material('C • carbon','#ffbd5a',.47,.31,.09,10)
    b.material('O • oxygen','#ff6136',.46,.34,.09,10)
    b.material('H • hydrogen','#fdf0db',.1,.33,.07,10)
    b.material('Bond','#ffe9b6',.54,.42,.04,10)
    # Only used if chemically correct coordinates are supplied.
    out=MOD/'cholesterol.json'
    if not out.exists():return None
    data=json.loads(out.read_text());p=np.array(data['pos']);p=(p-p.mean(0))/np.linalg.norm(p-p.mean(0),axis=1).max()
    for (k,name,r0) in [(6,'C • carbon',.052),(8,'O • oxygen',.056),(1,'H • hydrogen',.030)]:
        balls(b,name,name,p[np.array(data['element'])==k],r0,20,12)
    for a,c,order in data['bonds']:
        off=unit(np.cross(p[a]-p[c],[0,0,1]))*.0185
        for i in range(order):b.tube('Bond','Bond',p[[a,c]]+off*(i*2-order+1),.012 if order==2 else .014,10)
    return b
if __name__=='__main__':
    for m in [cell(),particles(0),particles(1),tracer(),carrier()]:
        if m:m.save()

