"""Inspect the animated, evaluated wyvern in a complete Blender scene.
The two membranes must each be one connected surface. Small burn holes may
contain unused grid samples. The six panel joins must all be two-sided.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from raccord import *
from moult import TAG
from collections import defaultdict, Counter

def inspect_web(o):
    mesh=o.data
    c=505;r=39
    assert len(mesh.vertices)==c*r and o['panels']==7
    related=defaultdict(list)
    used=set()
    for f in mesh.polygons:
        assert len(f.vertices)==4
        used.update(f.vertices)
        for edge in f.edge_keys:related[edge].append(f.index)
    links=defaultdict(list)
    for edge,faces in related.items():
        assert 1<=len(faces)<=2
        if len(faces)==2:
            a,b=faces
            links[a].append(b);links[b].append(a)
    unvisited=set(range(len(mesh.polygons)))
    sizes=[]
    while unvisited:
        stack=[unvisited.pop()];n=0
        while stack:
            node=stack.pop();n+=1
            for dest in links[node]:
                if dest in unvisited:
                    unvisited.remove(dest);stack.append(dest)
        sizes.append(n)
    assert len(sizes)==1,(o.name,sizes)
    for col in (72,144,216,288,360,432):
        for j in range(r-1):
            a=col+j*c
            assert len(related[a,a+c])==2,(o.name,a)
    missing=(r-1)*(c-1)-sum(sizes)
    assert 0<missing==o['small tears']<200
    return {'name':o.name,'polygons':sum(sizes),'surfaces':len(sizes),
      'grid_samples':len(mesh.vertices),'occupied_samples':len(used),
      'removed_cells':missing,'connected_seams':6,'interior_edges_at_joins':6*(r-1),
      'side':int(1 if o.parent.location.x>0 else -1)}

def project(camera,matrix,pts):
    world=np.asarray(matrix)
    pts=np.asarray(pts)
    cam=np.asarray(camera.matrix_world.normalized().inverted())@world
    xyz=pts@cam[:3,:3].T+cam[:3,3]
    idx=xyz[:,2]<-camera.data.clip_start
    if not np.any(idx):return np.empty((0,2))
    xy=xyz[idx,:2]/(-xyz[idx,2:])
    mm=camera.data.lens/camera.data.sensor_width
    return (xy*mm-[camera.data.shift_x,camera.data.shift_y])/[1.,.45]+[.5,.5]

def visible_bounds(uv):
    if not len(uv):return None
    return [*map(float,uv.min(0)),*map(float,uv.max(0))]

def run(s):
    s.frame_set(156)
    root=get('Last wyvern')
    children=root.children_recursive
    membranes=group(TAG+'one continuous sail',children)
    old=group('Patagium   ·   tattered',children)
    hinge=get(TAG+'jaw hinge',children)
    low=group(TAG+'lower teeth',hinge.children)
    hinges=group('Wyvern   |   shoulder',root.children)
    assert len(membranes)==len(hinges)==2 and len(old)==14 and len(low)==12
    shells=group(TAG+'mantle scales',children)
    lights=group(TAG+'wound in the clouds',children)
    assert len(lights)==4
    meta={'source':Path(bpy.data.filepath).name,'wings':[inspect_web(o) for o in membranes],
       'scale_polygons':sum(len(o.data.polygons) for o in shells),
       'vessels':sum(len(o.data.splines) for o in group(TAG+'iron veins',children)),
       'lower_teeth':len(low),'motion':[]}
    bars=[]
    for o in membranes:
        others=[k for k in o.parent.children if k.name.startswith(TAG) and k.data and getattr(k.data,'shape_keys',None)]
        assert len(others)>=12 and get(TAG+'scorched silk',others)
        bars.append([k.data.shape_keys.key_blocks['Pressure at the tip'] for k in others])
    for i in (217,261,301,393,505,579,605,716,821,853,1002):
        s.frame_set(i)
        assert all(o.hide_render for o in [*membranes,*low,*old,*lights,*shells])
    for i in (1,39,50,55,57,58,59,60,*range(61,217)):
        s.frame_set(i)
        assert all(o.hide_render for o in old)
        assert all(not o.hide_render for o in [*membranes,*low,*lights,*shells]),i
        deps=bpy.context.evaluated_depsgraph_get()
        pose=[float(x[0].value) for x in bars]
        assert all(max(abs(k.value-n) for k in ks)<1.e-5 for ks,n in zip(bars,pose))
        wing_uv=[];tips=[]
        for o in membranes:
            evaluated=o.evaluated_get(deps)
            m=evaluated.data
            assert len(m.vertices)==19695
            arr=np.empty((len(m.vertices),3),dtype='f')
            m.vertices.foreach_get('co',arr.ravel())
            assert np.isfinite(arr).all()
            wing_uv.append(project(s.camera,evaluated.matrix_world,arr))
            tips.append(project(s.camera,evaluated.matrix_world,arr[504:505]).ravel().tolist())
        # Bounding corners overestimate coverage but are cheap for off-frame checks.
        if i<=65 or i>=212 or i in [83,107,130,156,179,199]:
            bounds=[project(s.camera,o.matrix_world,o.bound_box) for o in children if o.type in {'MESH','CURVE'} and not o.hide_render]
            bound=visible_bounds(np.vstack(bounds))
        else:bound=None
        uv=project(s.camera,root.matrix_world,[(0.,0.,0.)])
        sample={'frame':i,'center':uv.ravel().tolist(),'membrane':visible_bounds(np.vstack(wing_uv)),
           'envelope':bound,'tips':tips,'jaw_radians':float(hinge.rotation_euler.x),'flex':pose,
           'luminance_cue':float(sum(l.data.energy for l in lights))}
        if i in (60,61,156,216):print(sample,flush=True)
        meta['motion'].append(sample)
    poses=np.asarray([a['flex'] for a in meta['motion']])
    assert min(np.ptp(poses,axis=0))>1.6
    assert np.ptp([a['jaw_radians'] for a in meta['motion']])>.31
    assert max(meta['motion'],key=lambda m:m['luminance_cue'])['frame']==156
    return meta

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--open',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.open_mainfile(filepath=str(a.open.resolve()),load_ui=False,use_scripts=False)
    report=run(bpy.context.scene)
    a.out.write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf8')
    print('OK',report['wings'],report['vessels'],'vessels in',len(report['motion']),'poses')
