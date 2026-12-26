"""Run with Blender 4.3 or compatible. Creates a self-contained editable shot project."""
import os,sys,json,math
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector,Matrix,Quaternion
from math import radians
root=Path(__file__).resolve().parents[1];mod=root/'model'
bpy.ops.wm.read_factory_settings(use_empty=True)
ctx=bpy.context
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
data=bpy.data
mats={}; groupmap={}; origins={}
def crgb(x):
    c=np.array(list(bytes.fromhex(x.lstrip('#'))))/255.
    return tuple(np.where(c<.04,c/12.92,((c+.055)/1.055)**2.4))+(1.,)
def paint(key,ma):
    if key in mats:return mats[key]
    r,g,b,metal,rough,emit,mode,amount,texture=ma
    m=data.materials.new(key);m.diffuse_color=(r,g,b,1);m.metallic=metal;m.roughness=rough
    m.use_nodes=True;n=m.node_tree.nodes;links=m.node_tree.links;bs=n.get('Principled BSDF')
    bs.location=(120,60)
    bs.inputs['Base Color'].default_value=(r,g,b,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if emit>0:
        bs.inputs['Emission Color'].default_value=(r,g,b,1);bs.inputs['Emission Strength'].default_value=emit
    if mode==2 or mode==1:
        nTex=n.new('ShaderNodeTexNoise');nTex.location=(-460,64);nTex.inputs['Scale'].default_value=96 if mode==2 else 480
        bump=n.new('ShaderNodeBump');bump.location=(-149,60);bump.inputs['Distance'].default_value=.13 if mode==2 else .06;bump.inputs['Strength'].default_value=.09 if mode==2 else .047
        links.new(nTex.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    if mode==6:
        img=data.images.load(str(root/'app'/'Screen-2.png'),check_existing=True)
        img.name='Drift  |  Demo chart';img.pack()
        tex=n.new('ShaderNodeTexImage');tex.image=img;tex.location=(-420,60)
        links.new(tex.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=1.1
        bs.inputs['Base Color'].default_value=(0,0,0,1)
    mats[key]=m;return m
def makecoll(s,parent=None):
    c=data.collections.new(s)
    if parent is not None:parent.children.link(c)
    return c
def makegeo(name,number):
    pkg=np.load(mod/(name+'.npz'))
    matspec=json.loads(str(pkg['mats']));meta=json.loads(str(pkg['meta']));verts=pkg['verts'];tris=pkg['faces']
    parent=makecoll('M%02d   /   %s'%(number,name));subgroups={}
    for group,nn,ma,vo,vc,to,tc in meta:
        if group not in subgroups:subgroups[group]=makecoll(group,parent)
        # Preserve both the original and custom split normals for every vertex
        me=data.meshes.new(nn)
        me.vertices.add(vc);me.loops.add(tc*3);me.polygons.add(tc)
        vv=verts[vo:vo+vc];ff=tris[to:to+tc];co=vv[:,:3].copy()
        # Local, sensible origins for separate selected objects
        pivot=(co.min(0)+co.max(0))*.5
        co-=pivot
        me.vertices.foreach_set('co',co.ravel())
        me.loops.foreach_set('vertex_index',ff.ravel())
        me.polygons.foreach_set('loop_start',np.arange(0,tc*3,3,dtype=np.int32))
        me.polygons.foreach_set('use_smooth',np.ones(tc,dtype=np.bool_))
        if matspec[ma][6]==6:
            uv=me.uv_layers.new(name='Display')
            coords=vv[ff.ravel(),6:].copy();coords[:,1]=1-coords[:,1]
            uv.data.foreach_set('uv',coords.ravel())
        me.update(calc_edges=True)
        me.normals_split_custom_set_from_vertices(vv[:,3:6].tolist())
        obj=data.objects.new(nn,me);obj.location=pivot;obj.data.materials.append(paint(ma,matspec[ma]));subgroups[group].objects.link(obj)
        obj['Source mesh']=name;obj['Component']=group
    parent.use_fake_user=True
    groupmap[name]=parent
    print('Geometry',name,len(parent.all_objects),flush=True)
    if name=='Drift':
        ext=makecoll('Envelope only');groupmap['Enclosure']=ext
        for g,c in subgroups.items():
            if int(g[:2])<6 or int(g[:2])==10:ext.children.link(c)
        coils=makecoll('Local resonators');groupmap['RF']=coils
        for g,c in subgroups.items():
            if int(g[:2]) in [8,9]:
                for obj in c.objects:
                    if not obj.name.startswith(('Shielded feed','Travel carriage','Depth slide')):coils.objects.link(obj)
def lookat(obj,pt):
    obj.rotation_euler=(Vector(pt)-obj.location).to_track_quat('-Z','Y').to_euler()
def makecamera(scene):
    camera=data.objects.new('Lens   /   '+scene.name,data.cameras.new('Optics   /   '+scene.name));scene.collection.objects.link(camera)
    camera.data.clip_start=.18;camera.data.clip_end=6000;camera.data.sensor_fit='HORIZONTAL';camera.data.sensor_width=36;camera.rotation_mode='QUATERNION'
    scene.camera=camera
    return camera
def keycamera(cam,info,scale=1,frame=None):
    c=Vector(info[0:3])*scale;at=Vector(info[3:6])*scale;up=Vector(info[6:9]);direction=(at-c).normalized()
    right=direction.cross(up).normalized();trueup=right.cross(direction)
    R=Matrix([right,trueup,-direction]).transposed()
    qt=R.to_quaternion()
    if cam.rotation_quaternion.dot(qt)<0:qt.negate()
    cam.location=c;cam.rotation_quaternion=qt;cam.data.lens=36.*(at-c).length/(scale*info[9])
    cam.data.dof.focus_distance=(at-c).length
    if frame is not None:
        for prop in ['location','rotation_quaternion']:cam.keyframe_insert(data_path=prop,frame=frame)
        cam.data.keyframe_insert(data_path='lens',frame=frame)
def setup(sc,cat='product',center=(0,0,145),scale=1):
    sc.render.engine='CYCLES';sc.cycles.samples=36;sc.cycles.use_denoising=False
    sc.render.resolution_x=1080;sc.render.resolution_y=1350;sc.render.resolution_percentage=100;sc.render.fps=30;sc.render.fps_base=1.
    sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.001;sc.unit_settings.length_unit='MILLIMETERS'
    world=data.worlds.new('Studio   /   '+sc.name)
    world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=crgb({'product':'#dcf0ef','motion':'#711328','carrier':'#183f49','ink':'#152e36'}[cat]);bg.inputs['Strength'].default_value=.77 if cat=='product' else .56
    sc.world=world
    rig=makecoll('Lighting   /   '+sc.name,sc.collection)
    for nm,pos,power,side,color in [('Soft key',(-430,-545,520),5800000,610,(1,.966,.866)),('Cool edge',(320,590,390),6370000,480,(.79,.91,1)),('Strip',(650,-115,165),1760000,380,(.88,.95,1))]:
        l=data.lights.new(nm,'AREA');l.energy=power*scale**2*.34;l.color=color;l.shape='RECTANGLE';l.size=side*scale;l.size_y=side*(1.4 if nm!='Strip' else .28)*scale
        ob=data.objects.new(nm,l);ob.location=Vector(pos)*scale+Vector(center);lookat(ob,center)
        rig.objects.link(ob)
    return makecamera(sc)
def instance(sc,name,key,ix):
    ob=data.objects.new(name+'   /   %03d'%(ix+1),None);ob.instance_type='COLLECTION';ob.instance_collection=groupmap[key]
    ob.empty_display_size=1.8;ob.rotation_mode='QUATERNION';ob.empty_display_type='PLAIN_AXES'
    sc.collection.objects.link(ob);return ob
def linear(obj):
    a=obj.animation_data
    if not a or a.action is None:return
    for f in a.action.fcurves:
        for p in f.keyframe_points:p.interpolation='LINEAR'
def shot_scene(shot):
    title=shot['name']
    names={'vein':'Through the vein','reveal':'Reveal','detail':'Timer macro','arm':'Positioning','tag':'Tag and receive','carriers':'Two carriers','diffusion':'Diffusion','spectrum':'Lipid spectrum','phone':'Private trends','motion':'Bulk flow','unknown':'The open question','split':'Constant total','close':'Final study'}
    sc=data.scenes.new('%02d   /   %s'%(shot['index'],names[title]))
    mult=1.;cat='product';lightscale=1
    if title in ('carriers','diffusion','spectrum','split'):cat='carrier';mult=78.;lightscale=.55
    if title in ('vein','motion'):cat='motion';mult=61.;lightscale=.6
    if title in ('tag','unknown'):cat='ink';lightscale=.55
    if title=='phone':lightscale=.31
    sc.frame_start=1;sc.frame_end=shot['frames'];sc['Edit in (zero-based)']=shot['start']
    cam=setup(sc,cat,center=Vector(shot['keys'][0]['camera'][3:6])*mult,scale=lightscale)
    objs=[]
    for i,name in enumerate(shot['models']):
        ref='Enclosure' if name=='Drift' else name
        objs.append(instance(sc,name,ref,i))
    for k in shot['keys']:
        f=k['frame'];keycamera(cam,k['camera'],mult,f)
        for ob,xf in zip(objs,k['xforms']):
            M=Matrix([xf[0:4],xf[4:8],xf[8:12],[0,0,0,1]])
            loc,q,scale=M.decompose()
            if q.dot(ob.rotation_quaternion)<0:q.negate()
            ob.location=loc*mult;ob.rotation_quaternion=q;ob.scale=scale*mult
            for path in ['location','rotation_quaternion','scale']:ob.keyframe_insert(data_path=path,frame=f)
    for item in [cam,cam.data]+objs:linear(item)
    sc.frame_set(max(1,int(sc.frame_end*.56)))
    sc['Rendering note']='Geometry, timings and cameras match the stage. Final lighting and 2D graphics use the included dedicated renderer.'
    sc.use_fake_user=True;print(sc.name,'keyed',flush=True)
scene=ctx.scene;scene.name='00   /   Drift assembly'
for i,n in enumerate(('Drift','Phone','Arm','Vessel','LDL','HDL','Erythrocyte','Sterol')):makegeo(n,i+1)
scene.collection.children.link(groupmap['Drift'])
cam=setup(scene)
keycamera(cam,[477,-907,469,0,-26,158,0,0,1,518])
scene.frame_start=1;scene.frame_end=180;scene.frame_set(1)
scene['Dimensions']='Millimetres. Industrial design study, without safety or medical validation.'
sc2=data.scenes.new('00b   /   Phone and chart');sc2.collection.children.link(groupmap['Phone']);sc2.use_fake_user=True
c=setup(sc2,center=(0,0,0),scale=.36);keycamera(c,[55,-43,407,0,0,0,0,1,0,156])
sc3=data.scenes.new('00c   /   Carrier library');sc3.use_fake_user=True
for i,key in enumerate(['LDL','HDL','Sterol','Erythrocyte']):
    o=instance(sc3,key,key,i)
    o.location=[(-86,0,85),(96,0,87),(-85,0,-106),(99,0,-109)][i]
    o.scale=(72,72,72);o.rotation_quaternion=Quaternion((1,0,0),radians(52) if i==3 else .1)
c=setup(sc3,'carrier',center=(0,0,0),scale=.53);keycamera(c,[0,-820,44,0,0,0,0,0,1,379])
sc3['Scales']='Each model in this index is normalized independently.'
index=json.loads((mod/'Blocking.json').read_text())
for shot in index['shots']:shot_scene(shot)
# Keep an immediately useful modeling view on open.
ctx.window.scene=scene
for screen in data.screens:
    for a in screen.areas:
        if a.type!='VIEW_3D':continue
        space=a.spaces.active;space.clip_start=.13;space.clip_end=8000;space.lens=54
        space.overlay.show_overlays=False;space.shading.color_type='MATERIAL'
        space.shading.show_cavity=True;space.shading.cavity_type='BOTH';space.shading.curvature_ridge_factor=.64;space.shading.curvature_valley_factor=.72
        space.shading.show_specular_highlight=True
        r=space.region_3d;r.view_perspective='PERSP';r.view_distance=849;r.view_location=(0,0,151);r.view_rotation=cam.rotation_quaternion
note=data.texts.new('START HERE')
note.write('''DRIFT  /  SCENE LIBRARY
Use the Scene dropdown in the top bar. Scene 00 is the layered product.
Toggle the first three collections to see the magnet and gradient insert.
For the head, hide the sensor cover too. 00b is an editable handset.
The remaining scenes have animated cameras and linked instances of the
source assets. Use Object > Apply > Make Instances Real for local geometry.
The camera keyframes are independent for each scene and use 30 frames/s.
Shot 06 is fully vector and lives in render/titles.py. Final plates use
the supplied CPU renderer, with custom material lighting and depth effects.
For the finished film cut with separate audio, open the timeline project.
The product, dimensions, animation and on-screen values are conceptual.
''')
for obj in scene.objects:obj.select_set(False)
for s in data.scenes:s.render.filepath='//renders/'+s.name.split(' ')[0]+'_'
bpy.ops.wm.save_as_mainfile(filepath=str(mod/'Drift.blend'),compress=True)
print('Saved',len(data.objects),'objects',len(data.meshes),'meshes',len(data.scenes),'scenes',flush=True)

