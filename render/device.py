"""Drift. Product industrial design & sectional components in millimetres."""
from geometry import *
import mapbox_earcut
def type3d(b,name,mat,text,size,center,face="Manrope-700",ang=(90,0,0),kern=-.04):
    from fontTools.ttLib import TTFont
    from fontTools.pens.basePen import BasePen
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f=TTFont(ROOT/'fonts'/(face+'.ttf'));gs=f.getGlyphSet(); cmap=f.getBestCmap()
    em=f['head'].unitsPerEm;scale=size/em
    class Flatten(BasePen):
        def __init__(self,gs):
            super().__init__(gs);self.paths=[]
        def _moveTo(self,p):self.paths.append([np.array(p,dtype=float)])
        def _lineTo(self,p):self.paths[-1].append(np.array(p,dtype=float))
        def _qCurveToOne(self,p,q):
            a=self.paths[-1][-1]
            for t in np.linspace(0,1,9)[1:]:self.paths[-1].append(a*(1-t)**2+np.array(p)*2*t*(1-t)+np.array(q)*t*t)
        def _curveToOne(self,p,q,r):
            a=self.paths[-1][-1]
            for t in np.linspace(0,1,11)[1:]:self.paths[-1].append(a*(1-t)**3+np.array(p)*3*t*(1-t)**2+np.array(q)*3*t*t*(1-t)+np.array(r)*t**3)
    width=sum((gs[cmap[ord(ch)]].width*scale+kern*size) for ch in text)-kern*size
    off=-width*.5
    start=len(b.parts)
    for ch in text:
        g=gs[cmap[ord(ch)]]
        pen=Flatten(gs);g.draw(pen)
        paths=[np.array(p)*scale+[off,-.355*size] for p in pen.paths];off+=scale*g.width+kern*size
        if not paths:continue
        def area(p):
            return ((p[:,0]*np.roll(p[:,1],-1))-(p[:,1]*np.roll(p[:,0],-1))).sum()*.5
        order=sorted(paths,key=lambda p:-abs(area(p)))
        negative=area(order[0])<0
        outers=[p for p in order if (area(p)<0)==negative]; holes=[p for p in order if (area(p)<0)!=negative]
        for p in outers:
            paths=[p]+[h for h in holes if (h.min(0)>p.min(0)).all() and (h.max(0)<p.max(0)).all()]
            v=np.concatenate(paths)
            f=mapbox_earcut.triangulate_float64(v,np.cumsum([len(u) for u in paths]).astype('uint32')).reshape(-1,3)
            b.mesh(name,mat,np.column_stack([v,v[:,0]*0])@rot(ang).T+center,f,np.tile([0.,0.,1.],(len(v),1))@rot(ang).T)
    if len(b.parts)>start:b.merge(name,start)
def band(b,name,mat,x,z,e,y0,y1,d,r=.4,cz=169,n=216,step=2):
    r=min(r,(y1-y0)*.49,d*.49)
    prof=r_arc(x-r,z-r,e,y0+r,r,-90,0,5)
    prof+=r_fill(x,z,e,y0+r,x,z,e,y1-r,step,1,0)[1:-1]
    prof+=r_arc(x-r,z-r,e,y1-r,r,0,90,5)
    prof+=r_arc(x-d+r,z-d+r,e,y1-r,r,90,180,5)
    prof+=r_fill(x-d,z-d,e,y1-r,x-d,z-d,e,y0+r,step,-1,0)[1:-1]
    prof+=r_arc(x-d+r,z-d+r,e,y0+r,r,180,270,5)+[prof[0]]
    curve_ring(b,name,mat,prof,n,cz)
