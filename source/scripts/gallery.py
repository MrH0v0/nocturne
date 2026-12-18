"""NOCTURNE    /    A portrait room.

Build an independent lighting scene from the evaluated costume, expression and
eye geometry used in the film. The portrait pose and relighting live only in
this file. Run with Blender 5.3.0, with factory preferences, in background mode.
"""
from pathlib import Path
import sys,os,json,argparse
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from edit import *
import studio
from passage import lightset
base=here.parents[1]
def options():
    p=argparse.ArgumentParser()
    p.add_argument('--source',type=Path,default=base/'Nocturne.blend')
    p.add_argument('--scene',type=Path,default=base/'Portraits.blend')
    p.add_argument('--build',action='store_true')
    p.add_argument('--report',type=Path)
    p.add_argument('--resume',action='store_true')
    p.add_argument('--clay',action='store_true')
    p.add_argument('--frames',default='')
    p.add_argument('--name',default='Proof')
    p.add_argument('--out',type=Path,default=base/'portraits')
    p.add_argument('--width',type=int,default=1280)
    p.add_argument('--samples',type=int,default=24)
    p.add_argument('--minimum',type=int,default=8)
    p.add_argument('--threshold',type=float,default=.017)
    p.add_argument('--cpu',type=int,default=4)
    p.add_argument('--exposure',type=float,default=0.)
    return p.parse_args(sys.argv[sys.argv.index('--')+1:])
def info(*msg):
    print(*msg,flush=True)
def room(G,name,p=None):
    col=bpy.data.collections.new(name)
    (p or G.collection).children.link(col)
    studio.C=col
    return col
def configure(G,w,samples,minimum,threshold,threads,exposure=0.):
    r=G.render
    r.engine='CYCLES';r.resolution_x=w;r.resolution_y=round(w*9/16)
    r.resolution_percentage=100;r.fps=24;r.fps_base=1
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='16';r.image_settings.compression=19
    r.use_sequencer=False;r.use_motion_blur=False
    r.use_border=False;r.film_transparent=False
    c=G.cycles;c.device='CPU' if threads else 'GPU'
    r.threads_mode='FIXED' if threads else 'AUTO'
    if threads:r.threads=threads
    c.samples=samples;c.use_adaptive_sampling=True
    c.adaptive_min_samples=min(minimum,samples)
    c.adaptive_threshold=threshold;c.use_denoising=True
    c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=threads==0
    c.denoising_prefilter='ACCURATE'
    c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=10;c.diffuse_bounces=3;c.glossy_bounces=5;c.transmission_bounces=7
    c.transparent_max_bounces=21;c.volume_bounces=0
    c.sample_clamp_indirect=9.;c.blur_glossy=.47
    c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.25
    G.view_settings.view_transform='AgX'
    G.view_settings.look='AgX - Medium High Contrast'
    G.view_settings.exposure=exposure
