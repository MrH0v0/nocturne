"""NOCTURNE   /   The Last Mark.   Start this file in Blender's background process."""
from pathlib import Path
import sys,os,time,argparse,json,struct
HERE=Path(__file__).resolve().parent
JOB=HERE.parents[1]
sys.path.insert(0,str(HERE))
from edit import *
import build
P=argparse.ArgumentParser()
P.add_argument('--open',type=Path)
P.add_argument('--write',type=Path)
P.add_argument('--reset',action='store_true')
P.add_argument('--dest',type=Path,default=JOB/'renders')
P.add_argument('--name',default='frame')
P.add_argument('--frames',default='')
P.add_argument('--cpu',default=0,type=int)
P.add_argument('--preset',choices=['proxy','rehearse','print','still','archive'],default='print')
P.add_argument('--width',default=0,type=int)
P.add_argument('--samples',default=0,type=int)
P.add_argument('--minimum',default=0,type=int)
P.add_argument('--threshold',default=0.,type=float)
P.add_argument('--rate',default=0.,type=float)
P.add_argument('--shutter',type=float)
P.add_argument('--no-blur',action='store_true')
P.add_argument('--no-denoise',action='store_true')
P.add_argument('--exposure',type=float,default=0.)
P.add_argument('--volume-bounces',type=int,default=-1)
P.add_argument('--crop',default='')
P.add_argument('--look',default='AgX - Medium High Contrast')
P.add_argument('--resume',action='store_true')
P.add_argument('--audit',action='store_true')
P.add_argument('--lids',action='store_true')
P.add_argument('--mute',action='store_true')
P.add_argument('--inspect',action='store_true')
args=P.parse_args(sys.argv[sys.argv.index('--')+1:])
args.dest=args.dest.resolve()
args.dest.mkdir(parents=True,exist_ok=True)
start=time.monotonic()
def info(*v):
    t='%9.2f '%(time.monotonic()-start)+' '.join(map(str,v))
    print(t,flush=True)
    with (args.dest/(args.name+'.log')).open('a',encoding='utf-8') as l:l.write(t+'\n')
def select():
    if args.cpu:
        if os.name=='nt':
            import ctypes
            k=ctypes.windll.kernel32
            k.GetCurrentProcess.restype=ctypes.c_void_p
            k.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
            if not k.SetPriorityClass(k.GetCurrentProcess(),0x4000):info('priority unchanged')
        return
    scratch=args.dest/'optix'
    scratch.mkdir(exist_ok=True)
    os.environ['OPTIX_CACHE_PATH']=str(scratch)
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX'
    pref.refresh_devices()
    for dev in pref.devices:dev.use=dev.type=='OPTIX'
    using=[d.name for d in pref.devices if d.use]
    if not using:raise ValueError('No OptiX device. Try --cpu 4')
    info('OptiX',using)
def profile(S):
    W,SP,MIN,EPS,STEP,MB,VOL,BNC={
        'proxy':(840,6,4,.05,2.8,.265,0,6),
        'rehearse':(1440,24,10,.027,1.54,.29,1,8),
        'print':(3200,128,20,.012,.89,.306,2,10),
        'still':(3200,384,48,.006,.55,.046,3,11),
        'archive':(3840,512,64,.0045,.46,.306,4,12)
    }[args.preset]
    args.mode='cinema';args.save=False
    args.width=args.width or W;args.samples=args.samples or SP
    args.minimum=args.minimum or MIN;args.threshold=args.threshold or EPS
    args.rate=args.rate or STEP
    if args.shutter==None:args.shutter=MB
    if args.volume_bounces<0:args.volume_bounces=VOL
    if args.crop and '.' in args.crop:
        # Normalized film gate, left / right / bottom / top, independent of the
        # rehearsal width. Integer x,y,width,height remains the pixel form.
        lft,rgt,bot,top=map(float,args.crop.split(','))
        if not (0<=lft<rgt<=1 and 0<=bot<top<=1):raise ValueError('Invalid film gate')
        ht=round(args.width*9/20)
        args.crop=','.join(map(str,(round(lft*args.width),round((1-top)*ht),round((rgt-lft)*args.width),round((top-bot)*ht))))
    build.set_profile(S,args)
    c=S.cycles;r=S.render
    c.max_bounces=BNC;c.use_animated_seed=False
    c.diffuse_bounces=min(3,BNC-2);c.glossy_bounces=4
    c.transparent_max_bounces=20;c.transmission_bounces=7
    c.filter_width=1.31
    if args.preset=='proxy':
        c.samples=args.samples
        r.image_settings.color_depth='8'
        c.transparent_max_bounces=14
    r.image_settings.compression=22
    r.use_persistent_data=True
    S.render.fps=FPS;S.render.fps_base=1.
    S.render.use_sequencer=False
    info('profile',args.preset,c.device,c.samples,r.resolution_x,r.resolution_y,c.adaptive_min_samples,round(c.adaptive_threshold,6),'vol',c.volume_bounces,round(c.volume_step_rate,4),c.max_bounces,'shutter',round(r.motion_blur_shutter,4),r.image_settings.color_depth)
