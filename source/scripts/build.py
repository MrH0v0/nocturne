"""One reproducible timeline, four look-development checkpoints."""
from studio import *
import crew, hunter, lead, stage
import time,json
def set_profile(S,args):
    r=S.render
    r.engine='CYCLES';c=S.cycles;c.device='GPU'
    if args.cpu:
        c.device='CPU';r.threads_mode='FIXED';r.threads=max(1,args.cpu)
    moving=args.mode=='cinema'
    final=args.mode in ('final','reopen','cinema')
    test=args.mode in ('test','animate')
    movie=args.mode=='animate'
    r.resolution_x=args.width or (3200 if final else 1600 if test else 1000)
    r.resolution_y=round(r.resolution_x*.45)
    r.resolution_percentage=100;r.pixel_aspect_x=r.pixel_aspect_y=1
    r.fps=24;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16' if final or movie else '8';r.image_settings.compression=20
    r.film_transparent=False;r.use_persistent_data=not args.save
    r.use_motion_blur=(final or test) and not args.no_blur
    r.motion_blur_shutter=args.shutter if args.shutter is not None else (.184 if moving else .046 if final else .186)
    c.samples=args.samples or (320 if moving else 384 if final else 40 if test else 8)
    c.use_adaptive_sampling=final or test
    c.adaptive_threshold=args.threshold or (.007 if moving else .006 if final else .022 if movie else .026)
    c.adaptive_min_samples=min(args.minimum or (40 if moving else 48 if final else 10),c.samples)
    c.use_denoising=not args.no_denoise
    c.denoiser='OPENIMAGEDENOISE'
    c.denoising_use_gpu=not args.cpu;c.denoising_prefilter='ACCURATE'
    c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=11 if final else 7;c.diffuse_bounces=4 if final else 2;c.glossy_bounces=5 if final else 3
    c.transmission_bounces=8 if final else 4;c.volume_bounces=3 if final else 2 if test else 1
    c.transparent_max_bounces=20;c.volume_step_rate=args.rate or (.64 if moving else .55 if final else 1.24 if test else 2.7);c.volume_max_steps=1024
    if args.volume_bounces>=0:c.volume_bounces=args.volume_bounces
    c.sample_clamp_indirect=7.;c.blur_glossy=.74
    c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.32
    S.view_settings.view_transform='AgX'
    S.view_settings.look=args.look
    S.view_settings.exposure=args.exposure
    if args.crop:
        x,y,w,h=map(int,args.crop.split(','))
        r.use_border=True;r.use_crop_to_border=True
        r.border_min_x=x/r.resolution_x;r.border_max_x=(x+w)/r.resolution_x
        r.border_min_y=1-(y+h)/r.resolution_y;r.border_max_y=1-y/r.resolution_y
    else:r.use_border=False;r.use_crop_to_border=False
def setup(args,info):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S=bpy.context.scene;S.name='NOCTURNE   •   THE WITNESS'
    S.frame_start=1;S.frame_end=144;S.render.fps=24
    set_profile(S,args)
    m=material_kit()
    import finish
    finish.finish_kit(m)
    import wyvern
    root=hunter.hunter(m);wyvern.dragon(m)
    info('Tandem ready')
    p,body=lead.craft(m)
    info('Vesper ready')
    from importlib.util import find_spec
    if find_spec('veil') and 'plain' not in args.fx:
        import veil
        veil.vision(p,body,m)
        info('Vision ready')
    for coll in list(bpy.data.collections):
        if coll.name[:2] in ('01','02','03','04'):
            for o in coll.objects:
                if o.type=='EMPTY':continue
                cut=coll.name.startswith('04') or o.name.startswith(('Headrest','Rear shell','Seat tub','Harness anchor','Seat cheek','Seat rail','Recessed pin','Harness webbing','Seat wiring'))
                vis(o,1,37 if cut else 102)
    cams=stage.cameras(S,p,root)
    stage.ambience(S,args)
    import banks
    import sky
    sky.setup(S,cams,args)
    if 'far' not in args.fx:banks.nearbank(S,args)
    if find_spec('atmos') and 'dry' not in args.fx:
        import atmos
        atmos.storm(S,p,m,cams)
    S.frame_set(19)
    info('Scene',len(S.objects),len(bpy.data.materials),len(bpy.data.meshes),len(bpy.data.curves))
    return S