def cast(G,S,J,actor,frame,x,turn,nod):
    S.frame_set(frame)
    cap=get('Helmet',actor.children_recursive)
    face=get('Pilot   ·   periorbital study',cap.children)
    allparts=set(cap.children_recursive)
    portrait=set(face.children_recursive)
    # Keep the point of attachment on the cervical rig even for the neutral pose.
    limits=('Headrest','Seat ','Rear shell','Harness ','Recessed pin','Pad   /')
    label=actor['costume']
    group1=room(G,label+'    /    '+J)
    costume=anchor(J+'    /    bust',None,(x,0.,0.),(0,0,R(turn*.31)))
    here0=V((x,-.192 if label=='FR' else .191,-.044 if label=='FR' else .018))
    for f,visible_now in [(1,True),(96,True),(97,label=='FR'),(168,label=='FR'),(169,label=='CN'),(240,label=='CN'),(241,label=='FR'),(288,label=='FR'),(289,label=='CN'),(336,label=='CN')]:
        key(costume,'location',f,here0 if visible_now else here0+V((13. if x>0 else -13.,0.,0.)))
    for fc in curves(costume):
        for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
    skull=anchor(J+'    /    pose',costume,cap.parent.location,(R(nod),R(-turn*.046),R(turn*.69)))
    head=anchor(J+'    /    film helmet',skull,cap.location)
    parts={'Eyes':room(G,label+'  01    /    Expression',group1),
           'Visor':room(G,label+'  02    /    Glass',group1),
           'Mask':room(G,label+'  03    /    Mask and hose',group1),
           'Crown':room(G,label+'  04    /    Crown and fittings',group1),
           'Cloth':room(G,label+'  05    /    Flight suit',group1)}
    refs=list(actor.children_recursive)
    eligible=[ob for ob in refs if ob.type in ('MESH','CURVE') and not ob.hide_render
              and ob.visible_camera and not ob.name.startswith(limits)]
    for ob in eligible:
        for md in ob.modifiers:
            md.show_viewport=md.show_render
            if md.type=='SUBSURF':md.levels=md.render_levels
        if ob.type=='CURVE' and ob.data.render_resolution_u>0:
            ob.data.resolution_u=ob.data.render_resolution_u
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    headspace=cap.matrix_world.inverted();bodyspace=actor.matrix_world.inverted()
    mats={};totals={key:[0,0,0] for key in parts}
    linked=[];detailed=[];eyes=[];glass=[]
    def stage_material(m):
        if not m:return None
        if m not in mats:
            copy=m.copy()
            copy.name=label+'    '+m.name
            copy.animation_data_clear()
            if copy.node_tree:
                copy.node_tree.animation_data_clear()
                t=copy.node_tree
                if any(n.type=='TEX_ENVIRONMENT' for n in t.nodes):
                    for n in t.nodes:
                        if n.type=='EMISSION':setin(n,'Strength',0.)
                        if n.type=='BSDF_PRINCIPLED':
                            g=n.inputs['Emission Strength']
                            for l in list(g.links):t.links.remove(l)
                            g.default_value=0.
                        if n.type=='MIX_SHADER' and not n.inputs[0].is_linked and n.inputs[2].is_linked and n.inputs[2].links[0].from_node.type=='BSDF_TRANSPARENT':
                            setin(n,0,.713)
            mats[m]=copy
        return mats[m]
    for ob in eligible:
        obj0=ob.evaluated_get(dg)
        mesh=bpy.data.meshes.new_from_object(obj0,preserve_all_data_layers=True,depsgraph=dg)
        if len(mesh.vertices)==0:
            bpy.data.meshes.remove(mesh);continue
        for k,slot in enumerate(ob.material_slots):
            if k<len(mesh.materials) and slot.material:mesh.materials[k]=stage_material(slot.material)
        category='Cloth'
        if ob in allparts:
            if ob in portrait:category='Eyes'
            elif ob.name.startswith(('Visor wrap','Outer skin  /  ')):category='Visor'
            elif ob.name.startswith(('Breathe','Breath ','Mask ','Hose','Pressure','Tensioner ','Return  /','Root','Pitch','Approach','Seal ')):category='Mask'
            else:category='Crown'
        studio.C=parts[category]
        twin=obj(label+'  '+ob.name,mesh,head if ob in allparts else costume)
        twin.matrix_basis=(headspace if ob in allparts else bodyspace)@obj0.matrix_world
        twin['film_part']=ob.name;twin['film_frame']=frame
        for flag in ('visible_shadow','visible_diffuse','visible_glossy','visible_transmission'):
            setattr(twin,flag,getattr(ob,flag))
        if category=='Eyes':
            detailed.append(twin)
            if ob.name.startswith(('Performance  /  Cornea','Performance  /  Iris','Acting  /  wet margin')):eyes.append(twin)
        elif category=='Visor':glass.append(twin)
        else:linked.append(twin)
        a=totals[category]
        a[0]+=1;a[1]+=len(mesh.vertices);a[2]+=len(mesh.loop_triangles)
    info('pose',label,frame,totals,'materials',len(mats))
    assert len(eyes)>=4 and len(glass)>=1 and sum(v[2] for v in totals.values())>240000
    G[label+'_film_parts']=json.dumps(totals)
    studio.C=room(G,label+'  06    /    Catchlights',group1)
    frame0=anchor(J+'  /  eye light mount',head)
    frame0.matrix_basis=headspace@face.matrix_world
    for j,(xyz,tgt,watts,hue,w,h,items) in enumerate([
        ((.096,.136,.074),(.013,.023,.004),.217,'cce1ff',.139,.057,detailed),
        ((-.114,.108,.014),(-.021,.014,.0),.193,'a0c5ff',.093,.069,detailed),
        ((-.066,.117,.048),(.001,.027,.0),.271,'f7fdff',.017,.0099,eyes),
        ((.058,.134,.024),(.016,.021,.0),.191,'ffdab2',.017,.0059,eyes)]):
        src=light(J+'  /  glimmer',xyz,tgt,watts,hue,w,frame0,width=h)
        src.light_linking.receiver_collection=lightset(J+'  /  glance '+str(j),items)
        if j<2:src.visible_glossy=False
        else:src.visible_diffuse=False
        src.visible_shadow=False
    return linked,detailed,glass