def write(S):
    if not args.write:return
    path=args.write.resolve()
    assert path.parent==JOB and path.name!='Plate.blend' and path.suffix=='.blend'
    S.frame_set(1002);S.render.filepath='//renders/Nocturne_'
    for im in bpy.data.images:
        if im.users and im.source=='FILE' and im.filepath and not im.packed_file:
            fp=Path(bpy.path.abspath(im.filepath)).resolve()
            if fp.parent==JOB/'source'/'cast':
                im.pack()
                im.filepath_raw='//source/cast/'+fp.name
                assert im.packed_file
    S.render.use_persistent_data=False
    S.render.use_sequencer=False
    bpy.context.preferences.filepaths.save_version=0
    region=S.render.use_border
    S.render.use_border=False
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
    S.render.use_border=region
    S.render.use_persistent_data=True
    info('wrote',path.name,path.stat().st_size)
def packed_sound(S):
    wav=JOB/'sound'/'Nocturne_source.wav'
    if not wav.is_file():raise FileNotFoundError(wav)
    if S.sequence_editor:
        for clip in list(S.sequence_editor.strips):S.sequence_editor.strips.remove(clip)
    # Deleting the strip alone keeps a zero-user cached sound of the same
    # name in the rig. Blender would load the original six seconds from RAM.
    for old in list(bpy.data.sounds):
        if old.users==0 and Path(bpy.path.abspath(old.filepath)).name==wav.name:
            bpy.data.sounds.remove(old)
    ed=S.sequence_editor_create()
    a=ed.strips.new_sound('NOCTURNE     /     The Last Mark',str(wav),channel=1,frame_start=1)
    a.sound.pack();a.sound.filepath='//sound/Nocturne_source.wav'
    S.render.use_sequencer=False;S.sync_mode='AUDIO_SYNC'
    assert a.duration==N and a.sound.packed_file and a.sound.packed_file.size==wav.stat().st_size
    info('sound',a.duration,a.sound.packed_file.size)
def frames():
    done=set()
    for field in filter(None,args.frames.split(',')):
        p=list(map(int,field.split('-')))
        assert 1<=p[0]<=p[-1]<=N and len(p)<=2
        for i in range(p[0],p[-1]+1):
            if i in done:raise ValueError(i)
            yield i
            done.add(i)
def is_ok(f,S):
    with f.open('rb') as stream:
        b=stream.read(29);stream.seek(-8,2);end=stream.read()
    r=S.render
    return (b[0:8]==b'\x89PNG\r\n\x1a\n' and end==b'IEND\xaeB\x60\x82'
            and struct.unpack('>IIBB',b[16:26])==(r.resolution_x,r.resolution_y,int(r.image_settings.color_depth),2))
def render(S):
    for frame in frames():
        file=args.dest/('%s_%04d.png'%(args.name,frame))
        if args.resume and file.is_file():
            if not is_ok(file,S):raise RuntimeError('Invalid previous frame: '+str(file))
            continue
        S.frame_set(frame)
        if S.camera is None:raise RuntimeError('No camera at '+str(frame))
        t=time.monotonic()
        info('render',frame,S.camera.name)
        S.render.filepath=str(file)
        bpy.ops.render.render(write_still=True)
        if not args.crop and not is_ok(file,S):raise RuntimeError('Corrupt render: '+str(file))
        info('done',frame,round(time.monotonic()-t,3),file.stat().st_size)
def main():
    select()
    path=args.open.resolve() if args.open else JOB/('Plate.blend' if args.reset else 'Nocturne.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    S=bpy.context.scene
    info('loaded',path.name,bpy.app.version_string,len(S.objects))
    for vol in bpy.data.volumes:
        if vol.users and not Path(bpy.path.abspath(vol.filepath)).is_file():raise FileNotFoundError(vol.filepath)
    if args.reset:
        design(S,info)
        if not args.mute:packed_sound(S)
    if args.reset or args.lids:
        import tarsal
        tarsal.close(S)
        info('lid',sum('Tarsal closure' in k.key_blocks for k in bpy.data.shape_keys))
    if args.audit:
        import continuity
        continuity.audit(S,info,args)
    if args.inspect:
        import walk
        walk.inspect(S,info,args)
    profile(S)
    write(S)
    render(S)
main()

