"""Check contact between visible helmet surfaces and the front plane of each headrest.
Local art units. Positive values are in front of the cushion, negative ones are inside.
"""
from edit import *
import json
def contact_rig(S,performer):
    cap=get('Helmet',performer.children_recursive)
    rest=next(o for o in performer.children if o.name.startswith('Headrest') and o.type=='MESH')
    buffer=np.array(rest.bound_box)
    front=buffer[:,1].max()
    bounds=buffer.max(0)
    first=505 if performer.get('costume')=='CN' else 281
    S.frame_set(first)
    dg=bpy.context.evaluated_depsgraph_get()
    pts=[]
    for piece in cap.children:
        if not piece.name.startswith(('Composite shell','Crown band','Raked ear shell','Visor wrap','Crown  /  composite','Comm fairing','Hood','Outer skin  /','Habit  /  brow fillet','Habit  /  contoured earpad','Habit  /  visor stop')):continue
        if piece.type!='MESH' or piece.hide_render:continue
        eval0=piece.evaluated_get(dg)
        matrix=cap.matrix_world.inverted()@eval0.matrix_world
        vs=np.empty((len(eval0.data.vertices),3),dtype='f')
        eval0.data.vertices.foreach_get('co',vs.ravel())
        pts.append(vs@np.array(matrix.to_3x3(),dtype='f').T+np.array(matrix.translation,dtype='f'))
    assert len(pts)>=6,len(pts)
    points=np.vstack(pts)
    def check():
        xform=rest.matrix_world.inverted()@cap.matrix_world
        local=points@np.array(xform.to_3x3(),dtype='f').T+np.array(xform.translation,dtype='f')
        where=(np.abs(local[:,0])<bounds[0])&(np.abs(local[:,2])<bounds[2])
        local=local[where,1]-front
        return {'gap':round(float(np.min(local)),6) if len(local) else None,'inside':int((local<0).sum())}
    return check,len(points)
def survey(S,trace):
    actors=[get('Hunter · lead'),get('Hunter · second'),next(o for o in S.objects if o.get('costume')=='CN')]
    rigs=[contact_rig(S,v) for v in actors]
    steps=set([1,43,84,85,100,156,208,216,217,230,245,261,290,299,300,301,320,355,383,393,420,541,571,586,604,636,653,692,719,780,852,853,892,915,1002,1056])
    if trace:steps.update(range(421,541))
    else:steps.update([421,460,480,490,500,505,513,522,531,540])
    data={}
    for f in sorted(steps):
        S.frame_set(f)
        rec={}
        for name,anc,(fn,total) in zip(('lead','second','inverted'),actors,rigs):
            if name=='inverted' and (f<301 or 641<=f<853):continue
            if name!='inverted' and f>852:continue
            rec[name]=fn()
        data[f]=rec
    return {'vertices':[p[1] for p in rigs],'checks':data}
def report(result):
    print('sample points',result['vertices'],flush=True)
    for which in ('lead','second','inverted'):
        items=[(v[which]['gap'],f,v[which]['inside']) for f,v in result['checks'].items() if which in v and v[which]['gap']!=None]
        print(which,'frames checked',len(items),'overlaps',sum(1 for i in items if i[0]<0),'min gap',min(items),'max gap',max(items))
        if which=='inverted':print('detail',[(i[1],round(i[0],4)) for i in items if i[1] in (301,393,420,421,460,490,505,513,531,540,604,853,915,1002,1056)])
