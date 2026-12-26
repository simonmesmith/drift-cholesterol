"""Drift mechanical design study / CadQuery 2.7. Units are millimetres.
Usage: python3 enclosure.py
All outputs are form/fit models. Coils and magnet are blockouts. No tolerances,
active fields, RF matching, thermal or medical safety claims are implied.
"""
from pathlib import Path
import cadquery as cq
from math import *
out=Path(__file__).resolve().parent
X,Y,Z=352.,224.,290.
axis=169.
open_width,open_height=176.,136.
centers=28.
parts=[];assembly=cq.Assembly(name='DRIFT_Form_study')
def keep(name,p,hexcolor):
    shape=p.val() if hasattr(p,'val') else p
    if not shape.isValid():raise ValueError('Invalid '+name)
    c=[int(hexcolor[j:j+2],16)/255 for j in [0,2,4]]
    assembly.add(shape,name=name,color=cq.Color(*c))
    parts.append((name,shape))
def shell2d(w,h,depth,r,bevel,y=0,z=axis):
    a=cq.Workplane('XY').box(w,depth,h).edges('|Y').fillet(r)
    if bevel>0:a=a.edges('not |Y').fillet(bevel)
    return a.translate((0,y,z))
def aperture(w,h,d,e=0,y=0):
    # Elliptic through-aperture
    return cq.Workplane('XZ',origin=(0,y+d/2,axis)).ellipse(w/2,h/2).extrude(d)
def frame(w,h,d,wo,ho,offset):
    return aperture(w,h,d,y=offset).cut(aperture(wo,ho,d+2,y=offset))
def box(w,d,h,r,b,loc):
    s=cq.Workplane('XY').box(w,d,h).edges('|Z').fillet(r)
    if b>0:s=s.edges('not |Z').fillet(b)
    return s.translate(loc)
def pcb(w,d,t,r,position):
    return box(w,d,t,r,.09,position)
def toroid(w,h,d,y):
    return frame(w,h,d,w-2.,h-2.,y)
# A continuous skin, with a back-service split. The rear cap and shell can be
# suppressed individually. The access envelope is kept clear at the centre.
outer=shell2d(X,Z,Y,121,23)
inner=shell2d(X-11,Z-11,Y-11,115.5,17.5)
full=outer.cut(inner).cut(aperture(216,176,260))
front=full.intersect(cq.Workplane().box(500,290,500).translate((0,-72,165)))
back=full.intersect(cq.Workplane().box(500,114,500).translate((0,131,165)))
keep('01_Pearl_body',front,'efeee7');keep('02_Service_cap',back,'bfc8c6')
seal=shell2d(X-.8,Z-.8,.94,120,0,y=73.5).cut(shell2d(X-10.8,Z-10.8,2,115,0,y=73.5))
keep('03_Service_seal',seal,'273839')
keep('04_Front_bezel',frame(215,175,10,188,148,-106.99),'14292e')
keep('05_Light_pipe',frame(207,167,1.6,204,164,-112.84),'68f1da')
keep('06_Entry_lip',frame(187.8,147.8,10.,176,136,-106.99),'465659')
keep('07_Exit_lip',frame(215,175,10.,176,136,106.99),'314145')
# The magnet and gradient insert are reserved volumes.
keep('08_Main_magnet_envelope',frame(295,243,158,202,162,0),'495d60')
keep('09_Gradient_insert_envelope',frame(200,160,155,188,148,0),'bf784b')
# Relief at the top for the sliding reader housing
reader_slot=cq.Workplane().box(55,57,34).translate((3,0,237))
keep('10_Sleeve',frame(187.4,147.4,203.7,open_width,open_height,0).cut(reader_slot),'233339')
keep('11_Cushion_foot',box(231,192,4,28,1.6,(0,0,2)),'202b2b')
keep('12_Platform',box(253,209,12,34,4,(0,0,10)),'a7b5b6')
keep('13_Seam',box(248,204,1.98,30,.79,(0,0,17)),'223334')
plinth=box(236,195,33,36,7.3,(0,0,34.6)).cut(outer)
keep('14_Saddle',plinth,'c3cac8')
# Conform the underside of the sliding shoe to the elliptical opening.
guide=aperture(open_width-.85,open_height-.85,340,y=-32)
rest=box(100,320,10.7,33,3.2,(0,-32,111.5)).intersect(guide)
keep('15_Slide',rest,'7d9294')
keep('16_Arm_support',box(99,316,7.2,32,3.3,(0,-32,120.48)),'546365')
for i,sg in enumerate((-1,1)):
    keep(f'17_{i+1}_Bolster',box(11,268,9.6,5.4,4.38,(sg*44,-32,128.92)),'546365')
# Two planar resonators. Concentric turns are schematic geometry.
for sgn,title,color in [(1,'TX','e2a153'),(-1,'RX','4ad6ca')]:
    y=sgn*centers/2
    keep(f'18_{title}_former',pcb(49,23.9,2.4,5.7,(3,y,207.1)),'325053')
    for j in range(4):
        w=46.-j*2.76;d=21.-j*2.76;r=5.8-j*1.15
        track=pcb(w,d,.66,r,(3,y,208.67)).cut(box(w-1.54,d-1.54,1.4,r-.77,0,(3,y,208.67)))
        keep(f'19_{title}_loop_{j+1}',track,color)
    for h,sg in enumerate((-1,1)):
        keep(f'20_{title}_support_{h+1}',box(3.5,4.9,19.8,1.7,.61,(3+sg*21,y,219.02)),'b8c1bf')
keep('21_Front_membrane',box(54,53.2,3,7,1.3,(3,0,204.26)),'1d302e')
keep('22_Reader_mount',box(51,53.7,7,4,1.34,(3,0,232.51)),'415454')
# Small display and lens covers.
screen=shell2d(67,14.7,1.42,7.3,.63,-112.8,60.4)
keep('23_Status_display',screen,'0e2021')
for sign in (-1,1):
    sensor=cq.Workplane('XZ',origin=(sign*135,-112,169)).circle(2.3).extrude(.38)
    keep('24_Lens_'+('L' if sign==-1 else 'R'),sensor,'1e2c31')
# Export as an assembly retaining colours and component labels.
assembly.export(str(out/'Drift-Form.step'),exportType='STEP')
again=cq.importers.importStep(str(out/'Drift-Form.step'))
solids=again.solids().vals()
print('Assembly:',len(parts),'named parts. Reimported',len(solids),'solids.')
assert len(solids)>=len(parts) and all(x.isValid() for x in solids)
if __name__=='__main__':
    import sys
    if '--clash-report' in sys.argv:
        overlap=[]
        bounds={label:q.BoundingBox() for label,q in parts}
        for j,(na,a) in enumerate(parts):
            print(f'Checking {j+1}/{len(parts)}',na,flush=True)
            for nb,b in parts[j+1:]:
                aa,bb=bounds[na],bounds[nb]
                if any(getattr(aa,k+'max')<=getattr(bb,k+'min')+1e-5 or getattr(bb,k+'max')<=getattr(aa,k+'min')+1e-5 for k in 'xyz'):continue
                v=a.intersect(b).Volume()
                if v>.01:
                    overlap.append((na,nb,v))
                    print('Volume overlap (mm3)',na,nb,round(v,2))
        print('Pairs with overlap above 0.01 mm3:',len(overlap))
        assert not overlap

