"""Offline tests on the opened production scene. Report is written next to the audit log.
A saved file's startup camera, pose, real mesh counts and packed sources are inspected.
"""
from edit import *
from collections import Counter
import hashlib,json,os
from bpy_extras.object_utils import world_to_camera_view
def filehash(p):
    with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def present(o):return not o.hide_render and o.visible_camera
def initial(S):
    c=S.cycles;r=S.render
    report=dict(name=S.name,version=bpy.app.version_string,objects=len(S.objects),meshes=len(bpy.data.meshes),
                materials=len(bpy.data.materials),cameras=len(bpy.data.cameras),start=S.frame_start,end=S.frame_end,fps=r.fps,
                device=c.device,size=[r.resolution_x,r.resolution_y],percent=r.resolution_percentage,
                samples=c.samples,adaptive=c.use_adaptive_sampling,threshold=c.adaptive_threshold,min_samples=c.adaptive_min_samples,
                bounce=c.max_bounces,volume=c.volume_bounces,step=c.volume_step_rate,max_steps=c.volume_max_steps,
                denoise=c.denoiser,prefilter=c.denoising_prefilter,filter=c.pixel_filter_type,blur=r.use_motion_blur,shutter=r.motion_blur_shutter,
                colour_view=S.view_settings.view_transform,look=S.view_settings.look,depth=r.image_settings.color_depth,region=r.use_border)
    assert r.fps==24 and S.frame_start==1 and S.frame_end==1056 and r.fps_base==1
    assert not S.render.use_sequencer and not r.use_border
    edited=bool(S.get('Picture edit'))
    assert len(bpy.data.cameras)==(13 if edited else 8) and not bpy.data.libraries
    strips=[o for o in S.sequence_editor.strips] if S.sequence_editor else []
    assert len(strips)==1 and strips[0].type=='SOUND'
    clip=strips[0]
    assert clip.duration==N and clip.sound.packed_file
    assert clip.frame_final_start==1 and clip.frame_final_end==1057
    expected='//sound/Last_blink.wav' if edited else '//sound/Nocturne_source.wav'
    if S.get('Print mix'):
        mix=S['Print mix']
        assert edited and mix in {'Nocturne.wav','Nocturne_Reprise.wav'}
        if S.get('New print'):assert mix=='Nocturne_Reprise.wav'
        expected='//sound/'+mix
    assert clip.sound.filepath.replace(chr(92),'/')==expected
    disk=Path(bpy.path.abspath(clip.sound.filepath))
    sound=hashlib.sha256(clip.sound.packed_file.data).hexdigest()
    assert disk.stat().st_size==clip.sound.packed_file.size and filehash(disk)==sound
    report['audio']=dict(path=clip.sound.filepath,frames=int(clip.duration),sha256=sound,bytes=clip.sound.packed_file.size)
    im=[i for i in bpy.data.images if i.source=='FILE' and i.users]
    report['packed']=[i.name for i in im if i.packed_file]
    assert len(im)==len(report['packed']) and len(im)>=19,report['packed']
    report['vdb']=sorted({v.filepath.replace(chr(92),'/') for v in bpy.data.volumes if v.users})
    assert len(report['vdb'])==7
    for v in report['vdb']:
        assert v.startswith('//weather/') and Path(bpy.path.abspath(v)).is_file(),v
    costumes={}
    for leader in S.objects:
        if 'costume' not in leader:continue
        v=leader['costume']
        badges=[ob.name.split(' • ')[-1].split('.')[0] for ob in leader.children_recursive if ' • helmet • ' in ob.name]
        assert all(ob.name.startswith(v+' •') for ob in leader.children_recursive if ' • helmet • ' in ob.name)
        tally=Counter(badges)
        if v=='FR':
            assert tally==Counter({'edge':2,'blue':2,'white':2,'rouge':2}),tally
            assert leader.name.startswith('Hunter')
        else:
            assert tally==Counter({'edge':2,'red':2,'gold':10}),tally
            assert leader.name.startswith('Witness')
        costumes[leader.name]={'code':v,'patches':tally}
    assert len(costumes)==3
    assert Counter(c['code'] for c in costumes.values())==Counter({'CN':1,'FR':2})
    assert Counter(o.name.split(' • ')[-1].split('.')[0] for o in S.objects if o.name.startswith('CN • cockpit sill • '))==Counter({'red':2,'gold':10})
    assert not any('FR • cockpit sill' in o.name for o in S.objects)
    report['costumes']=costumes
    assert len(group('Votive arm '))==8
    assert len([o for o in S.objects if o.type=='EMPTY' and o.name.startswith('Hand ')])==8
    assert len(group('Finger  /  curved ungual plate'))==40
    report['marks']=sorted({o.name[:2] for o in S.objects if o.name[0:2].isdigit() and 'Wyvern  /  struck die' in o.name})
    assert len(report['marks'])==6,report['marks']
    report['water_controls']=len(get('Water   ·   moving rivulets').data.shape_keys.key_blocks)
    assert report['water_controls']>=12
    for name,count in [('Performance  /  Cornea',4),('Performance  /  Iris',4),('Performance  /  epidermis',2),
                       ('Performance  /  eyebrow',4),('Breath  /  folded rubber',3),('Tensioner  /  tightly laid weft',4)]:
        assert len(group(name))==count,(name,len(group(name)),count)
    if group('Habit  /  canvas'):
        def dress_count(name,total):
            assert len(group(name))==total,(name,len(group(name)))
        dress_count('Habit  /  canvas',2)
        dress_count('Habit  /  brow fillet',2)
        dress_count('Habit  /  visor stop',4)
        dress_count('Habit  /  contoured earpad',4)
        dress_count('Habit  /  dart',4)
        dress_count('Tear   /   rounded rim',4)
        dress_count('Tear   /   caruncle',4)
        report['costume_finish']={'visors':2,'rim_closeouts':4,'lacrimal_margins':4,'darted_sleeves':4}
    if group('Gesture · '):
        tendons=group('Gesture · ')
        assert len(tendons)==32
        assert all(o.type=='LATTICE' and o.data.shape_keys and len(o.data.shape_keys.key_blocks)==3 for o in tendons)
        assert len(group('Ray   /   moving air'))==2
        assert len(group('Vigil   /   black oval'))==1
        report['phalange_controls']=len(tendons)
        report['wing_controls']=2
    if group('Dawn   /   clinging spray'):
        assert len(group('Dawn   /   clinging spray'))==3 and len(group('Dawn   /   membrane of vapour'))==4
        assert len([o for o in group('Wake') if o.type=='CURVE'])==6
        report['spray_fields']=3
    report['closures']=sum(int('Tarsal closure' in k.key_blocks) for k in bpy.data.shape_keys)
    assert report['closures']==9,report['closures']
    return report