def save(S,args,info):
    out=ROOT.parent/'rebuilt' if ROOT.name=='source' else master_path().parent
    out.mkdir(exist_ok=True,parents=True)
    S.frame_set(134);S.render.filepath='//renders/Nocturne_'
    for im in bpy.data.images:
        if im.source=='FILE' and im.filepath:
            if not im.packed_file:im.pack()
            im.filepath_raw='//source/assets/'+Path(im.filepath).name
    import shutil
    (out/'weather').mkdir(exist_ok=True)
    for v in bpy.data.volumes:
        path=Path(v.filepath)
        if not path.exists():raise ValueError(path)
        target=out/'weather'/path.name
        if not target.exists() or target.stat().st_size!=path.stat().st_size:shutil.copy2(path,target)
        v.filepath='//weather/'+target.name
    for ob in S.objects:
        if ob.type=='VOLUME' or ob.name.startswith('Cloud shadows'):
            ob.display_type='BOUNDS'
            ob.hide_set(True)
        if ob.type=='MESH' and ob.name.startswith(('Glass   ·','Vesper   ·    Dark crystal','Water   ·','Fine spray')):
            ob.display_type='WIRE'
    # Only a soundtrack in the sequencer. The image always comes from the cameras.
    wav=(ROOT.parent/'sound' if ROOT.name=='source' else ROOT/'sound'/'final')/'Nocturne_source.wav'
    info('Soundtrack source',wav.name,wav.exists(),'existing editor',bool(S.sequence_editor))
    if wav.exists() and (not S.sequence_editor or not len(S.sequence_editor.strips)):
        ed=S.sequence_editor_create()
        snd=ed.strips.new_sound('NOCTURNE    /    Atmosphere',str(wav),channel=1,frame_start=1)
        snd.sound.pack()
        if hasattr(snd.sound,'filepath_raw'):snd.sound.filepath_raw='//sound/'+wav.name
        else:snd.sound.filepath='//sound/'+wav.name
        S.render.use_sequencer=False
        S.sync_mode='AUDIO_SYNC'
        info('Packed audio',snd.frame_final_duration,'frames')
    S['Shot notes']='01 Hunter   |   02 Inverted witness    |   02B The gaze    |   02 Veiled face    |   03 Cloudbreak'
    S['Playback']='144 frames   /   24 fps. Use F12 for cinematic lighting, glass and volume rendering.'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                room=area.spaces.active
                room.overlay.show_overlays=False
                room.region_3d.view_perspective='CAMERA'
                room.region_3d.view_camera_zoom=7
                room.clip_start=.006
                room.clip_end=2000.
                room.shading.color_type='MATERIAL'
    file=out/'Nocturne.blend'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
    info('Saved',file,file.stat().st_size)
def execute(args,info):
    if args.mode in ('reopen','cinema') or args.open:
        bpy.ops.wm.open_mainfile(filepath=str(args.open.resolve() if args.open else master_path()),load_ui=False,use_scripts=False)
        S=bpy.context.scene
        if args.audit:
            from check_film import audit
            audit(S,info,args.name)
        if not args.preserve:set_profile(S,args)
        elif args.cpu:
            S.cycles.device='CPU';S.render.threads_mode='FIXED'
            S.render.threads=args.cpu;S.cycles.denoising_use_gpu=False
        for vol in bpy.data.volumes:
            if vol.users and not Path(bpy.path.abspath(vol.filepath)).is_file():raise FileNotFoundError(vol.filepath)
        info('Reopened',len(S.objects),'volumes',len(bpy.data.volumes))
    else:S=setup(args,info)
    if args.fx=='helmets':
        import wardrobe
        return wardrobe.photograph(S,args,info)
    if args.save:save(S,args,info)
    c=S.cycles;r=S.render
    info('Profile',args.mode,c.device,c.samples,r.resolution_x,r.resolution_y,'bounce',c.max_bounces,'volume',c.volume_bounces,'step',round(c.volume_step_rate,4),'denoise',c.use_denoising,c.denoiser,'blur',r.use_motion_blur,S.view_settings.look,'shutter',round(r.motion_blur_shutter,4),'min',c.adaptive_min_samples,'threshold',round(c.adaptive_threshold,6),'bits',r.image_settings.color_depth)
    frames=[]
    for token in filter(None,args.frames.split(',')):
        if '-' in token:
            low,high=map(int,token.split('-'));frames.extend(range(low,high+1))
        else:frames.append(int(token))
    target=(args.dest or (ROOT/'lookdev')).resolve()
    target.mkdir(exist_ok=True,parents=True)
    for f in frames:
        if not S.frame_start<=f<=S.frame_end:raise ValueError(f)
        file=target/('%s_%04d.png'%(args.name,f))
        S.frame_set(f);t=time.time()
        r.filepath=str(file)
        info('Render',f,S.camera.name)
        bpy.ops.render.render(write_still=True)
        info('Done',f,round(time.time()-t,3),file.stat().st_size)