def build():
    b=Build('Drift')
    b.material('Shell · pearl','#f3f1e9',.085,.4,mode=1,amount=.019)
    b.material('Front · frost','#f5f4ed',.08,.38,mode=1,amount=.004)
    b.material('Back · mist','#c9c9c2',.38,.36)
    b.material('Rim · aluminum','#b9c1c1',.71,.31,mode=1,amount=.02)
    b.material('Chrome','#d1d1ca',.96,.12)
    b.material('Liner · deep slate','#192428',.10,.55)
    b.material('Gasket · graphite','#222b2c',.1,.5)
    b.material('Tray · air knit','#606d70',.04,.6,mode=2,amount=1)
    b.material('Sensor · night glass','#0a191d',.28,.13,mode=3)
    b.material('Status · ice','#4bffec',.12,.14,1.75,mode=4)
    b.material('Signal · amber','#ffac58',.28,.16,1.55,mode=4)
    b.material('Edge · titanium','#778282',.83,.24)
    b.material('Copper coil','#f4a363',.93,.24)
    b.material('Enamel · opal','#b2f7e4',.48,.24,.16)
    b.material('Mount · ceramic','#4d5f61',.42,.32)
    b.material('Print · ink','#172b2c',.13,.35)
    b.material('Print · white','#f2f3ed',.15,.28,.08)
    b.material('Tread','#121b1e',.02,.72)
    z=169;E=2.55;I=2.18
    def ring(name,mat,prof,n=232):curve_ring(b,name,mat,prof,n,z)
    b.group='01  •  Outer case'
    p=r_arc(152,121,E,-88,24,-90,0,18)
    p+=r_fill(176,145,E,-88,176,145,E,73,33,1,0)[1:]
    p+=r_arc(175.1,144.1,E,73.05,.9,0,90,4)[1:]+[(163,132,E,73.95,0,1)]
    p+=[(162,131,E,73,-1,0),(162,131,E,-81,-1,0),(152,121,E,-98,-1,0),(152,121,E,-112,-1,0)]
    ring('Monocoque · continuous radius','Shell · pearl',p)
    # Gradient-free face rolling over into the bore
    p=r_fill(152,121,E,-112,120,100,2.22,-112,10,0,-1)
    p+=r_arc(120,100,2.22,-99,13,270,180,15)[1:]
    p+=[(107,87,2.22,-96,-1,0),(149,120,E,-96,0,1),(152,121,E,-112,1,0)]
    ring('Front shell · soft return','Shell · pearl',p)
    band(b,'Rear case break','Gasket · graphite',175.2,144.2,E,73.7,75.12,5,.19)
    band(b,'Rear edge · polished','Rim · aluminum',175.9,144.9,E,74.9,77.6,5,.5)
    p=r_arc(175.15,144.15,E,78.35,.8,-90,0,4)+[(175.95,144.95,E,88,1,0)]
    p+=r_arc(151.95,120.95,E,88,24,0,90,18)[1:]
    p+=r_fill(151.95,120.95,E,112,107,87,2.2,112,12,0,1)[1:]
    p+=r_arc(107,87,2.2,103,9,90,180,11)[1:]
    p+=[(98,78,2.2,93,-1,0),(150,120,E,93,0,-1),(163,132,E,77.55,0,-1),p[0]]
    ring('Soft edge · rear','Back · mist',p)
    b.group='02  •  Entrance'
    band(b,'Entrance · outer chamfer','Chrome',107.32,87.32,2.22,-101,-94.2,2.35,.58)
    band(b,'Entrance · dark glass bezel','Sensor · night glass',106.1,86.1,2.22,-100.25,-90.7,12.2,2.3)
    band(b,'Entrance · knife edge','Rim · aluminum',95.1,75.1,2.22,-99,-95.6,2.1,.62)
    band(b,'Light guide · continuous ice','Status · ice',103,83,2.22,-100.64,-99.1,1.32,.6)
    band(b,'Inner · graphite','Gasket · graphite',93.42,73.42,2.22,-97.4,-86,3.1,1)
    band(b,'Safety edge · silicone','Liner · deep slate',92.2,72.2,2.22,-93.6,100.5,4.5,2,step=50)
    band(b,'Rear exit · black','Sensor · night glass',99,79,2.21,98,104,11,2.)
    band(b,'Rear throughlight','Status · ice',92,72,2.22,102.6,104.25,1.15,.5)
    for s in [-1,1]:
        for j in range(4):
            band(b,'Guide spacer %s %s'%(s,j),'Gasket · graphite',88.05,68.05,2.22,s*68+j*2.4,s*68+j*2.4+1,.79,.32,step=1)
    # Registration ticks and light windows
    start=len(b.parts)
    for j in range(-46,47):
        th=j*.0405+pi*.5
        pos=sqellipse(np.array([th]),99.05,79.05,2.22)[0]
        nm=ellipseunit(np.array([th]),99.05,79.05,2.22)[0]
        a=math.degrees(math.atan2(-nm[0],nm[1]))
        d=3.55 if j%5==0 else 1.85
        color='Status · ice' if j==0 else ('Rim · aluminum' if j%5==0 else 'Edge · titanium')
        b.block('Gauge',color,(pos[0],-100.26,pos[1]+z),(.46 if j%5==0 else .32,d,.07),.14,.03,2,1,angle=(90,-a,0))
    b.merge('Registration · index',start)
    b.group='03  •  Interface'
    type3d(b,'Wordmark','Print · ink','Drift',17.6,(0,-112.045,280.5),kern=-.065)
    # black glass status lozenge
    def hbox(n,m,p,d,r,e): b.block(n,m,p,(d[0],d[2],d[1]),r,e,14,4,(90,0,0))
    hbox('Display · rim','Edge · titanium',(0,-111.98,60.65),(67.6,1.2,14.5),7.2,.58)
    hbox('Display · smoked OLED','Sensor · night glass',(0,-112.52,60.65),(66.3,.9,13.3),6.58,.44)
    type3d(b,'Display · timer','Print · white','02 00',7.25,(-11.5,-113,60.7),face='IBMPlexMono-Medium',kern=-.015)
    for h in [-1,1]:b.sphere('Separator','Status · ice',(-11.44,-113.04,60.45+h*1.05),(.38,.11,.38),10)
    for i in range(11):
        hbox('Status %02d'%i,'Status · ice' if i<7 else 'Edge · titanium',(5+i*1.77,-113.1,60.65),(.84,.27,2.4+3.4*(.5+.5*cos(i*1.18))**2),.4,.08)
    for sign in [-1,1]:
        b.sphere('Proximity array','Sensor · night glass',(135.2*sign,-112.05,169.05),(2.21,.23,2.21),28)
        b.sphere('IR window','Liner · deep slate',(135.2*sign,-112.3,169.05),(1.27,.23,1.27),24)
        b.sphere('IR catchlight','Edge · titanium',(135.2*sign+.27,-112.52,169.68),(.26,.05,.26),12)
    # Side inscriptions and acoustic/cooling slits
    for sign in [-1,1]:
        a=(90,0,90*sign)
        type3d(b,'Serial · D01','Print · ink','DRIFT   /   01',5.0,(176.05*sign,-48*sign,169),face='IBMPlexMono-Medium',ang=a,kern=.06)
        start=len(b.parts)
        for i in range(34):
            y=-75+i*4.13
            for row in range(3):
                th=-.92-.043*row
                yz=sqellipse(np.array([th]),176,145,E)[0];nm=ellipseunit(np.array([th]),176,145,E)[0]
                b.sphere('Vent','Gasket · graphite',(sign*(yz[0]+.02),y,z+yz[1]),(.25,1.10,1.10),10,6,(0,-math.degrees(math.atan2(nm[1],nm[0]*sign)),0))
        b.merge('Ventilation grille',start)
        # Small metal part lines around each corner of the service cap
    b.group='04  •  Plinth' 
    for title,mat,cz,width,depth,h,cr,be in [
        ('Traction','Tread',2,232,192,4,30,1.5),
        ('Foot · alloy','Rim · aluminum',9,254,210,14,35,4),
        ('Seam','Gasket · graphite',16.5,248,204,2.2,32,.9),
        ('Foot · saddle','Back · mist',30,238,197,26,36,8),
        ('Rest · isolator','Liner · deep slate',44,200,180,6,24,2.5)]:
        b.block(title,mat,(0,0,cz),(width,depth,h),cr,be,20,7,steps=8)
    b.group='05  •  Arm support'
    b.block('Slide · alloy','Edge · titanium',(0,-31,107.8),(103,321,9),34,3,18,7,steps=18)
    b.block('Slide · track','Gasket · graphite',(0,-32,111.6),(103.5,323,4),35,1.75,18,5,steps=14)
    b.block('Rest · body','Rim · aluminum',(0,-32,114.9),(109.5,328,6.9),35,2.75,20,7,steps=16)
    b.block('Rest · cushion','Tray · air knit',(0,-32,120.1),(105,321,8.4),33,4.1,18,7,steps=18)
    for sign in [-1,1]:
        b.block('Side bolster','Tray · air knit',(46.5*sign,-32,125),(12,278,10),5.9,4.9,12,5,(0,-25*sign,0),steps=6)
    # Hidden anatomy, kept as real, separate mechanical groups for cutaway animation.
    b.group='06  •  Magnet'
    band(b,'Cryostat · outer','Mount · ceramic',148,122,2.24,-83.5,86,49,5,step=12)
    for j in range(9):
        band(b,'Primary section %02d'%(j+1),'Copper coil',151,125,2.24,-75+j*17,-61+j*17,10,1.45,n=136)
    b.group='07  •  Gradient insert'
    band(b,'Local gradient former','Mount · ceramic',98,78,2.22,-79,79,4.7,1.8)
    for j in range(20):
        band(b,'Gradient trace %02d'%(j+1),'Enamel · opal',99.95,79.95,2.22,-76+j*7.9,-74+j*7.9,2,.65,n=120)
    # Localized transverse B1 elements above the dorsal vein. Spatial
    # selectivity would also require slice gradients and decoupling.
    for count,(group,yo,mat,active) in enumerate([('08  •  Tag array',14,'TX · enamel','#ff9b39'),('09  •  Receive array',-14,'RX · enamel','#28d9c7')]):
        b.group=group
        b.material(mat,active,.74,.3,.92,13,amount=count)
        b.block('Floating RF former','Mount · ceramic',(3,yo,207.3),(50,24,2.5),6,.7,n=9,k=5)
        for j in range(4):
            a=np.linspace(0,2*pi,160,endpoint=False)
            x=23.1-j*1.40
            y=10.65-j*1.40
            u,v=sqellipse(a,x,y,3.4).T
            path=np.stack([u+3,v+yo,208.9+u*0],1)
            b.tube('Resonator %d'%j,mat if j!=2 else 'Copper coil',path,.557,12,loop=True,spine=np.array([0.,0.,1.]))
        for sign in (-1,1):
            b.block('Trim capacitor','Rim · aluminum',(3+sign*19.3,yo,209.63),(3.35,3.12,1.8),.5,.32,n=4,k=3)
            b.block('Trim window','Liner · deep slate',(3+sign*19.3,yo,210.5),(1.46,2.85,.31),.12,.05,n=3,k=2)
        b.block('Shielded feed','Gasket · graphite',(3,yo,220),(4,3.8,23),.9,.4,n=6,k=3)
        b.block('Travel carriage','Mount · ceramic',(3,yo,233),(61,25,9),3,.8,n=8,k=3)
        for side in [-1,1]:
            b.block('Depth slide','Rim · aluminum',(3+side*21,yo,220.2),(3.24,5.5,22.7),1.58,.84,n=8,k=4)
    # Curved insert covers the exposed receive head above the skin.
    b.group='10  •  Sensor cover'
    b.block('Floating reader · membrane','Liner · deep slate',(3,0,204.4),(54,54,3.65),8,1.5,n=14,k=6)
    for sg in (-1,1):
        b.block('Reader · sidewall','Gasket · graphite',(3+sg*26.,0,219),(1.6,49,27.3),.78,.51,n=6,k=3)
        b.block('Reader · endwall','Gasket · graphite',(3,sg*26.,219),(49,1.5,27.3),.72,.48,n=6,k=3)
    return b
if __name__=='__main__':build().save()