def package(G,speakers):
    room(G,'STUDIO    /    Haze and flags')
    G.world=bpy.data.worlds.new('Quiet blue surround')
    wo=G.world
    if wo.node_tree==None:wo.use_nodes=True
    b=wo.node_tree.nodes.get('Background')
    setin(b,'Color',col('a9bad3'));setin(b,'Strength',.135)
    m,t,o=newmat('Muslin   /   distant sweep')
    c=node(t,'ShaderNodeTexCoord',-1554,235)
    blend=node(t,'ShaderNodeVectorMath',-1342,235);blend.operation='MULTIPLY'
    plug(t,c,'Object',blend,0);setin(blend,1,(.627,.07,.96))
    meas=node(t,'ShaderNodeVectorMath',-1118,307);meas.operation='DISTANCE'
    plug(t,blend,0,meas,0);setin(meas,1,(-.289,0.,.029))
    linen=node(t,'ShaderNodeTexNoise',-1103,-74,Scale=3.7,Detail=6.,Roughness=.613,Distortion=.414)
    plug(t,c,'Object',linen,0)
    shade=node(t,'ShaderNodeMath',-811,-9);shade.operation='MULTIPLY_ADD'
    plug(t,linen,0,shade,0);setin(shade,1,.123);plug(t,meas,1,shade,2)
    rr=ramp(t,-561,127,[(.071,'95afc2'),(.391,'566976'),(.748,'203342'),(.981,'0c101b')])
    plug(t,shade,0,rr,0)
    e=node(t,'ShaderNodeEmission',-136,177,Strength=.67)
    plug(t,rr,0,e,'Color');plug(t,e,0,o,0)
    scr=box('Distant cyclorama',(0.,-1.71,.01),(18.,.04,8.),m)
    scr.visible_shadow=False;scr.visible_diffuse=False;scr.visible_glossy=False
    scr.visible_transmission=False
    room(G,'STUDIO    /    Key and strip boxes')
    left,right=speakers
    cloth=lightset('Both costumes',left[0]+right[0])
    optics=lightset('Both face shields',left[2]+right[2])
    for name,ori,dst,power,colour,w,h,roll,link in [
       ('Skylight',(.98,.89,1.26),(.07,.1,.01),39.,'ffead2',1.3,.68,17,cloth),
       ('Book light',(-.96,.81,.85),(-.13,.06,-.12),21.,'d1e4ff',1.12,.52,-28,cloth),
       ('Copper strip',(.934,-.51,.397),(.21,.1,-.083),21.,'ffc087',1.05,.12,47,None),
       ('Silver strip',(-.895,-.44,.534),(-.29,.1,-.1),31.,'98d9ff',1.22,.144,-46,None),
       ('Vault',(-.07,-.19,1.071),(0,0,.05),14.,'d9e6ff',1.58,.174,14,None),
       ('Low fill',(.33,1.12,-.61),(.02,.16,-.062),6.9,'c1d7ef',.86,.19,44,cloth),
       ('Horizon',(.118,.701,.939),(.11,.154,.16),2.065,'e2f3ff',1.56,.039,5,optics),
       ('Window upright',(-1.106,.411,.336),(-.13,.1,.035),2.43,'ffe6ca',.043,.57,27,optics)]:
        src=light('Stage   /   '+name,ori,dst,power,colour,w,width=h)
        orient(src,dst,R(roll))
        if link is not None:src.light_linking.receiver_collection=link
        if name in ('Copper strip','Silver strip','Horizon','Vault'):
            src.data.shape='ELLIPSE'
