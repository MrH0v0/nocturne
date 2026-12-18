"""Verify the delivered scene in a fresh process. No camera is manually assigned here."""
from studio import *
from bpy_extras.object_utils import world_to_camera_view
from collections import Counter
import json

def audit(S,info,name):
    saved=S.frame_current
    c=S.cycles;r=S.render
    report=dict(name=S.name,version=bpy.app.version_string,objects=len(S.objects),meshes=len(bpy.data.meshes),
                materials=len(bpy.data.materials),cameras=len(bpy.data.cameras),start=S.frame_start,end=S.frame_end,fps=r.fps,
                device=c.device,size=[r.resolution_x,r.resolution_y],percent=r.resolution_percentage,
                samples=c.samples,adaptive=c.use_adaptive_sampling,threshold=c.adaptive_threshold,min_samples=c.adaptive_min_samples,
                bounce=c.max_bounces,volume=c.volume_bounces,step=c.volume_step_rate,max_steps=c.volume_max_steps,
                denoise=c.denoiser,prefilter=c.denoising_prefilter,filter=c.pixel_filter_type,blur=r.use_motion_blur,shutter=r.motion_blur_shutter,
                colour_view=S.view_settings.view_transform,look=S.view_settings.look,depth=r.image_settings.color_depth)
    assert r.fps==24 and S.frame_start==1 and S.frame_end==144
    assert len(bpy.data.cameras)==4
    tracks=[a for a in S.sequence_editor.strips if a.type=='SOUND']
    assert len(tracks)==1 and tracks[0].frame_final_duration==144
    assert tracks[0].frame_final_start==1 and tracks[0].sound.packed_file
    assert tracks[0].sound.filepath.replace(chr(92),'/')=='//sound/Nocturne_source.wav',tracks[0].sound.filepath
    assert not S.render.use_sequencer
    report['packed_audio']=dict(path=tracks[0].sound.filepath,frames=tracks[0].frame_final_duration,bytes=tracks[0].sound.packed_file.size)
    info('Scene properties',report)
    assert not bpy.data.libraries
    im=[i for i in bpy.data.images if i.source=='FILE' and i.users]
    report['packed']=[i.name for i in im if i.packed_file]
    assert len(im)==len(report['packed']) and len(im)>=5
    report['relatives']=sorted({v.filepath for v in bpy.data.volumes if v.users})
    for v in report['relatives']:
        assert v.startswith('//weather/') or v.startswith('//weather\\'),v
        assert Path(bpy.path.abspath(v)).is_file(),v
    assert len(report['relatives'])==7
    assert not [o.name for o in S.objects if o.name.startswith(('Flight crest','Chevrons','Vesper slash'))]
    costumes={}
    for lead in S.objects:
        if 'costume' not in lead:continue
        v=lead['costume']
        badges=[ob.name.split(' • ')[-1].split('.')[0] for ob in lead.children_recursive if ' • helmet • ' in ob.name]
        assert all(ob.name.startswith(v+' •') for ob in lead.children_recursive if ' • helmet • ' in ob.name)
        tally=Counter(badges)
        if v=='FR':
            assert tally==Counter({'edge':2,'blue':2,'white':2,'rouge':2}),tally
            assert lead.name.startswith('Hunter')
        else:
            assert tally==Counter({'edge':2,'red':2,'gold':10}),tally
            assert lead.name.startswith('Witness')
        costumes[lead.name]={'code':v,'patches':tally}
    assert len(costumes)==3
    assert Counter(row['code'] for row in costumes.values())==Counter({'CN':1,'FR':2})
    assert Counter(o.name.split(' • ')[-1].split('.')[0] for o in S.objects if o.name.startswith('CN • cockpit sill • '))==Counter({'red':2,'gold':10})
    assert not any('FR • cockpit sill' in o.name for o in S.objects)
    report['costumes']=costumes
    info('Wardrobe',costumes)
    pilot=next(o for o in S.objects if o.name.startswith('Witness') and 'costume' in o)
    hunter=next(o for o in S.objects if o.name.startswith('Hunter · lead') and 'costume' in o)
    hero=next(o for o in S.objects if o.name.startswith('VESPER'))
    normal=next(o for o in S.objects if 'Sculpted continuous skin' in o.name)
    monster=next(o for o in S.objects if o.name.startswith('Blind, bivalve'))
    rain=next(o for o in S.objects if 'moving rivulets' in o.name)
    water=rain.data.shape_keys
    assert water and len(water.key_blocks)>=12
    report['liquid_keys']=len(water.key_blocks)
    assert len([o for o in S.objects if o.name.startswith('Votive arm ')])==8
    assert len([o for o in S.objects if o.name.startswith('Pilot   ·   sightline')])==2
    report['shots']=[]
    painted=[o for o in S.objects if o.name.startswith('CN • cockpit sill • gold')]
    report['star_tests']=[]
    hull=np.ones((len(normal.data.vertices),4),dtype=np.float32)
    verts=np.empty((hull.shape[0],3),dtype=np.float32)
    normal.data.vertices.foreach_get('co',verts.ravel())
    hull[:,:3]=verts
    stats=[];err=[];last=None;old=None;mx=0.;maxf=1
    for f in range(1,145):
        S.frame_set(f)
        cam=S.camera;sc=cam.name.split()[0]
        expected=('01' if f<38 else '02' if f<52 else '02B' if f<67 else '02' if f<103 else '03')
        if sc!=expected:err.append(f'{f}: active {sc}, expected {expected}')
        for ob,show in [(normal,f<=76 or f>=103),(monster,67<=f<=102),(rain,f<=102)]:
            if (not ob.hide_render)!=show or ob.hide_viewport!=ob.hide_render:err.append(f'{f}: visibility {ob.name}')
        q=cam.matrix_world.to_quaternion()
        step=0.
        if last==cam.name:
            step=math.degrees(2*acos(min(1,abs(q.dot(old)))))
            if step>mx:mx,maxf=step,f
        else:report['shots'].append([f,cam.name])
        old=q;last=cam.name
        up=hero.matrix_world.to_3x3().col[2].normalized()
        roll=float(up.z)
        if 38<=f<=102 and roll>-.99:err.append(f'{f}: inversion lost')
        if f>=141 and roll<.96:err.append(f'{f}: recovery')
        def sample(ob,x):
            pos=world_to_camera_view(S,cam,ob.matrix_world@V(x))
            return [round(float(v),5) for v in pos]
        pos=sample(hero,(0,0,0))
        cabin=sample(pilot,(0,0,.092))
        if 38<=f<=102 and not (0<cabin[0]<1 and 0<cabin[1]<1 and cabin[2]>0):err.append(f'{f}: pilot offscreen')
        if f in (60,134):
            # Trace five star centers on each side toward the camera. Check the
            # first piece of geometry on that patch, not just the object names.
            deps=bpy.context.evaluated_depsgraph_get()
            visible=framed=0
            for star in painted:
                center=star.matrix_world@star.data.vertices[0].co
                dirn=(cam.matrix_world.translation-center).normalized()
                if f==134:dirn=hero.matrix_world.to_3x3().col[2].normalized()
                pos=sample(star,star.data.vertices[0].co)
                if 0<pos[0]<1 and 0<pos[1]<1 and pos[2]>0:framed+=1
                res=S.ray_cast(deps,center+.08*dirn,-dirn,distance=.092)
                if res[0] and res[4].name==star.name:visible+=1
                else:err.append(f"{f}: {star.name} covered by {res[4].name if res[0] else 'missing paint'}")
            report['star_tests'].append({'frame':f,'unobstructed_near_surface':visible,'in_frame':framed})
            if f==60:
                bases=[o for o in S.objects if o.name.startswith('CN • cockpit sill • red')]
                corners=[sample(base,base.data.vertices[i].co) for base in bases for i in (0,18,-19,-1)]
                report['paint_frame_60']=corners
                if any(min(u,v,1-u,1-v)<0 for u,v,d in corners):
                    err.append('60: painted field crosses crop')
            if framed!=10:err.append(f'{f}: only {framed} of 10 star centers framed')
        stats.append(dict(frame=f,cam=sc,camera_step_degrees=round(step,4),up_z=round(roll,4),
                          hero=pos,cockpit=cabin,front_crew=sample(hunter,(0,0,0)),
                          left=sample(hero,(-7.97,-4.34,0)),right=sample(hero,(7.97,-4.34,0))))
        if f>=103:
            projection=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=r.resolution_x,y=r.resolution_y)
            clip=np.array(projection@cam.matrix_world.inverted()@normal.matrix_world,dtype=np.float32)
            ndc=np.einsum('ij,nj->ni',clip,hull,optimize=False)
            xy=ndc[:,:2]/ndc[:,3:4]*.5+.5
            extent=[round(float(x),5) for x in (*xy.min(0),*xy.max(0))]
            stats[-1]['screen_bounds']=extent
            if f>=120 and (min(extent[:2])<0. or max(extent[2:])>1.):
                err.append(f'{f}: edge cropped {extent!s}')
    S.frame_set(saved)
    report['maximum_angle_between_matching_cameras']=mx
    report['frame_of_max']=maxf
    report['issues']=err
    report['projection']=stats
    path=ROOT/'log'/(name+'.json')
    path.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    info('Continuity',report['shots'],round(mx,3),maxf,'issues',err[:5],path)
    if err:raise AssertionError(err[:3])
    if mx>9.:raise AssertionError('camera jump, investigate '+str(maxf))
    return report