def census(S,root,frame):
    S.frame_set(frame)
    layer=bpy.context.evaluated_depsgraph_get()
    if root=='Helmet':subject=get('Helmet',get('Hunter · lead').children_recursive)
    elif root=='Witness':subject=next(o for o in S.objects if o.get('costume')=='CN')
    else:subject=get(root)
    search=subject.children_recursive
    count=Counter()
    families={}
    for ob in search:
        if not present(ob) or ob.type not in {'MESH','CURVE'}:continue
        if ob.hide_viewport:continue
        e=ob.evaluated_get(layer)
        if e.type=='MESH' and not e.modifiers:
            mesh=e.data;temporary=False
        else:mesh=e.to_mesh();temporary=True
        if mesh is None:continue
        tri=len(mesh.loops)-2*len(mesh.polygons)
        count['objects']+=1
        count['vertices']+=len(mesh.vertices)
        count['triangles']+=tri
        if ob.type=='CURVE':count['curve_parts']+=1
        if ob.name.startswith(('Performance  /','Breath  /  folded','Laminate  /','Press  /  rolled','Visor wrap','Acting  /','Tensioner  /','Finger  /  bending')):
            tag=ob.name.split('.')[0]
            families[tag]=families.get(tag,0)+tri
        if temporary:e.to_mesh_clear()
    return dict(group=root,frame=frame,viewport_evaluation=count,detail_triangles=families)