def viewpoints(G):
    room(G,'STUDIO    /    Lenses')
    # The animated turn of the viewing angle lets the highlight travel over the
    # physical thickness of the return lip and the woven tensioner.
    poses=[
        (1,'Together',[(1,(.48,3.48,.254),(.024,.021,-.097),88.,1.7,3.198),
                      (49,(0.,3.26,.114),(-.017,.09,-.101),88.,.7,3.034),
                      (96,(-.48,3.48,.103),(-.028,.02,-.109),89.,-.6,3.271)],14.),
        (97,'The hunter',[(97,(-.749,1.48,.145),(.298,.073,-.028),86.,-2.,1.594),
                          (130,(.112,1.63,.093),(.31,.083,-.006),92.,-1.,1.472),
                          (168,(1.06,1.436,.087),(.301,.094,-.028),88.,-3.,1.475)],14.),
        (169,'The witness',[(169,(-1.092,1.42,.12),(-.307,.088,-.028),89.,2.,1.474),
                            (205,(-.12,1.623,.066),(-.296,.095,-.029),92.,0.,1.463),
                            (240,(.863,1.42,.111),(-.299,.075,-.031),86.,2.,1.613)],14.),
        (241,'The seal',[(241,(.779,1.04,.235),(.218,.162,-.051),107.,1.,1.012),
                         (270,(.503,1.109,.159),(.217,.198,-.074),104.,2.,.948),
                         (288,(.229,1.141,.115),(.204,.2,-.101),104.,3.,.898)],21.),
        (289,'The glass',[(289,(.211,1.008,.059),(-.245,.143,-.034),127.,-4.,.953),
                          (311,(-.362,1.142,.064),(-.232,.134,-.037),128.,-1.,.987),
                          (336,(-.772,1.049,.099),(-.25,.168,-.034),122.,-3.,1.091)],19.)]
    for f,tag,poses0,stop in poses:
        if f>1:
            dx=V((.051,-.192,-.044)) if f in (97,241) else V((-.051,.191,.018))
            poses0=[(q,V(a)+dx,V(b)+dx,l,r,dep) for q,a,b,l,r,dep in poses0]
        lens=cam(poses0,'Portrait   /   '+tag,None,stop)
        G.timeline_markers.new(tag,frame=f).camera=lens
        if f==1:G.camera=lens
    G.frame_start=1;G.frame_end=336
    G.frame_set(49)
