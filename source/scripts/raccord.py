"""Build the single-scene picture edit from the production negative.

The source camera rigs still drive the rain, lights and reflections. The new
film cameras follow the action in world coordinates including at chapter marks.
Run with Blender from an extracted copy of this project. The input is read-only.
"""
from pathlib import Path
import sys, argparse, math, json
from dataclasses import dataclass,replace
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from edit import *
ROOT=HERE.parents[1]

@dataclass
class Pose:
    o:object
    q:object
    mm:float
    depth:float
    stop:float
    sx:float=0.
    sy:float=0.
    def screen(self,point):
        local=self.q.inverted()@(point-self.o)
        return V((.5-local.x*self.mm/(36*local.z)-self.sx,.5+(-local.y*self.mm/(36*local.z)-self.sy)/.45))
    def lock(self,point,where=(.5,.5),focus=False):
        # Align the ray, rather than interpolating two projected images.
        ray=self.q@V(((where[0]-.5+self.sx)*36/self.mm,((where[1]-.5)*.45+self.sy)*36/self.mm,-1))
        target=point-self.o
        return replace(self,q=ray.rotation_difference(target)@self.q,depth=target.length if focus else self.depth)

def capture(c):
    d=c.data
    assert d.sensor_fit!='VERTICAL' and abs(d.sensor_width-36)<1.e-4,(c.name,d.sensor_width)
    return Pose(c.matrix_world.translation.copy(),c.matrix_world.to_quaternion(),d.lens,d.dof.focus_distance,d.dof.aperture_fstop,d.shift_x,d.shift_y)

def join(a,b,t):
    return Pose(a.o.lerp(b.o,t),a.q.slerp(b.q,t),math.exp(mix(math.log(a.mm),math.log(b.mm),t)),
                mix(a.depth,b.depth,t),mix(a.stop,b.stop,t),mix(a.sx,b.sx,t),mix(a.sy,b.sy,t))

def hermite(knots,x):
    # Scalar C1 cubic through (time,value,slope) points. Use log millimetres
    # for the long zoom for approximately constant apparent approach speed.
    for (a,u,du),(b,v,dv) in zip(knots,knots[1:]):
        if x<=b:
            w=clamp((x-a)/(b-a))
            return mix(u,v,ease(w))+w*(1-w)*(b-a)*((1-w)*du-w*dv)
    return knots[-1][1]

def zoom(values,f):
    return math.exp(hermite([(a,math.log(b),c/b) for a,b,c in values],f))

def record(name,frames):
    d=bpy.data.cameras.new(name)
    d.sensor_width=36.;d.clip_start=.009;d.clip_end=1000.;d.display_size=.35
    d.dof.use_dof=True;d.dof.aperture_blades=11;d.passepartout_alpha=1
    c=obj(name,d);c.rotation_mode='QUATERNION'
    previous=None
    for f,p in sorted(frames.items()):
        q=p.q.copy()
        if previous and previous.dot(q)<0:q.negate()
        previous=q
        key(c,'location',f,p.o);key(c,'rotation_quaternion',f,q)
        key(d,'lens',f,p.mm);key(d.dof,'focus_distance',f,p.depth)
        key(d.dof,'aperture_fstop',f,p.stop);key(d,'shift_x',f,p.sx);key(d,'shift_y',f,p.sy)
    return c

def bind(scene,frame,camera):
    marker=next(m for m in scene.timeline_markers if m.frame==frame and m.camera)
    marker.camera=camera

