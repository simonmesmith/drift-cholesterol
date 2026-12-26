"""Rebuild the self-contained viewer and a GLB interchange model from the film meshes.
Uses Python, NumPy and the included font and geometry files. No external services.
"""
from pathlib import Path
import json,base64,gzip,struct,numpy as np, re
root=Path(__file__).resolve().parents[1];folder=root/'design'
stage=np.load(root/'model'/'Drift.npz')
verts=stage['verts'];faces=stage['faces']
groups=json.loads(str(stage['meta']));materials=json.loads(str(stage['mats']))
def b64(b):return base64.b64encode(b).decode('ascii')
def head(data):return gzip.compress(data,compresslevel=6,mtime=0)
def pack_html(p,output):
    s=p.read_text()
    # Retain attribution and full licenses alongside embedded fonts.
    notices=[]
    def font(m):
        family=m[1].strip('"').split('/fonts/')[-1]
        family=family.strip('"')
        license_name=family.lower().split('[')[0].split('-')[0]
        lic=root/'fonts'/(license_name+'-OFL.txt')
        nt=lic.read_text()
        if nt not in notices:notices.append(nt)
        return 'url("data:font/ttf;base64,'+b64((root/'fonts'/family).read_bytes())+'")'
    s=re.sub(r'url\(("\.\./fonts/[^"]+")\)',font,s)
    if 'DRIFT_EXPERIMENT' in s:
        j=json.loads((root/'science'/'bounds.json').read_text())
        d=j['diffusion_only']
        D=np.array(d['D_m2_s'])*1e6
        b=j['inputs']['b_s_mm2']
        K=np.exp(-np.outer(b,D))
        phases=np.reshape([w['accel_phase_per_m_s2'] for w in j['waveforms']],(-1,2))
        inputs=dict(A=d['equal_total_A'],D=D.tolist(),b=b,K=K.tolist(),p=np.linalg.pinv(K).tolist(),k=phases.tolist())
        s=s.replace('DRIFT_EXPERIMENT',json.dumps(inputs,allow_nan=False))
    if 'DRIFT_BINARY' in s:
        s=s.replace('DRIFT_BINARY',webmesh())
        s=s.replace('DRIFT_HERO',b64((folder/'Cover.jpg').read_bytes()))
    s=s.replace('</body>', '<script type="text/plain" id="font-licenses">\n'+'\n'.join(notices)+'</script>\n</body>')
    output.write_text(s)
    print(output.name,len(s),'chars',flush=True)
def webmesh():
    # 1/128 mm quantization, signed 16-bit positions, byte normals and AO.
    # Local delta-coded triangles compress efficiently without external codecs.
    v=np.round(verts[:,:3]*128-[0,0,169*128]);assert np.max(abs(v))<32768
    normal=np.round(127*np.clip(verts[:,3:6],-1,1)).astype('i1')
    ao=np.ones(len(v))
    ext=np.load(root/'model'/'Drift-ao.npy')
    q=0;localfaces=[];info=[]
    for group,name,mat,vo,vc,to,tc in groups:
        i=int(group[:2])
        if i<6 or i==10:
            ao[vo:vo+vc]=ext[q:q+vc];q+=vc
        elif i in (6,7):
            cache=root/'model'/('Drift-exploded-'+str(i)+'-ao.npy')
            if cache.exists():
                base=next(x[3] for x in groups if x[0]==group)
                ao[vo:vo+vc]=np.load(cache)[vo-base:vo-base+vc]
        # Group index, first triangle, count, material id and subcomponent.
        info.append([i,to,tc,list(materials).index(mat),name])
        localfaces.append((faces[to:to+tc]+vo).ravel())
    assert q==len(ext)
    data={'n':len(v),'triangles':len(faces),'mats':list(materials.values()),'parts':info}
    indices=np.concatenate(localfaces).astype('i4')
    diff=np.diff(indices,prepend=0)
    if abs(diff).max()>=32768:
        data['wide']=True;diff=diff.astype('<i4')
    else:diff=diff.astype('<i2')
    mask=np.rint(np.clip(ao,0,1)*255).astype('u1')
    payload=b''.join((v.T.astype('<i2').tobytes(),normal.T.tobytes(),mask.tobytes(),diff.tobytes()))
    data['buffer']=b64(head(payload))
    return json.dumps(data,separators=(',',':'))