def make(q):
    path=q.scene.resolve()
    assert path.suffix=='.blend' and not path.exists(),path
    path.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(q.source.resolve()),load_ui=False,use_scripts=False)
    S=bpy.context.scene
    if not group('Habit  /  canvas'):
        import habits
        habits.apply_costume(S,info)
    if not group('Tear   /   rounded rim'):
        import meniscus
        meniscus.finish(S,info)
    G=bpy.data.scenes.new('NOCTURNE    /    Portrait room')
    actors=[get('Hunter · lead'),next(o for o in S.objects if o.get('costume')=='CN')]
    figures=[cast(G,S,'Hunter',actors[0],261,.404,33.,-5.8),
             cast(G,S,'Witness',actors[1],505,-.404,-34.,-11.3)]
    bpy.context.window.scene=G
    package(G,figures);viewpoints(G)
    configure(G,3840,320,42,.006,0)
    G.render.filepath='//portraits/Proof_'
    G['Origin']='Film meshes at frames 261 and 505. Posed in neutral light. No backplates.'
    G['Views']='1–96 Pair | 97–168 Hunter | 169–240 Witness | 241–288 Mask | 289–336 Eyes'
    # The original film on disk is never modified.
    bpy.data.scenes.remove(S)
    for name in ('objects','meshes','curves','cameras','lights','worlds','actions','materials','images','volumes','collections','sounds','node_groups'):
        for thing in getattr(bpy.data,name):thing.use_fake_user=False
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    assert len(bpy.data.scenes)==1 and len(bpy.data.volumes)==0 and not bpy.data.libraries
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.overlay.show_overlays=False
                area.spaces.active.clip_start=.004
                area.spaces.active.shading.type='SOLID'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
    info('write',path.name,path.stat().st_size)
def report(G,q):
    from bpy_extras.object_utils import world_to_camera_view
    import hashlib
    from collections import Counter
    if not q.report:return
    with q.scene.resolve().open('rb') as s:sig=hashlib.file_digest(s,'sha256').hexdigest()
    records={}
    scopes={}
    for key in ['FR','CN']:
        details=json.loads(G[key+'_film_parts'])
        obs=[o for o in G.objects if o.name.startswith(key+'  ') and o.get('film_part')]
        assert len(obs)==sum(a[0] for a in details.values())
        vertices=sum(len(o.data.vertices) for o in obs)
        triangles=sum(len(o.data.loop_triangles) for o in obs)
        assert vertices==sum(a[1] for a in details.values()) and triangles==sum(a[2] for a in details.values())
        bb=[o for o in obs if o.get('film_part').startswith('Performance  /  Cornea')]
        mask=[o for o in obs if o.get('film_part').startswith('Breath  /  folded rubber')]
        vis=[o for o in obs if o.get('film_part').startswith('Visor wrap')]
        assert len(bb)==2 and len(mask)==len(vis)==1 and len(vis[0].data.materials)>=3
        assert len([o for o in obs if o.get('film_part').startswith('Habit  /  visor stop')])==2
        assert len([o for o in obs if o.get('film_part').startswith('Tear   /   caruncle')])==2
        records[key]=dict(source=bb[0]['film_frame'],triangles=triangles,vertices=vertices,objects=len(obs),sets=details)
        scopes[key]=[(ob,V(np.mean(np.array(ob.bound_box),axis=0))) for ob in bb+mask]
    cameras=Counter()
    rows=[];last=None;step=0.
    for f in range(1,337):
        G.frame_set(f)
        camera=G.camera;name=camera.name.split(' / ')[-1].strip()
        assert name==('Together' if f<=96 else 'The hunter' if f<=168 else 'The witness' if f<=240 else 'The seal' if f<=288 else 'The glass'),(f,name)
        cameras[name]+=1
        rot=camera.matrix_world.to_quaternion()
        if last and name==last[0]:step=max(step,math.degrees(2*acos(min(1.,abs(rot.dot(last[1]))))))
        last=(name,rot)
        units=['FR','CN'] if f<=96 else ['FR'] if f<=168 or 241<=f<=288 else ['CN']
        points={}
        for key in units:
            pos=[world_to_camera_view(G,camera,o.matrix_world@v) for o,v in scopes[key]]
            eyes=sum(int(0.<x<1. and 0.<y<1. and z>0) for x,y,z in pos[:2])
            if name!='The seal':assert eyes>0,(f,key,eyes,pos)
            else:
                mx,my,mz=pos[-1]
                assert 0<mx<1 and 0<my<1 and mz>0,(f,key,pos)
            points[key]=[[round(x,5) for x in v] for v in pos]
        rows.append(dict(frame=f,camera=name,landmarks=points))
    assert len(cameras)==5 and len(rows)==336 and step<4
    info('verified',dict(cameras),'max step',step)
    result=dict(sha256=sig,blender=bpy.app.version_string,assets=records,cameras=cameras,max_camera_step=step,frames=rows)
    q.report.parent.mkdir(exist_ok=True,parents=True)
    q.report.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