def first(scene):
    # No cut between paint and canopy. Let the viewer count the last mark
    # as it passes down the frame and the quarry enters above the canopy.
    macro=get('A   /   The ledger');pair=get('01   Last mark')
    scene.frame_set(85);end=capture(pair)
    frames={}
    for f in range(1,88):
        scene.frame_set(f)
        origin=capture(macro)
        if f<43:frames[f]=origin
        elif f>=85:frames[f]=capture(pair)
        else:
            t=ease((f-43)/42.)
            frames[f]=join(origin,end,t)
    c=record('01   /   From enamel to glass',frames)
    bind(scene,1,c)
    # A little clear sky between the wing tips and the glass matters more
    # than a perfect centering of the quarry. Retain the original wing beats
    # and carry the motes with them in the same coordinate space.
    track=[(1,1.82,1.04),(57,1.81,1.01),(70,1.7,1.),(85,.82,.65),
           (112,.1,.3),(134,0.,0.),(176,0.,0.),(194,.6,.18),(208,2.4,.36),(216,3.2,.43)]
    for o in [get('Last wyvern'),*group('Shedding · windblown')]:
        assert o.parent is None and o.delta_location.length<1.e-5,o.name
        keys(o,'delta_location',[(frame,end.q@V((dx,dy,0.))) for frame,dx,dy in track])

def overhead(scene,eyes):
    # Let the flash catch the whole silhouette before following the same
    # gaze past the canopy bow and into the upside-down pilot's eyes.
    wide=get('02   The witness');narrow=get('02B   Tête-à-tête')
    result={}
    for f in range(300,542):
        scene.frame_set(f)
        a,b=capture(wide),capture(narrow)
        if f<=371:result[f]=a;continue
        if f>=490:result[f]=b;continue
        mm=zoom([(371,12.32,.01),(389,13.06,.094),(402,16.99,.54),(421,29.6,.91),
                 (442,54.3,1.55),(458,87.4,2.68),(476,149.3,3.56),(490,189.,2.26)],f)
        t=ease((f-371)/70.)
        aim=eyes.matrix_world@V((0.,.012,.005))
        screen=a.screen(aim).lerp(b.screen(aim),t)
        p=replace(join(a,b,t),mm=mm).lock(aim,screen)
        result[f]=replace(p,depth=mix(a.depth,b.depth,ease((f-371)/41.)))
    c=record('02   /   A line of sight',result)
    bind(scene,301,c);bind(scene,421,c)

def center(o):
    return o.matrix_world@(sum([V(k)for k in o.bound_box],V((0.,0.,0.)))*.125)

def unfurl(scene):
    # The mirrored black face comes first, followed by the hands and only
    # then the full wingspan. The pilot's helmet re-enters in the same corner.
    wide=get('02   The witness');detail=get('H   /   The vow')
    oval=get('Vigil   /   black oval')
    scene.frame_set(716)
    anchor_frame=capture(detail)
    framepos=anchor_frame.screen(center(oval))
    print('OVAL',list(framepos),list(center(oval)),flush=True)
    frames={}
    for f in range(604,854):
        scene.frame_set(f)
        close,far=capture(detail),capture(wide)
        pupil=center(oval)
        if f<=716:
            t=ease((f-606)/110.)
            # Move relative to the mask. Its own breathing and its change of
            # attitude are performed by the articulated body below this rig.
            mm=zoom([(604,131.,-.69),(626,103.,-1.28),(656,71.5,-.772),(685,53.5,-.421),(706,46.4,-.214),(716,anchor_frame.mm,-.101)],f)
            loc=close.o+V((.317*(1.-t),-.15*(1.-t),.031*(1.-t)))
            roll=R(-9.4*(1-t))
            q=close.q@Euler((0.,0.,roll)).to_quaternion()
            tar=V((.115,.621)).lerp(framepos,t)
            tar.x+=.25*math.exp(-((f-646.)/24.)**2)*(1.-ease((f-673)/43.))
            p=replace(close,mm=mm,o=loc,q=q,stop=mix(7.4,close.stop,t))
            p=p.lock(pupil,tar)
            focus=mix(9.15,(pupil-loc).length-.33,ease((f-605)/34.))
            frames[f]=replace(p,depth=mix(focus,close.depth,ease((f-627)/75.)))
        elif f<780:
            k=ease((f-716)/64.)
            # Drift out of the closeup by following the forearms. Hold the
            # original framing and lighting unaltered for the wide reveal.
            mm=zoom([(716,anchor_frame.mm,-.101),(725,42.7,-.444),(744,25.71,-.919),
                     (763,15.42,-.266),(780,13.067,-.047)],f)
            pos=framepos.lerp(far.screen(pupil),k)
            p=replace(join(close,far,k),mm=mix(mm,far.mm,ease((f-766)/14.)))
            frames[f]=p.lock(pupil,pos)
        else:frames[f]=far
    camera=record('03   /   From pupil to wing',frames)
    for f in (605,685,745):bind(scene,f,camera)