def make_glb():
    # GLB uses metres, Y up. A model is organized in component groups and a
    # separate named node per mesh. Store per-object origins at box midpoints.
    document={'asset':{'version':'2.0','generator':'Drift design study'},'scene':0,
        'scenes':[{'name':'Drift scanner','nodes':[0]}],
        'nodes':[{'name':'Drift','children':[],'extras':{'status':'Unvalidated research concept','units':'meters'}}],
        'meshes':[],'materials':[],'accessors':[],'bufferViews':[]}
    mats=document['materials'];nodes=document['nodes'];meshes=document['meshes']
    for key,(r,g,b,m,rough,emit,*rest) in materials.items():
        mats.append({'name':key,'pbrMetallicRoughness':{'baseColorFactor':[r,g,b,1.0],'metallicFactor':m,'roughnessFactor':rough},
                     'emissiveFactor':[float(min(e*emit,1)) for e in (r,g,b)],'doubleSided':True})
    data=bytearray()
    def accessor(arr,component,typ,target,bounds=False):
        while len(data)%4:data.extend(b'\x00')
        view={'buffer':0,'byteOffset':len(data),'byteLength':arr.nbytes,'target':target};data.extend(arr.tobytes())
        acc={'bufferView':len(document['bufferViews']),'componentType':component,'count':len(arr),'type':typ}
        if bounds:
            acc['min']=arr.min(0).tolist();acc['max']=arr.max(0).tolist()
        document['bufferViews'].append(view);document['accessors'].append(acc)
        return len(document['accessors'])-1
    nodes_by_group={}
    for group,name,mat,vo,vc,to,tc in groups:
        if group not in nodes_by_group:
            nodes_by_group[group]=len(nodes)
            nodes[0]['children'].append(len(nodes))
            nodes.append({'name':group,'children':[]})
        P=verts[vo:vo+vc,:3][:,[0,2,1]]*np.array([.001,.001,-.001])
        N=verts[vo:vo+vc,3:6][:,[0,2,1]]*np.array([1.,1.,-1.])
        deg=np.linalg.norm(N,axis=1)<1e-6
        N[deg]=[0.,1.,0.];N/=np.linalg.norm(N,axis=1,keepdims=True)
        loc=.5*(P.max(0)+P.min(0));P-=loc
        F=faces[to:to+tc];assert F.min()>=0 and F.max()<vc and vc<65536
        prim={'attributes':{'POSITION':accessor(P.astype('<f4'),5126,'VEC3',34962,True),
                            'NORMAL':accessor(N.astype('<f4'),5126,'VEC3',34962)},
              'indices':accessor(F.ravel().astype('<u2'),5123,'SCALAR',34963),
              'material':list(materials).index(mat)}
        nodes[nodes_by_group[group]]['children'].append(len(nodes))
        nodes.append({'name':name,'mesh':len(meshes),'translation':loc.tolist()})
        meshes.append({'name':name,'primitives':[prim]})
    document['buffers']=[{'byteLength':len(data)}]
    h=json.dumps(document,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
    h+=b' '*(-len(h)%4);data+=b'\x00'*(-len(data)%4)
    s=struct.pack('<4sIIII',b'glTF',2,28+len(h)+len(data),len(h),0x4e4f534a)+h+struct.pack('<I4s',len(data),b'BIN\x00')+data
    path=folder/'Drift.glb';path.write_bytes(s)
    print('GLB',len(meshes),'meshes,',len(s),'bytes',flush=True)
if __name__=='__main__':
    import sys
    dest=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root/'masters'
    dest.mkdir(exist_ok=True,parents=True)
    make_glb()
    pack_html(root/'app'/'index.html',dest/'Drift-Phone.html')
    if (folder/'viewer.template.html').exists():pack_html(folder/'viewer.template.html',dest/'Drift-3D.html')

    pack_html(root/'science'/'experiment.template.html',dest/'Drift-Experiment.html')