def audit(S,info,args):
    report=initial(S)
    info('audit','packed',len(report['packed']),'vdb',len(report['vdb']),'audio',report['audio']['frames'],'objects',report['objects'])
    cmarks=sorted([(m.frame,m.camera.name) for m in S.timeline_markers if m.camera])
    edited=bool(S.get('Picture edit'))
    assert [f for f,c in cmarks]==sorted([f for f,k in CUELIST]+([821] if edited else []))
    if edited:
        cm=dict(cmarks)
        assert cm[301]==cm[421] and cm[605]==cm[685]==cm[745]
        assert cm[821].startswith('04   /   The last blink')
        assert len(set(cm.values()))==8,cm
    report['cuts']=cmarks
    main=get('VESPER');normal=get('Vesper     ·     Sculpted continuous skin');vision=get('MIRAGE')
    actor=next(o for o in S.objects if o.get('costume')=='CN');voyager=get('Hunter · lead')
    msk=get('Blind, bivalve mask')
    assert vision.parent==main and actor in main.children_recursive
    hand=get('Touch  /  Palm',get('Vigil   /   glass and chitin').children_recursive)
    face=get('Performance  /  epidermis',actor.children_recursive)
    eye1=get('Pilot   ·   periorbital study',voyager.children_recursive)
    eye2=get('Pilot   ·   periorbital study',actor.children_recursive)
    core=get('Airframe')
    assert core.parent==main
    report['geometry']=[census(S,label,f) for f,label in [(261,'Helmet'),(261,'Hunter · lead'),(512,'Witness'),(531,'Vigil   /   glass and chitin'),(719,'MIRAGE')]]
    info('census',[(m['group'],m['viewport_evaluation']['vertices']) for m in report['geometry']])
    raw=[];maxstep=(0.,0);lensjump=(0.,0)
    if edited:
        joined={};pupil=get('Vigil   /   black oval')
        near_eye=max(group('Performance  /  Iris',eye1.children_recursive),key=lambda i:i.parent.location.x)
        eyelids=get('Performance  /  epidermis',eye1.children_recursive).data.shape_keys.key_blocks
        from raccord import center
    matched=bool(S.get('Catchlight match'))
    if matched:
        assert edited and S.get('Occlusion study')
        human=group('Performance  /  Iris',eye1.children_recursive)
        rings=sorted(group('Prism   /   radial crypts',vision.children_recursive),key=lambda i:i.name)
        assert len(rings)==6 and len(human)==2
        assert len(group('Prism   /   anterior chamber',vision.children_recursive))==6
        primary=[o for o in rings if len(o.data.vertices)>6000]
        assert len(primary)==2 and all('Pinpoint' in o.data.shape_keys.key_blocks for o in rings)
        report['geometry'].append(census(S,'MIRAGE',605))
        report['objective_match']=dict(pupils=len(rings),primary=len(primary),oval_enters=None)
    closeup=bool(S.get('Opposite visor'))
    if closeup:
        assert matched
        visitor_eyes=group('Performance  /  Cornea',eye2.children_recursive)
        assert len(visitor_eyes)==2
        assert all(o.active_material.name.startswith('Optical   /   moving horizon ') for o in visitor_eyes)
        report['look']={'frames':0}
    carry=bool(S.get('Carry'))
    if carry:
        strip=get('Spill   /   the hand moves on')
        edge=mat('Reflex  /  glowing edge').node_tree
        multiplier=next(n for n in edge.nodes if n.type=='MATH' and n.operation=='MULTIPLY' and abs(n.location.x-671)<.1)
        wrists=group('Reflex  /  studio wrist')
        assert len(wrists)==2
        report['reverse']={}
    contacts={}
    if group('Pad   /   belt around roller'):
        import clearance
        assert len(group('Pad   /   belt around roller'))==6
        assert len(group('Touch   /   folded capsule'))==8
        report['cushions']={}
        for nm,act in [('front',voyager),('rear',get('Hunter · second')),('guest',actor)]:
            contacts[nm],count=clearance.contact_rig(S,act)
            report['cushions'][nm]=dict(sample_vertices=count,min_gap=2.,closest=None,frames=0,inside_points=0)
    maxstep3d=(0.,0);maxscale=(0.,0)
    prev=None;segments=Counter()
    # Check the scene's natural active camera at every frame. No camera is set here.
    for f in range(1,1057):
        S.frame_set(f)
        if carry:
            assert (not strip.hide_render)==(541<=f<=557)
            if 541<=f<=604:
                fade=float(multiplier.inputs[1].default_value)
                watt=float(strip.data.energy)
                if f==541:assert .73<fade<.87 and .71<watt<.76
                if f==554:assert fade<.1 and watt<.11
                if f==604:assert fade>.9 and watt<1.e-5
                report['reverse'][f]=dict(fade=fade,light=watt,wrists=[o.location[:] for o in wrists])
        for nm,fn in contacts.items():
            if nm=='guest' and (f<301 or 641<=f<853):continue
            if nm!='guest' and f>852:continue
            pack=fn()
            cf=report['cushions'][nm];cf['frames']+=1
            cf['inside_points']+=pack['inside']
            if pack['gap']!=None and pack['gap']<cf['min_gap']:cf['min_gap']=pack['gap'];cf['closest']=f
        if contacts and f in (1,217,300,301,393,421,505,531,540,541,604,641,716,795,852,853,1002,1056):
            for a0 in group('Pad   /   belt around roller'):
                goal=present(next(o for o in a0.parent.children if o.name.startswith('Headrest') and o.type=='MESH'))
                assert goal==present(a0),(f,a0.name,goal)
        cam=S.camera;assert cam is not None
        expected=cmarks[bisect.bisect_right([fr for fr,camname in cmarks],f)-1][1]
        assert cam.name==expected,(f,cam.name,expected)
        segments[cam.name]+=1
        q=cam.matrix_world.to_quaternion()
        fl=float(cam.data.lens)
        dist=float(cam.data.dof.focus_distance)
        assert 0.<fl<400 and 0.<dist and np.isfinite(np.asarray(cam.matrix_world)).all(),(f,fl,dist)
        inv=main.matrix_world.to_quaternion()
        up=(inv@V((0.,0.,1.))).z
        assert (up<-.97 if f<=852 else True),(f,up)
        assert (up>.98 if f==1056 else True),(f,up)
        if f in range(301,853):
            eye=main.matrix_world.translation
            assert eye.z-actor.matrix_world.translation.z>-3.
            assert (actor.matrix_world.translation-voyager.matrix_world.translation).z>7.9
        assert present(hand)==(466<=f<=604),(f,hand.name,hand.hide_render)
        assert present(normal)==(f<641 or f>=853),(f,normal.name,normal.hide_render)
        assert present(msk)==(541<=f<=852),(f,msk.name,msk.hide_render)
        if edited and f in (85,421,685,745) and prev:
            last,qa,la,ra,orig=prev
            dot=clamp(abs(q.dot(qa)),.0,1.)
            angle=math.degrees(2.*acos(dot))
            ratio=abs(fl/la-1.)
            assert ratio<.049 and angle<1.8,(f,fl,la,angle)
            joined[f]=dict(degrees=angle,ratio=fl/la,from_mm=la,to_mm=fl)
        if prev:
            last,qa,la,ra,orig=prev
            if cam==last:
                deg=math.degrees(2.*acos(clamp(abs(q.dot(qa)),-1.,1.)))
                maxstep=max(maxstep,(deg,f))
                lensjump=max(lensjump,(abs(la-fl),f))
            deg3=math.degrees(2.*acos(clamp(abs(inv.dot(ra)),-1.,1.)))
            maxstep3d=max(maxstep3d,(deg3,f))
            maxscale=max(maxscale,((main.matrix_world.translation-orig).length,f))
        prev=(cam,q.copy(),fl,inv.copy(),main.matrix_world.translation.copy())
        def uv(v):
            ll=world_to_camera_view(S,cam,v)
            return [round(float(x),5) for x in ll]
        hero=uv(main.matrix_world.translation)
        user=uv(eye1.matrix_world@V((0,.012,.005)))
        visitor=uv(eye2.matrix_world@V((0,.012,.005)))
        if 217<=f<=300 or 541<=f<=604:assert .05<user[0]<.95 and .02<user[1]<.98,(f,user)
        if 421<=f<=540:assert .19<visitor[0]<.81 and .18<visitor[1]<.83,(f,visitor)
        raw.append(dict(frame=f,cam=cam.name,mm=round(fl,3),focus=round(dist,4),z_axis=round(up,6),
                    flight_origin=hero,hunter_gaze=user,inverted_gaze=visitor,airframe_visible=present(normal),
                    apparition_visible=present(msk),touch_visible=present(hand),actor_visible=present(face)))
        if closeup and 445<=f<=540:
            # Pair separation is measured at native resolution, before the visor.
            coords=[uv(center(o)) for o in visitor_eyes]
            assert all(.18<x<.82 and .15<y<.85 and z>0. for x,y,z in coords),(f,coords)
            (x,y,z),(a,b,d)=coords
            gap=math.hypot((x-a)*report['size'][0],(y-b)*report['size'][1])
            target=(z+d)*.5
            raw[-1]['visitor_cornea_px']=round(gap,4)
            raw[-1]['focus_to_cornea']=round(target-dist,5)
            report['look']['frames']+=1
            if 475<=f<=510:assert abs(target-dist)<.012,(f,target,dist)
            if f==505:
                assert gap>280.,gap
                report['look']['separation_px']=gap
                report['look']['focus_delta']=target-dist
            if f==531:assert .33<target-dist<.43
        if matched:
            match=report['objective_match']
            assert all(present(o)==(605<=f<=671) for o in rings),f
            if f==604:
                irises=sorted([uv(center(o)) for o in human],key=lambda p:p[0])
                raw[-1]['irises']=irises
            if 605<=f<=660:
                live=sorted([uv(o.matrix_world.translation) for o in primary],key=lambda p:p[0])
                assert all(0.<x<1. and 0.<y<1. and z>0 for x,y,z in live),(f,live)
                raw[-1]['irises']=live
                closure=[o.data.shape_keys.key_blocks['Pinpoint'].value for o in primary]
                if f==605:
                    assert max(closure)<.01
                    res=report['size']
                    d=[math.hypot((x-u)*res[0],(y-v)*res[1]) for (x,y,_),(u,v,_) in zip(irises,live)]
                    assert max(d)<1.,d
                    match['pixel_distance']=d
                if f==614:assert min(closure)>.98
                if f==660:assert max(closure)<.08
                raw[-1]['aperture']=closure
        if edited and 605<=f<=820:
            pt=uv(center(pupil))
            inside=0.<pt[0]<1. and 0.<pt[1]<1. and pt[2]>0.
            if matched:
                if inside and match['oval_enters'] is None:match['oval_enters']=f
                if match['oval_enters'] is not None or f>=661:assert inside,(f,pt)
                assert inside or 'irises' in raw[-1],(f,pt)
            else:
                assert inside,(f,pt)
            raw[-1]['oval']=pt
        if edited and 821<=f<=852:
            pt=uv(center(near_eye))
            assert .16<pt[0]<.84 and .18<pt[1]<.82 and pt[2]>.1,(f,pt)
            raw[-1]['eye']=pt
            raw[-1]['lid']=float(eyelids['Lids · compression'].value)
    if edited:
        assert len(joined)==4 and raw[847]['lid']>.95 and raw[835]['lid']<.04
        report['lens_continuity']=joined
    if closeup:assert report['look']['frames']==96
    assert len(raw)==1056 and sum(segments.values())==1056
    assert maxstep[0]<8.5 and lensjump[0]<8.6,(maxstep,lensjump)
    assert maxstep3d[0]<4. and maxscale[0]<1.,(maxstep3d,maxscale)
    report['motion']=dict(max_view_step_degrees=maxstep,max_lens_step_mm=lensjump,max_body_step_degrees=maxstep3d,max_position_step=maxscale)
    info('motion',report['motion'])
    if contacts:
        info('headrests',report['cushions'])
        for code,report1 in report['cushions'].items():
            assert report1['frames']==(544 if code=='guest' else 852) and report1['closest']!=None
            assert report1['min_gap']>0. and report1['inside_points']==0,(code,report1)
    report['frames']=raw
    report['timeline_counts']=segments
    path=args.dest/(args.name+'_continuity.json')
    path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    info('verified',len(raw),'frames',len(segments),'cameras',path.name)
    S.frame_set(1002)
