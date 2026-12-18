"""NOCTURNE / THE LAST MARK    1056 frames at 24 fps.
The previsualisation provides rig poses. Sequences are authored in frames of the final cut.
"""
from studio import *
import bisect
N=1056
FPS=24
PLAN=[(1,1),(5,85),(19,156),(31,216),(32,217),(37,300),(38,301),(48,393),
      (51,420),(52,421),(56,458),(60,489),(63,514),(66,540),(67,541),(70,580),
      (76,632),(82,684),(87,744),(88,745),(95,809),(98,832),(101,849),(102,852),
      (103,853),(111,885),(114,898),(118,918),(122,936),(125,951),(131,983),
      (134,1002),(139,1032),(144,1056)]
CUELIST=[(1,'I     /   The ledger'),(85,'II    /   One left'),(217,'III   /   Silence'),(301,'IV    /   The shadow'),
         (421,'V     /   Recognition'),(541,'VI    /   The turn'),(605,'VII   /   In the skin'),(685,'VIII  /   The vow'),
         (745,'IX    /   Crown of hands'),(853,'X     /   Cloudbreak')]
def warptime(x):
    i=max(0,min(len(PLAN)-2,bisect.bisect_right(PLAN,(x,99999))-1))
    t,a=PLAN[i];u,b=PLAN[i+1]
    return a+(x-t)*(b-a)/(u-t)
def channels(act):
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:yield fc
def curves(ob):
    if ob.animation_data and ob.animation_data.action:
        return list(channels(ob.animation_data.action))
    return []
def erase_keys(o,paths):
    # An object and its camera data can share one slotted action. Clearing
    # animation_data alone may reattach the old data slot on the next key.
    ad=o.animation_data
    if not (ad and ad.action):return
    for layer in ad.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                if bag.slot_handle!=ad.action_slot_handle:continue
                for fc in bag.fcurves:
                    if fc.data_path in paths:fc.keyframe_points.clear()
def get(prefix,items=None):
    return next(ob for ob in (items if items!=None else bpy.context.scene.objects) if ob.name.startswith(prefix))
def group(prefix,items=None):
    return [ob for ob in (items if items!=None else bpy.context.scene.objects) if ob.name.startswith(prefix)]
def mat(prefix):
    return get(prefix,bpy.data.materials)
def vis2(o,start,end):
    for what in ('hide_render','hide_viewport'):
        if start>1:key(o,what,1,True)
        key(o,what,start,False)
        if end<N:key(o,what,end+1,True)
def set_anim(S,info):
    # Move control points, not rendered pixels. No frame duplication or interpolation at delivery.
    S.frame_start=1;S.frame_end=N;S.render.fps=FPS
    if S.sequence_editor:
        for clip in list(S.sequence_editor.strips):S.sequence_editor.strips.remove(clip)
    S.frame_set(1)
    count=0
    for act in list(bpy.data.actions):
        if not act.users:continue
        for fc in channels(act):
            kps=fc.keyframe_points
            update=[]
            for kp in kps:
                c=kp.co.copy();lh=kp.handle_left.copy();rh=kp.handle_right.copy()
                update.append(((warptime(c.x),c.y),(warptime(lh.x),lh.y),(warptime(rh.x),rh.y)))
            for kp,(a,b,c) in zip(kps,update):
                kp.co=a;kp.handle_left=b;kp.handle_right=c
            fc.update()
            count+=len(kps)
    S.timeline_markers.clear()
    S.frame_set(2)
    info('control points',count)
def cam(keys3d,name,par=None,aperture=6,up=None):
    ob=camera(name,(1,0,0),(0,0,0),50,0,par)
    ob.data.dof.use_dof=True
    ob.data.dof.aperture_fstop=aperture;ob.data.dof.aperture_blades=11
    ob.data.passepartout_alpha=1
    prev=None
    for f,ori,dst,lens,roll,*depth in keys3d:
        ob.location=ori;orient(ob,V(dst),R(roll),up)
        q=ob.rotation_euler.to_quaternion()
        if prev and q.dot(prev)<0:q.negate()
        key(ob,'rotation_quaternion',f,q);prev=q
        key(ob,'location',f,V(ori));key(ob.data,'lens',f,lens)
        key(ob.data.dof,'focus_distance',f,depth[0] if depth else (V(dst)-V(ori)).length)
    ob.rotation_mode='QUATERNION'
    return ob

def cue(S,cams):
    assert len(cams)==len(CUELIST)
    S.timeline_markers.clear()
    for (f,name),cm in zip(CUELIST,cams):
        S.timeline_markers.new(name,frame=f).camera=cm
    for f,name in [(49,'Paint under the water'),(156,'Quarry'),(265,'Look up'),(393,'Inverted'),(489,'Five stars'),(514,'Eye contact'),
                   (611,'Thread'),(716,'Palms'),(791,'Veil'),(849,'Whiteout'),(885,'Thunder'),(936,'Knife edge'),(1002,'Reveal')]:
        S.timeline_markers.new(name,frame=f)
    S.camera=cams[0];S.frame_set(1)
def design(S,info):
    S.frame_set(1)
    a=get('01   Last mark');b=get('02   The witness');d=get('02B   Tête-à-tête');c=get('03   Cloudbreak')
    p=get('VESPER');hunter=get('HUNTER  ·')
    set_anim(S,info)
    active('20   CAMERA    |    Long cut')
    import overture
    macro,silence=overture.setup(S,hunter,a,p,info)
    import incantation
    shoulder,turn,skin,vow,crown=incantation.setup(S,hunter,b,d,p,info)
    import anima
    anima.track(S,hunter,silence,turn)
    import current
    current.setup(S,hunter,a,b,c,d,p,info)
    import seat
    seat.fit(S,info)
    import portrait
    portrait.setup(S,hunter,d)
    import oath
    oath.cover(S,p)
    import digits
    digits.install(S)
    import closeup
    closeup.setup(S,info)
    import twill
    twill.setup(S,info)
    import habits,meniscus
    habits.apply_costume(S,info)
    meniscus.finish(S,info)
    import passage
    passage.setup(S,hunter,b,d,p,info)
    import reflex
    reflex.setup(S,turn)
    import vespers
    vespers.setup(S,p,info)
    import dawn
    dawn.setup(S,p,info)
    cue(S,[macro,a,silence,shoulder,d,turn,skin,vow,crown,c])
    S.name='NOCTURNE    /    The Last Mark'
    S['Playback']='44 s    /    24 fps    /    1056 frames'
    S['Shot notes']='  |  '.join([str(f)+' '+name for f,name in CUELIST])
    S.render.use_sequencer=False
    info('objects',len(S.objects),'cameras',len(bpy.data.cameras),'frames',S.frame_end)
    return S
