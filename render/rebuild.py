"""Regenerate selected film objects from their authoring scripts and rebake occlusion.
The existing .npz meshes and .npy caches are sufficient to render without this step.
Run in a copy of the working directory. This replaces generated geometry and images.
"""
import argparse
import studio
from geometry import ROOT

def build(which):
    if studio.optics is None:
        raise SystemExit('Build the optional Embree renderer first with bash render/build.sh')
    st=studio.optics.Studio(4)
    if which in ('device','all'):
        import device
        device.build().save()
        studio.device(st,96)
        for group in [(2,),(7,),(8,9,10),(6,),(1,3),(4,),(5,)]:
            studio.addmodel(st,'Drift',lambda g,*args:int(g[:2]) in group,
                            tag='-exploded-'+str(group[0]),ray=48)
    if which in ('arm','all'):
        import arm
        arm.make().save()
        arm.vein().save()
        studio.addmodel(st,'Arm',ray=24,radius=42)
    if which in ('biology','all'):
        import biology
        for mesh in [biology.cell(),biology.particles(0),biology.particles(1),biology.carrier()]:
            mesh.save()
            studio.addmodel(st,mesh.model,ray=70,radius=.35 if mesh.model in ['LDL','HDL'] else .75)
    if which in ('phone','all'):
        import phone
        phone.phone().save()
        studio.addmodel(st,'Phone',ray=50,radius=6)
        for i,t in enumerate([.37,2.85,4.1]):
            studio.save(ROOT/'app'/f'Screen-{i+1}.png',phone.screen(t,3))

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('target',choices=('device','arm','biology','phone','all'))
    build(cli.parse_args().target)
