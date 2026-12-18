"""Re-open the whole film. Check 32 animated long fingers against the curved face.
One ungual tip and nine pad points per finger, sampled in model space.
Only populated intersections along the local projection are reported.
This does not test arbitrary mesh pairs or cloth motion.
"""
import bpy,sys,json,argparse
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from edit import *
from vespers import body_bvh,contact
args=argparse.ArgumentParser()
args.add_argument('--open',type=Path,default=here.parents[1]/'Nocturne.blend')
args.add_argument('--out',type=Path,default=here.parents[1]/'renders'/'sweep.json')
options=args.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=str(options.open.resolve()),load_ui=False,use_scripts=False)
S=bpy.context.scene;S.frame_set(710)
root=get('MIRAGE ')
skin=body_bvh(root)
def gap(pt):
    z=contact(skin,pt.x,pt.y)
    return round(pt.z-z,5) if z!=None else None
hands=[get('Hand '+str(i),root.children_recursive) for i in range(1,9)]
fixed=[]
for rank,p in enumerate(hands):
    for fil in range(1,5):
        d=get('Finger '+str(fil),p.children)
        fixed.append((f'{rank+1}-{fil}',d,get('Finger  /  curved ungual plate',d.children),get('Finger  /  bending skin',d.children)))
dg=bpy.context.evaluated_depsgraph_get()
records={};old={};last_speed={}
for f in range(605,853):
    S.frame_set(f)
    inv=root.matrix_world.inverted()
    rows={}
    for code,d,nail,pad in fixed:
        transform=inv@d.matrix_world
        ex=nail.evaluated_get(dg).data.vertices;px=pad.evaluated_get(dg).data.vertices
        tip=transform@ex[-1].co
        padgap=[gap(transform@px[k*24+18].co) for k in [30,36,45,52,61,70,79,91,101]]
        near=gap(tip);p0=min([g for g in padgap if g!=None]+[10.])
        velocity=tip-old.get(code,tip)
        rows[code]={'tip':near,'pad':p0 if p0<9 else None,'step':round(velocity.length,6),'accel':round((velocity-last_speed.get(code,velocity)).length,6)}
        old[code]=tip;last_speed[code]=velocity
    records[f]=rows
options.out.parent.mkdir(parents=True,exist_ok=True)
options.out.write_text(json.dumps(records),encoding='utf-8')
assert list(records)==list(range(605,853)) and all(len(v)==32 for v in records.values())
for code in ('tip','pad','step','accel'):
    raw=[(r[code],f,c) for f,v in records.items() for c,r in v.items() if r[code]!=None]
    best=sorted(raw,reverse=code in ('step','accel'))
    print(code,'comparisons',len(raw),'extreme',best[0],flush=True)
    if code in ('tip','pad'):
        assert best[0][0]>=0.,(code,best[:5])
print('OK',len(records),'frames',options.out.name)
