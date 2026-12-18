"""Continue the passing claws in the curved visor on the reverse angle."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from raccord import *
from reflex import projected
from passage import lightset

def transit(s):
    assert 'Carry' not in s
    s.frame_set(541)
    turn=get('F   /   The reflection')
    assert s.camera==turn
    actor=get('Hunter · lead')
    face=get('Pilot   ·   periorbital study',actor.children_recursive)
    mount=get('Helmet',actor.children_recursive)
    wrists=sorted(group('Reflex  /  studio wrist'),key=lambda o:o.name)
    assert len(wrists)==2
    for stem in ('horn at sunset','glowing edge','antler'):
        nt=mat('Reflex  /  '+stem).node_tree
        slots=[n for n in nt.nodes if n.type=='MATH' and n.operation=='MULTIPLY' and abs(n.location.x-671)<.1]
        assert len(slots)==1
        keys(slots[0].inputs[1],'default_value',[(540,.845),(541,.796),(543,.744),(546,.62),
                 (549,.384),(551,.19),(554,.073),(557,.139)])
    for j,w in enumerate(wrists):
        h=2.*j-1.
        hand=get('Reflex  /  extremity',w.children)
        for f in [539,541,544,547,550,553,557,561]:
            s.frame_set(f)
            k=ease((f-542.-j*5.)/60.)
            x=ease((f-540.)/15.)
            a=h*mix(.408+.075*j,.956-.389*k+.019*j,x)
            u=mix(.211+.134*h,(.457-.387*k) if h<0 else (.629-.526*k),x)
            p,d=projected(turn,mount,a,u)
            _,other=projected(turn,mount,a+.003,u)
            back=-d
            up=back.cross(other-d).normalized()
            q=Matrix((up.cross(back).normalized(),up,back)).transposed().to_quaternion()
            if q.dot(w.rotation_quaternion)<0:q.negate()
            key(w,'location',f,p+d*mix(.881,1.107-.134*k,x))
            key(w,'rotation_quaternion',f,q)
            r=mix(1.415-.201*j,(.631+.556*ease((k-.131)/.869))*1.16,x)
            key(hand,'scale',f,(r,r*1.111,r))
            ang=mix(26.41+h*4.21,15.5+17.381*j-14.711*k,x)
            key(hand,'rotation_euler',f,(R(-4.),R(-5.+7.*k),R(ang+(180. if h>0 else 0.))))
    active('44   OPTICS    |    Passing light')
    targets=lightset('Reverse light',[o for o in actor.children_recursive if not o.name.startswith('Reflex  / ')])
    strip=light('Spill   /   the hand moves on',(-.224,.419,.092),(0,.05,.02),0.,'ff7732',.209,mount,width=.034)
    strip.visible_glossy=False
    strip.light_linking.receiver_collection=targets
    strip.data.volume_factor=0.;strip.data.use_custom_distance=True;strip.data.cutoff_distance=.94
    keys(strip.data,'energy',[(540,0.),(541,.73),(543,.944),(546,.707),(549,.288),(553,.08),(557,.0)])
    keys(strip,'location',[(540,(-.241,.492,.082)),(546,(.063,.508,.128)),(557,(.439,.413,.199))])
    vis2(strip,541,557)
    s['Carry']='A passing reflection at 541, the second gesture remains at 604'
    s.frame_set(1002)
if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('--source',default='Blink.blend')
    arg.add_argument('--write',required=True)
    args=arg.parse_args(sys.argv[sys.argv.index('--')+1:])
    src=(ROOT/args.source).resolve();dst=(ROOT/args.write).resolve()
    if src.parent!=ROOT or dst.parent!=ROOT or dst.suffix!='.blend' or dst.exists():raise FileExistsError(dst)
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    transit(bpy.context.scene)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
    print('SAVED',dst.name,dst.stat().st_size,flush=True)