def near_face(scene,face):
    # A reverse angle in the original cockpit cuts across the axis between
    # the creature and the exterior camera. Keep the last look inside the
    # helmet while amber gives way to the white flash in the cornea.
    result={}
    for f in range(818,855):
        scene.frame_set(f)
        k=ease((f-818.)/35.)
        target=face.matrix_world@V((.0457+.005*k,.009,.0056))
        start=face.matrix_world@V((.234-.135*k,.795-.046*k,-.171+.078*k))
        up=face.matrix_world.to_quaternion()@V((0,0,1))
        front=(target-start).normalized()
        across=front.cross(up).normalized()
        q=Matrix((across,across.cross(front),-front)).transposed().to_quaternion()
        q=q@Euler((0.,0.,R(8.6-5.4*k))).to_quaternion()
        # The bright point on the curved glass takes up the position of
        # the sun behind the cloud. End the push only after the eye closes.
        gust=ease((f-840.)/12.)
        p=Pose(start,q,141.+71.*k+52.*gust,(target-start).length-.006,10.6)
        result[f]=p.lock(target,(.493+.026*k+.181*gust,.51-.031*k+.134*gust))
    c=record('04   /   The last blink',result)
    scene.timeline_markers.new('IX b   /   The last blink',frame=821).camera=c
    scene.timeline_markers.new('The cold reflected in the eye',frame=842)

def pass_by(scene):
    # The original camera zoomed out while chasing the model at the end,
    # which kept the aircraft the same size and brought its nose back in.
    # Let it overtake the dolly. Preserve the sky's horizon and the roll.
    current=get('03   Cloudbreak')
    frames={}
    for f in range(852,1058):
        scene.frame_set(f)
        p=capture(current)
        if f>1003:
            # Start the move slowly, with no speed break at the handoff.
            x=clamp((f-1026.)/30.)
            k=x*x*(1.15-.15*x)
            o=p.o+V((3.88*k,-29.*k,2.86*k))
            q=p.q@Euler((R(1.7*k),R(-11.*k),R(1.7*k))).to_quaternion()
            d=hermite([(1003,p.depth,0.),(1035,16.76,-.435),(1045,10.24,-.31),(1049,9.37,.19),
                       (1053,17.43,3.87),(1057,59.,4.98)],f)
            d=mix(p.depth,d,ease((f-1003)/21.))
            p=replace(p,o=o,q=q,depth=d,mm=p.mm+2.26*k)
        frames[f]=p
    c=record('05   /   The pass',frames)
    c.data.dof.aperture_blades=current.data.dof.aperture_blades
    bind(scene,853,c)

