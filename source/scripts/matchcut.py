"""Use a pair of actual catchlights in the carapace as the reverse of the pilot's gaze."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from raccord import *

def pair_on_surface(s):
    s.frame_set(604)
    view=capture(s.camera)
    irises=group('Performance  /  Iris',get('Hunter · lead').children_recursive)
    eye_pair=sorted([view.screen(center(o)) for o in irises],key=lambda v:v.x)
    assert len(eye_pair)==2
    middle=(eye_pair[0]+eye_pair[1])*.5
    s.frame_set(605)
    shell=get('MIRAGE ')
    dots=sorted(group('Catchlight',shell.children_recursive),key=lambda o:o.name)
    assert len(dots)==6
    names=[dots[i] for i in (3,0)]
    camera=s.camera
    assert camera.name.startswith('03   /   From pupil')
    # Read the original path in one pass, then edit the existing camera.
    samples={}
    for f in range(604,686):
        s.frame_set(f)
        samples[f]=(capture(camera),[center(o) for o in names])
    def plane(v):
        return V((v.x,v.y*.45))
    first,spot=samples[605]
    desired=plane(eye_pair[1]-eye_pair[0])
    actual=plane(first.screen(spot[1])-first.screen(spot[0]))
    roll=math.atan2(actual.y,actual.x)-math.atan2(desired.y,desired.x)
    first_mm=first.mm*desired.length/actual.length
    print('Alignment angle and lens',math.degrees(roll),first_mm,flush=True)
    for f,(old,twin) in samples.items():
        if f>=684:continue
        target=(twin[0]+twin[1])*.5
        t=ease((f-605)/79.)
        fade=ease((f-655.)/29.)
        k=ease((f-627.)/57.)
        mm=zoom([(604,first_mm+1.414,-1.224),(615,208.,-4.1),(634,127.,-3.68),
                 (652,81.,-1.183),(668,64.2,-.63),(684,53.94,-.43)],f)
        q=old.q@Euler((0.,0.,roll*(1.-t))).to_quaternion()
        p=replace(old,q=q,mm=mix(mm,old.mm,fade))
        dest=middle.lerp(old.screen(target),k)
        p=p.lock(target,dest)
        # The two optical highlights are on the surface of the dark vents.
        focus=-(p.q.inverted()@(target-p.o)).z
        p.depth=mix(focus,old.depth,ease((f-628.)/49.))
        p.stop=mix(11.8,old.stop,ease((f-608.)/60.))
        if p.q.dot(old.q)<0:p.q.negate()
        if f==605:
            error=[(p.screen(pt)-uv).length for pt,uv in zip(twin,eye_pair)]
            print('Eye offset',error,flush=True)
            assert max(error)<.01
        key(camera,'rotation_quaternion',f,p.q)
        key(camera.data,'lens',f,p.mm)
        key(camera.data.dof,'focus_distance',f,p.depth)
        key(camera.data.dof,'aperture_fstop',f,p.stop)
    s['Catchlight match']='604 - 605'
    s.timeline_markers.new('The same eyes',frame=605)
    s.frame_set(1002)

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--write',default='Nocturne_Online.blend')
    args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    dest=(ROOT/args.write).resolve()
    if dest.parent!=ROOT or dest.suffix!='.blend' or dest.exists():raise FileExistsError(dest)
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Nocturne_Final.blend'),load_ui=False,use_scripts=False)
    pair_on_surface(bpy.context.scene)
    import reliquary
    reliquary.reveal(bpy.context.scene)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    print('SAVED',dest.name,dest.stat().st_size,flush=True)
if __name__=='__main__':main()
