"""Rebuild Drift-Edit.blend with Blender 4.3, a 14-shot, seven-channel native cut.
Usage: blender -b --factory-startup --python-exit-code 1 -P timeline.py
"""
import bpy,math,json
from pathlib import Path
film=Path(__file__).resolve().parent
root=film.parent
FPS=30;N=1800
chapters=json.loads((film/'shots.json').read_text())
captions=json.loads((film/'captions.json').read_text())
def f(t):return min(N,math.ceil(t*FPS-1e-8))+1
def c(s,a=1.):
    def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    return tuple(linear(k/255.) for k in bytes.fromhex(s))+(a,)
labels=['Blood in motion','Meet Drift','Two minutes','Positioning','Tag and receive','Subtract the scans','Two carriers','Diffusion','Lipid spectrum','On the phone','Bulk flow','Open question','Same total','Blinded study']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
sc.name='Drift   /   One minute'
sc.frame_start=1;sc.frame_end=N
sc.render.fps=FPS;sc.render.fps_base=1.
sc.render.resolution_x=1080;sc.render.resolution_y=1350;sc.render.resolution_percentage=100;sc.render.use_sequencer=True
sc.render.image_settings.file_format='FFMPEG'
sc.render.ffmpeg.format='MPEG4'
sc.render.ffmpeg.codec='H264';sc.render.ffmpeg.audio_codec='AAC'
sc.render.ffmpeg.constant_rate_factor='HIGH';sc.render.ffmpeg.ffmpeg_preset='GOOD'
sc.render.ffmpeg.audio_bitrate=192;sc.render.ffmpeg.audio_mixrate=48000
sc.render.filepath='//../masters/Drift-recut.mp4'
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
sc.sequencer_colorspace_settings.name='sRGB'
sc.sync_mode='AUDIO_SYNC'
se=sc.sequence_editor_create()
seq=se.sequences
# First save establishes the directory for Blender's // paths.
bpy.ops.wm.save_as_mainfile(filepath=str(film/'Drift-Edit.blend'),compress=True)
def movie(nam,filename,layer,a,b):
    m=seq.new_movie(nam,'//'+filename,layer,1)
    assert m.frame_duration==N,(m.frame_duration,filename)
    m.frame_offset_start=a-1
    m.frame_offset_end=N+1-b
    m.channel=layer
    m.blend_type='REPLACE'
    assert (m.frame_final_start,m.frame_final_end)==(a,b),(nam,m.frame_final_start,m.frame_final_end)
    return m
m=movie('Archive   /   Textless plates','Plates.mp4',1,1,N+1)
m.color_tag='COLOR_05';m.mute=True
for i,(name,start,end) in enumerate(chapters):
    title=f'{i+1:02d}   /   '+labels[i]
    s=movie(title,'Picture.mp4',2,f(start),f(end))
    s.color_tag=['COLOR_01','COLOR_04','COLOR_04','COLOR_04','COLOR_05','COLOR_05','COLOR_03','COLOR_03','COLOR_03','COLOR_04','COLOR_01','COLOR_01','COLOR_03','COLOR_04'][i]
    sc.timeline_markers.new(title,frame=f(start))
font=bpy.data.fonts.load('//../fonts/InstrumentSans-500.ttf')
font.pack()
for i,(start,end,line) in enumerate(captions):
    t=seq.new_effect(f'{i+1:02d}   '+line.replace('\n',' '),'TEXT',3,f(start),frame_end=f(end))
    t.font=font;t.font_size=44.5;t.text=line
    t.color=(1,1,1,1)
    t.align_x='CENTER';t.align_y='CENTER';t.location=(.5,.109 if '\n' in line else .09)
    t.wrap_width=.93
    t.use_shadow=False;t.use_box=True;t.box_color=c('051114',.88);t.box_margin=.0155
    t.blend_type='ALPHA_OVER';t.color_tag='COLOR_08'
for i,(name,path,mute,vol) in enumerate([('Narration','Voice-60.wav',True,1.0),('Original score','Music-60.wav',True,1.0),('Sound design','Foley-60.wav',True,1.0),('Stereo master','Mix.wav',False,1.0)]):
    t=seq.new_sound(name,'//../audio/'+path,i+4,1)
    t.volume=vol;t.mute=mute;t.color_tag=['COLOR_03','COLOR_02','COLOR_04','COLOR_06'][i]
    assert t.frame_final_end==N+1,(name,t.frame_final_end)
for i,name in enumerate(['Textless backup','Picture','Captions','Voice','Music','Effects','Stereo mix']):
    se.channels[i+1].name=name
for t in seq:t.select=False
sc.frame_set(197)
sc['Edit note']='Separate captions. Mute the mix and enable the voice, music and effects strips to adjust the balance.'
# Open a combined preview/timeline workspace.
bpy.context.window.workspace.name='Drift edit'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.type='SEQUENCE_EDITOR'
        sp=area.spaces.active;sp.view_type='SEQUENCER_PREVIEW'
        sp.show_region_ui=False
        sp.show_region_toolbar=False
        sp.show_seconds=True
        for reg in area.regions:
            if reg.type in ['WINDOW','PREVIEW']:
                try:
                    with bpy.context.temp_override(area=area,region=reg):
                        if reg.type=='WINDOW':bpy.ops.sequencer.view_all()
                        if reg.type=='PREVIEW':bpy.ops.sequencer.view_all_preview()
                except RuntimeError as e:print('Optional view fit:',e)
    elif area.type=='OUTLINER':area.spaces.active.display_mode='SEQUENCE'
note=bpy.data.texts.new('READ ME   /   Drift')
note.write("""DRIFT     /     Editable timeline     /     30 fps
Channel 2 is the cut. Each shot has the same source timecode as Picture.mp4.
Channel 1 is a single, muted textless backup. Solo this for clean material.
Channel 3 contains native subtitle strips. Toggle this channel for a clean edit.
The original burned-in master has bespoke typesetting. Blender approximates it.
Channel 7 is the finished stereo audio. To remix, mute its strip and enable
the voice, score and effects strips on channels 4, 5 and 6. All run 60 s.
Press Home over the timeline or preview if it needs fitting to your display.
Open model/Drift.blend for editable 3D, or render/titles.py for motion graphics.
All data and product shots are illustrative. No clinical validation.
""")
print('Channels',[(i,q.name) for i,q in enumerate(se.channels[:8])],flush=True)
print('Strips',[(t.name,t.channel,t.frame_final_start,t.frame_final_end) for t in seq][:15],flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(film/'Drift-Edit.blend'),compress=True)