def proof(q):
    bpy.ops.wm.open_mainfile(filepath=str(q.scene.resolve()),load_ui=False,use_scripts=False)
    G=bpy.context.scene
    assert G.name.startswith('NOCTURNE    /    Portrait') and len(bpy.data.cameras)==5
    used=[im for im in bpy.data.images if im.source=='FILE' and im.users]
    assert len(used)>=10 and all(im.packed_file for im in used),[im.name for im in used]
    assert not bpy.data.volumes and not bpy.data.libraries
    info('loaded',G.name,len(G.objects),'objects',len(used),'packed images')
    for k in ('FR','CN'):info(k,G[k+'_film_parts'])
    report(G,q)
    configure(G,q.width,q.samples,q.minimum,q.threshold,q.cpu,q.exposure)
    if q.clay:
        plaster=surface('Proof   /   unglazed clay','8d8990',.053,.519,.023)
        liner=surface('Proof   /   smoked clay','423f45',.026,.55,.006)
        for ob in G.objects:
            if 'film_part' not in ob:continue
            old=ob['film_part']
            # The hairline marks sit on the glass and the eyebrow cards use
            # transparent cutouts. Omit both in the material-free proof, leaving
            # the individually modelled hairs and the periorbital surface.
            if old.startswith(('Outer skin  /  ','Visor wrap','Laminate  /  hairline scratches','Performance  /  eyebrow')):
                ob.hide_render=True
                continue
            if old.startswith(('Performance  /  Iris','Performance  /  Cornea')):continue
            mt=liner if old.startswith(('Acting ','Performance  /  eyebrow','Seal ','Shell gasket','Hood','Hose liner')) else plaster
            for j in range(len(ob.data.materials)):ob.data.materials[j]=mt
    if not q.frames:return
    if not q.cpu:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX';prefs.refresh_devices()
        for dev in prefs.devices:dev.use=dev.type=='OPTIX'
        assert any(d.use for d in prefs.devices)
    G.render.use_persistent_data=True
    q.out.mkdir(parents=True,exist_ok=True)
    for spec in q.frames.split(','):
        ids=[int(k) for k in spec.split('-')]
        assert 1<=len(ids)<=2 and 1<=ids[0]<=ids[-1]<=336
        for f in range(ids[0],ids[-1]+1):
            G.frame_set(f)
            path=(q.out/(q.name+'_%04d.png'%f)).resolve()
            if q.resume and path.is_file():
                import struct
                with path.open('rb') as s:
                    h=s.read(26);s.seek(-8,2);end=s.read()
                assert h[:8]==b'\x89PNG\r\n\x1a\n' and end==b'IEND\xaeB\x60\x82'
                assert struct.unpack('>IIBB',h[16:26])==(q.width,G.render.resolution_y,16,2)
                continue
            assert not path.exists(),path
            G.render.filepath=str(path)
            info('render',f,G.camera.name)
            bpy.ops.render.render(write_still=True)
            assert path.stat().st_size>1000
if __name__=='__main__':
    q=options()
    if os.name=='nt' and q.cpu:
        import ctypes
        win=ctypes.windll.kernel32
        win.GetCurrentProcess.restype=ctypes.c_void_p
        win.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
        win.SetPriorityClass(win.GetCurrentProcess(),0x4000)
    if q.build:make(q)
    proof(q)
