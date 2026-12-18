"""Inspect the real light rigs and, if present, the animated wet wake.
Run in Blender after opening a complete, unpacked Nocturne project.
A camera mask and the active materials are checked here. Occlusion is checked on film.
"""
import sys,hashlib,json,math,bpy,numpy as np,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from edit import get,group
from lead import vtx
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def inspect_glass(S,score):
    prefix='Parhelion   /   '
    face=get('Hunter · lead')
    m=get('Helmet',face.children_recursive)
    sweep=S.objects[prefix+'sweep']
    hit=S.objects[prefix+'last return']
    rig=S.objects[prefix+'optical bench']
    assert sweep.parent==hit.parent==rig
    rays=[o for o in rig.children_recursive if o.type=='CURVE']
    materials=set(q.active_material for q in rays)
    assert len(rays)>=14 and len(materials)==7
    for o in rays:
        assert o.visible_glossy and not o.visible_camera and not o.visible_shadow and not o.visible_diffuse
    photons=get(prefix+'one bright return').active_material
    reed=get(prefix+'sweep line').active_material
    def energy(mat):
        return next(node for node in mat.node_tree.nodes if node.type=='EMISSION').inputs['Strength'].default_value
    values=[]
    previous=None
    for f in range(216,302):
        S.frame_set(f)
        if f in {216,301}:
            assert all(o.hide_render for o in rays)
            continue
        assert not any(o.hide_render for o in rays)
        assert min(rig.scale)>.048 and max(rig.scale)<.231
        heading=math.degrees(sweep.rotation_euler.z)
        if previous is not None:assert abs(heading-previous+8.47)<.0005,(heading,previous)
        previous=heading
        point=hit.location.copy()
        local=(m.matrix_world.inverted()@rig.matrix_world).translation
        assert min(float(energy(photons)),float(energy(reed)))>-.00001
        values.append(dict(frame=f,heading=heading,return_energy=energy(photons),
                          sweep_energy=energy(reed),displacement=list(point),radius=rig.scale.z,
                          virtual_light_in_helmet_space=list(local)))
    assert len(values)==84
    by_id={r['frame']:r for r in values}
    assert by_id[219]['return_energy']>by_id[245]['return_energy']>0
    assert max(abs(by_id[i]['return_energy'])for i in range(253,301))<1.e-5
    assert by_id[261]['sweep_energy']>by_id[219]['sweep_energy']>0
    assert abs(by_id[300]['sweep_energy'])<1.e-5
    assert abs(score['returns'][-1]-219)<.05 and abs(score['empty']-(219+360./8.47))<.01
    assert all(abs((b-a)-360./8.47)<.001 for a,b in zip(score['returns'],score['returns'][1:]))
    return dict(objects=len(rays),materials=len(materials),schedule=score,samples=values)

def inspect_mist(S):
    prefix='Halation   /   '
    body=get('Airframe',get('VESPER').children)
    plumes=[get(prefix+'braided wake, '+name)for name in ('port','starboard')]
    layers=group(prefix+'vapor peeling from rim')
    volumes=[o for o in S.objects if o.name.startswith(prefix)and 'suspended ice'in o.name]
    assert len(layers)==6 and len(volumes)in {0,2}
    for o in plumes:
        mesh=o.data
        assert mesh.attributes['Feather'].domain=='POINT'
        assert len(mesh.vertices)==2471 and len(mesh.polygons)==2439
        keys=mesh.shape_keys
        assert not keys.use_relative and len(keys.key_blocks)==86
        t=[a.frame for a in keys.key_blocks]
        assert min(np.diff(t))>0.
    for o in layers:
        assert o.parent==body and len(o.data.vertices)==5040 and len(o.data.polygons)==4898
    assert all(o.parent==body and o.active_material.node_tree.nodes.get('Condensation') for o in volumes)
    dg=bpy.context.evaluated_depsgraph_get()
    raw=[]
    for f in range(887,1057):
        S.frame_set(f)
        if f==887:
            assert all(o.hide_render for o in [*layers,*volumes,*plumes])
            continue
        assert not any(o.hide_render for o in [*layers,*plumes])
        assert all(o.hide_render==(f>1044) for o in volumes)
        record=dict(frame=f,ends=[],density=[])
        for h,o in zip((-1.,1.),plumes):
            keys=o.data.shape_keys
            a=(f-886)*.5
            t=keys.key_blocks[math.floor(a)].frame
            u=keys.key_blocks[math.ceil(a)].frame
            assert abs(keys.eval_time-(t+u)*.5)<.0004,(f,keys.eval_time,t,u)
            evaluated=o.evaluated_get(dg)
            v=np.empty(2471*3,dtype=np.float32)
            evaluated.data.vertices.foreach_get('co',v)
            v=v.reshape(-1,3)
            assert np.isfinite(v).all()
            # Nine vertices close the first section of the central tube.
            # Its centre must remain on the moving tip, including odd frames.
            first=evaluated.matrix_world@Vector(v[:9].mean(axis=0))
            expected=body.matrix_world@Vector(vtx(h*7.931,.924,1.,.006))
            error=float((first-expected).length)
            last=evaluated.matrix_world@Vector(v[86*9:87*9].mean(axis=0))
            uv=world_to_camera_view(S,S.camera,expected)
            record['ends'].append(dict(gap=error,xyz=list(first),tip_uv=list(uv),trail_span=(first-last).length))
            assert error<.075,(f,h,error)
        for cloud in volumes:
            v=float(cloud.active_material.node_tree.nodes['Condensation'].outputs[0].default_value)
            assert v>-.00001 and (f<1044 or abs(v)<.00001)
            record['density'].append(v)
        raw.append(record)
    assert [v['frame']for v in raw]==list(range(888,1057))
    return dict(strands=8,volumes=len(volumes),surfaces=len(layers),shape_keys=172,
                max_gap=max(k['gap']for rec in raw for k in rec['ends']),frames=raw)

ap=argparse.ArgumentParser()
ap.add_argument('--open',type=Path,required=True)
ap.add_argument('--out',type=Path,required=True)
ap.add_argument('--mix',type=Path,default=Path(__file__).resolve().parents[2]/'qa'/'mix.json')
a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=str(a.open.resolve()),load_ui=False,use_scripts=False)
S=bpy.context.scene
with a.open.open('rb') as f:fingerprint=hashlib.file_digest(f,'sha256').hexdigest()
data=dict(source=a.open.name,sha256=fingerprint,glass=inspect_glass(S,json.loads(a.mix.read_text(encoding='utf8'))['echo']))
print('Light geometry and next empty sweep checked.',flush=True)
if S.get('Halation'):
    data['wet']=inspect_mist(S)
    print('Wake sections checked. Largest centre position error',data['wet']['max_gap'],flush=True)
if S.get('New print'):
    assert S['WAV SHA256']==hashlib.sha256(list(S.sequence_editor.strips)[0].sound.packed_file.data).hexdigest()
    data['wav']=S['WAV SHA256']
with a.out.open('x',encoding='utf8') as out:json.dump(data,out,indent=2,allow_nan=False)
print('OK',a.open.name,sorted(data.keys()),flush=True)
