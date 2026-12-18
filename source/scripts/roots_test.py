"""Measure the distance from animated brow roots to the evaluated face.
In Blender's background process pass -- --open <scene.blend> --out report.json
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from raccord import *
from mathutils.bvhtree import BVHTree

def measure(scene):
    head=get('Pilot   ·   periorbital study',get('Hunter · lead').children_recursive)
    socket=get('Inner   /   cheek and tear line',head.children_recursive)
    skin=get('Performance  /  epidermis',socket.children)
    old=group('Performance  /  eyebrow',socket.children)
    active=group('Limen   /   anchored filaments',socket.children)
    wet=group('Limen   /   liquid rim',socket.children)
    sclera=group('Limen   /   surface capillaries',socket.children_recursive)
    assert len(active)==4 and len(wet)==2 and len(sclera)==2 and len(old)==2
    slots=[len(o.data.splines) for o in active]
    count=sum(slots)
    assert count>=2100
    result={'source':Path(bpy.data.filepath).name,'roots':count,'sets':slots,
            'vessels':sum(len(o.data.splines) for o in sclera),
            'tiny_glints':sum(len(o.data.splines) for o in wet),'samples':[],
            'units':'local units on the evaluated face, positive distance means above the surface'}
    bands=[(821,852)] if '217 to 300' not in scene['Groom'] else [(217,300),(541,604),(821,852)]
    result['intervals']=bands
    for f in (1,216,301,505,540,605,820,853,1002):
        scene.frame_set(f)
        assert all(o.hide_render for o in active+wet+sclera),f
    jobs=[]
    for i,o in enumerate(active):
        idx=0;indices=[]
        for s in o.data.splines:
            indices.append(idx)
            idx+=len(s.points)
        assert idx==len(o.data.shape_keys.key_blocks[0].data)
        jobs.append((o,idx,np.asarray(indices,'i')))
    for f in [i for a,b in bands for i in range(a,b+1)]:
        scene.frame_set(f)
        assert all(not o.hide_render for o in active+wet+sclera),f
        assert all(o.hide_render for o in old),f
        graph=bpy.context.evaluated_depsgraph_get()
        model=BVHTree.FromObject(skin,graph)
        distances=[];cross=[];tracks=[]
        for ob,n,starts in jobs:
            # Ring centers on the actual evaluated bevel geometry include
            # all shape keys, avoiding any assumption about curve RNA caching.
            o=ob.evaluated_get(graph)
            m=o.to_mesh()
            try:
                size=len(m.vertices)
                assert size%n==0 and 4<=size//n<=12,(f,n,size)
                ring=size//n
                coords=np.zeros((size,3),'f')
                m.vertices.foreach_get('co',coords.ravel())
                c=coords.reshape(n,ring,3)
                samples=c[starts].mean(axis=1)
                radii=np.linalg.norm(c[starts]-samples[:,None,:],axis=2).max(axis=1)
                cross.append(float(radii.max()))
                assert np.max(radii)<.00015, (f,ob.name,radii.max())
                tracks.append(samples.copy())
                toskin=skin.matrix_world.inverted()@ob.matrix_world
                for p in samples:
                    point=toskin@V(p)
                    q,norm,tri,dist=model.find_nearest(point)
                    assert q is not None
                    if norm.y<0:norm=-norm
                    distances.append((point-q).dot(norm))
            finally:o.to_mesh_clear()
        cloud=np.concatenate(tracks,axis=0)
        if f in (a for a,_ in bands):previous=cloud
        shift=cloud-previous
        previous=cloud
        vertical_peak=float(np.max(np.abs(shift[:,2])))
        assert vertical_peak<.00196,(f,vertical_peak)
        if f==835:neutral=cloud
        if f>835:
            shift=cloud-neutral
            assert np.max(np.abs(shift[:,2]))<.004,(f,shift[:,2].min(),shift[:,2].max())
        q=np.asarray(distances)
        assert q.size==count
        stats={'frame':f,'root_count':int(q.size),'min':float(q.min()),'median':float(np.median(q)),'max':float(q.max()),
               'p99':float(np.percentile(q,99)),'r':max(cross),'outside_0002':int((q>.0002).sum())}
        stats['vertical_step']=vertical_peak
        if f>835:stats['maximum_vertical_change']=float(np.max(np.abs(shift[:,2])))
        if f in {821,830,835,841,844,852}:print(stats,flush=True)
        result['samples'].append(stats)
    result['max_gap']=max(x['max'] for x in result['samples'])
    result['above_threshold']=sum(x['outside_0002'] for x in result['samples'])
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--open',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.open_mainfile(filepath=str(a.open.resolve()),load_ui=False,use_scripts=False)
    report=measure(bpy.context.scene)
    a.out.write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf8')
    assert report['above_threshold']==0 and report['max_gap']<.0002,report['max_gap']
    assert all(t['r']<.00015 for t in report['samples'])
    print('OK',report['roots'],'roots in',len(report['samples']),'frames, maximum',report['max_gap'])