def acting(scene,face,mount):
    # Extend existing lid and cheek controls only in the reverse angle.
    scene.frame_set(813)
    close=[(818,.137),(821,.106),(828,.024),(836,.0),(841,.14),(842,.4),(843,.78),(844,.979),(845,1.),(847,.983),(848,.966),(852,.87)]
    tension=[(818,.51),(821,.68),(831,1.),(839,.931),(844,.03),(852,.0)]
    seal=[(818,0.),(840,.015),(842,.23),(844,.864),(845,1.),(847,.983),(852,.63)]
    for ob in face.children_recursive:
        if ob.type in ('CURVE','MESH') and ob.data.shape_keys is not None:
            for sk in ob.data.shape_keys.key_blocks:
                course=None
                if sk.name in ('Lids · compression','Closing'):course=close
                elif sk.name in ('Tension · levator','Catch'):course=tension
                elif sk.name=='Tarsal closure':course=seal
                elif sk.name=='Surprise · brow':course=[(818,.44),(825,.54),(835,.962),(843,.88),(851,.49)]
                if course:
                    keys(sk,'value',[(811,sk.value)]+course)
        if ob.name.startswith('Performance  /  visual axis'):
            h=1. if ob.location.x>.0 else -1.
            keys(ob,'rotation_euler',[(811,ob.rotation_euler.copy())]+[(f,(R(el),0.,R(az+h*1.36))) for f,el,az in
                [(821,7.44,1.4),(825,7.21,1.8),(827,11.9,-3.1),(830,10.7,-2.5),(837,10.3,-2.52),(839,8.4,.36),(845,8.3,.37),(851,2.,.42)]])
    lamp=get('Pilot   ·   reflected lightning',face.children)
    keys(lamp.data,'energy',[(816,0.),(820,0.),(821,.153),(828,.117),(834,.185),(842,.14),(845,.941),(847,.331),(849,.84),(851,.628),(852,.794),(853,0.)])
    keys(lamp.data,'color',[(813,col('ff9356')[:3]),(821,col('ffaf70')[:3]),(834,col('ffcc96')[:3]),(842,col('9bceff')[:3]),(852,col('e7f3ff')[:3])])
    for i,light0 in enumerate(group('Portrait   /   reflected strip',face.children)):
        strength=(.037,.039,.0055)[i]
        keys(light0.data,'energy',[(f,strength*v) for f,v in [(820,.0),(821,.914),(829,1.17),(838,.453),(845,3.93),(847,2.02),(850,4.1),(852,3.7),(853,0.)]])
    for i,light0 in enumerate(group('Cornea  /  tiny moving strip',face.children)):
        cold=i%2==0
        keys(light0.data,'energy',[(f,(.0051 if cold else .00294)*v)for f,v in [(820,0.),(821,.91),(829,1.1),(837,.85),(844,2.68),(846,4.43),(852,2.),(853,0.)]])
    # Reflection and transmission are separate layers of the visor shader.
    lens=mat('Noctilucent   /   green to amber')
    nt=lens.node_tree
    transmissive=nt.nodes['Mix Shader'].inputs[0]
    glow=nt.nodes['Emission'].inputs[1]
    tint=nt.nodes['Mix (Legacy)'].inputs[2]
    keys(transmissive,'default_value',[(291,.632),(296,.529),(300,.426),(301,.077),(540,.293),(541,.478),(547,.554),(553,.66),
         (578,.676),(584,.67),(594,.605),(599,.575),(604,.504),(605,.177),(610,.086),
         (818,.02),(820,.02),(821,.542),(828,.697),(837,.741),(842,.743),(845,.764),(847,.67),(850,.21),(852,.051),(853,.02)])
    keys(glow,'default_value',[(296,.064),(299,.068),(300,.112),(541,.059),(551,.071),(579,.077),(592,.087),(602,.104),(604,.112),(607,.174),
          (818,.007),(821,.072),(832,.042),(841,.04),(844,.03),(845,.09),(846,.19),(847,.087),(848,.19),(849,.524),(850,1.22),(851,1.88),(852,2.38),(853,.007)])
    keys(tint,'default_value',[(818,col('b7defb')),(821,col('ff9552')),(832,col('ffb076')),(842,col('c1e3ff')),(851,col('edf6ff'))])
    for j,o in enumerate(group('Reflex  /  extremity')):
        for fc in curves(o):
            if fc.data_path=='scale':
                for pt in fc.keyframe_points:
                    for v in [pt.co,pt.handle_left,pt.handle_right]:v.y*=1.16
                fc.update()
    for name,strength in [('Reflex  /  glowing edge',13.2),('Reflex  /  antler',5.39)]:
        m=mat(name)
        m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=strength
    # One thick drop on the canopy crossed the exact join of the reflected
    # fingers from 596 to 604. Keep its path but reduce its bead radius.
    film=get('Water   ·   moving rivulets').data
    start=(72092//60)*70
    assert all(start<=v<start+70 for i in (72092,72066) for v in film.polygons[i].vertices)
    for key0 in film.shape_keys.key_blocks:
        if key0.name not in ('Advection 065','Advection 073','Advection 081'):continue
        pivot=sum((key0.data[v].co.copy() for v in range(start+20,start+30)),V((0.,0.,0.)))*.1
        for v in range(start,start+70):
            point=key0.data[v]
            point.co=pivot.lerp(point.co,.105)
    # Continue the actual reflected motion after the last open look. The
    # two extremities come together in the glass before we see the hands.
    import reflex
    turn=get('F   /   The reflection')
    keys(turn.data.dof,'aperture_fstop',[(540,11.8),(578,11.8),(592,15.7),(604,20.5)])
    wrists=sorted(group('Reflex  /  studio wrist'),key=lambda o:o.name)
    assert len(wrists)==2
    for j,(w,h) in enumerate(zip(wrists,(-1.,1.))):
        for f in (570,576,582,589,596,602,607):
            scene.frame_set(f)
            k=ease((f-542.-j*5.)/60.)
            a=h*(.956-.389*k+.019*j-.208*ease((f-574.)/30.))
            u=(.457-.387*k) if h<0 else (.629-.526*k)
            pt,ray=reflex.projected(turn,mount,a,u)
            _,other=reflex.projected(turn,mount,a+.003,u)
            back=-ray
            up=back.cross(other-ray).normalized()
            newq=Matrix((up.cross(back).normalized(),up,back)).transposed().to_quaternion()
            if newq.dot(w.rotation_quaternion)<0.:newq.negate()
            key(w,'location',f,pt+ray*(1.107-.134*k))
            key(w,'rotation_quaternion',f,newq)

def build(scene):
    active('38   PHOTOGRAPHY    |    Continuity')
    face=get('Pilot   ·   periorbital study',get('Hunter · lead').children_recursive)
    mount=get('Helmet',get('Hunter · lead').children_recursive)
    visitor=get('Pilot   ·   periorbital study',next(o for o in scene.objects if o.get('costume')=='CN').children_recursive)
    first(scene)
    overhead(scene,visitor)
    unfurl(scene)
    near_face(scene,face)
    pass_by(scene)
    acting(scene,face,mount)
    track=ROOT/'sound'/'Last_blink.wav'
    if not track.is_file():raise FileNotFoundError(track)
    seq=scene.sequence_editor
    tracks=list(seq.strips)
    if len(tracks)!=1 or tracks[0].type!='SOUND':raise RuntimeError('Expected one original mix')
    for sound in tracks:seq.strips.remove(sound)
    for old in list(bpy.data.sounds):
        if old.users==0 and Path(old.filepath).name=='Nocturne_source.wav':bpy.data.sounds.remove(old)
    clip=seq.strips.new_sound('NOCTURNE   /   The last blink',str(track),channel=1,frame_start=1)
    clip.sound.pack()
    clip.sound.filepath='//sound/Last_blink.wav'
    assert clip.duration==1056 and clip.sound.packed_file.size==track.stat().st_size
    scene.frame_set(1002)
    scene['Shot notes']='  |  '.join(f'{m.frame} {m.name}'for m in sorted((m for m in scene.timeline_markers if m.camera), key=lambda x:x.frame))
    scene['Picture edit']='Continuous lens paths and reverse shot'
    scene.name='NOCTURNE   /   The last blink'

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--source',default='Nocturne.blend')
    cli.add_argument('--write',default='Raccord.blend')
    args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    src=(ROOT/args.source).resolve();dst=(ROOT/args.write).resolve()
    if dst.parent!=ROOT or dst.suffix!='.blend' or dst.exists():raise FileExistsError(dst)
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    build(scene)
    scene.render.use_sequencer=False
    scene.render.use_persistent_data=False
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
    print('SAVED',dst.name,dst.stat().st_size,flush=True)
if __name__=='__main__':main()
