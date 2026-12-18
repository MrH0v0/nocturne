"""Rebuild or test the editable, portable NOCTURNE sequence.
Use in Blender background mode with --factory-startup and --disable-autoexec.
Pass -- --root <extracted project> --video Nocturne_Reprise.mov --write NewCut.blend
The published timeline takes its picture from the MP4, its audio from seven WAVs.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
import bpy

N=1056
CUTS=[1,217,301,541,605,821,853,1057]
NAMES=['追猎','抬眼','倒悬与对视','面罩映像','异瞳与幻视','最后一眼','破云']
MARKERS={1:'刻痕',85:'追猎',217:'抬眼',301:'倒悬',421:'对视',541:'映像',
         605:'异瞳',685:'合掌',745:'幻视',821:'最后一眼',853:'破云'}
TRACKS=[('01_Flight','风与飞龙'),('02_Thunder','雷声'),('03_Acrylic','雨水与回波'),
        ('04_Breath','呼吸与心跳'),('05_Mirage','幻听'),('06_Choir_and_strings','弦乐与人声'),('07_Marks','刻痕与打击乐')]
REVIEW_FRAMES=[1,56,57,84,85,156,216,217,219,241,251,261,281,300,301,393,420,421,444,445,505,540,541,
               579,604,605,614,684,685,716,744,745,794,820,821,836,844,852,853,885,887,888,910,932,939,970,1002,1003,1004,1035,1048,1056]

def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def configure(s):
    r=s.render
    s.name='NOCTURNE   /   最后一道刻痕'
    s.frame_start=1;s.frame_end=N;s.frame_step=1
    r.resolution_x=2880;r.resolution_y=1296;r.resolution_percentage=100
    r.pixel_aspect_x=1.;r.pixel_aspect_y=1.;r.fps=24;r.fps_base=1.
    r.use_sequencer=True;r.use_stamp=False;r.dither_intensity=0.
    r.use_file_extension=True;r.use_overwrite=False
    r.image_settings.media_type='VIDEO'
    r.image_settings.file_format='FFMPEG'
    r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264'
    r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
    r.ffmpeg.gopsize=24
    r.ffmpeg.audio_codec='AAC';r.ffmpeg.audio_bitrate=320
    r.ffmpeg.audio_mixrate=48000;r.ffmpeg.audio_channels='STEREO'
    r.filepath='//exports/Nocturne_Edit_'
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.view_settings.exposure=0.;s.view_settings.gamma=1.
    s.sequencer_colorspace_settings.name='sRGB'
    s.use_audio=True;s.audio_volume=1.
    s.sync_mode='AUDIO_SYNC';s.use_audio_scrub=False
    s['Cut']='1–1056   /   24 fps   /   seven shots and eleven cues'
    s['Sound']='Seven dubs live, stereo reference muted. Never enable both at once.'
    s['Reference']='按 Shift 和左方向键回到开头。七条声音分轨已开启，请勿同时播放第 9 轨。'

def timecode(n):
    assert n>=0
    return f'{n//86400:02d}:{(n//1440)%60:02d}:{(n//24)%60:02d}:{n%24:02d}'

def edl(video):
    parts=['TITLE: NOCTURNE - THE LAST MARK','FCM: NON-DROP FRAME','']
    for n,(first,end) in enumerate(zip(CUTS,CUTS[1:]),1):
        pair=timecode(first-1)+' '+timecode(end-1)
        parts.append(f'{n:03d}  NCTRNE   V     C        {pair} {pair}')
        parts.append('* FROM CLIP NAME: '+video)
        parts.append('')
    return '\r\n'.join(parts)+'\r\n'

def studio_ui(s):
    # Store the actual timeline, reference mix and notes in the startup layout.
    active=bpy.context.workspace
    active.name='NOCTURNE'
    a=max([x for x in bpy.context.screen.areas if x.type=='VIEW_3D'],key=lambda x:x.width*x.height)
    a.type='SEQUENCE_EDITOR'
    v=a.spaces.active
    v.view_type='SEQUENCER_PREVIEW'
    v.use_zoom_to_fit=True
    v.show_seconds=True
    v.show_region_channels=True
    v.show_region_ui=False
    v.timeline_overlay.show_strip_name=True
    v.timeline_overlay.show_strip_source=False
    v.timeline_overlay.show_strip_duration=True
    v.timeline_overlay.show_strip_tag_color=True
    v.timeline_overlay.show_thumbnails=True
    v.timeline_overlay.show_strip_offset=False
    area=next((t for t in bpy.context.screen.areas if t.type=='PROPERTIES'),None)
    if area:
        area.type='TEXT_EDITOR'
        editor=area.spaces.active
        editor.text=bpy.data.texts.new('从这里开始.txt')
        editor.show_line_numbers=False;editor.show_word_wrap=True;editor.font_size=14
        editor.text.write("""最后一道刻痕

44 秒    24 帧/秒
7 个镜头    11 个标记

当前停在倒悬的瞬间。
Shift + ← 回片头
空格 播放或暂停
←  → 逐帧浏览
Home 看整条时间线
鼠标放在要操作的区域内。

01    画面
每个镜头可独立剪短或移动。
画面条不含声音。

09    混音参考，已静音
02–08 成片声音分轨
默认相加就是成片声音。
听参考时先静音七条分轨。

关键位置
0156   飞龙在雷光里张翼
0505   看见倒悬的眼睛
0604   玻璃上映着手
0605   视线相接
0821   切回屠龙者
0852   反光
0853   云隙
1002   破云

另存副本后再编辑。
成片导出目录为 exports。
""")
        editor.text.cursor_set(0,character=0)
        editor.top=0
    area=next((t for t in bpy.context.screen.areas if t.type=='OUTLINER'),None)
    if area:
        area.type='SEQUENCE_EDITOR'
        area.spaces.active.view_type='PREVIEW'
        area.spaces.active.display_mode='WAVEFORM'
        area.spaces.active.show_region_ui=False
    # The first visible channel stays the picture strip on small screens.
    # Fitting the editor interactively is always available with Home.
    bpy.context.preferences.filepaths.save_version=0

def assemble(root,video,output):
    scene=bpy.context.scene
    if bpy.data.filepath or scene.timeline_markers or (scene.sequence_editor and len(scene.sequence_editor.strips)):
        raise RuntimeError('Use an empty factory startup in a background Blender session.')
    assert output.parent==root and not output.exists() and output.suffix=='.blend'
    assert video.parent==root and video.is_file()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o,do_unlink=True)
    configure(scene)
    q=scene.sequence_editor_create()
    q.use_prefetch=False
    for i,(first,last,tag) in enumerate(zip(CUTS,CUTS[1:],[5,6,5,7,2,1,4])):
        st=q.strips.new_movie(f'{i+1:02d}    {NAMES[i]}',str(video),channel=9+i,frame_start=1,fit_method='ORIGINAL')
        assert st.duration==N and abs(st.fps-24.)<1.e-6,(st.duration,st.fps)
        st.left_handle_offset=first-1
        st.right_handle_offset=N+1-last
        st.channel=1
        st.color_tag='COLOR_%02d'%tag
        assert st.left_handle==first and st.right_handle==last and st.channel==1
        st.filepath='//'+video.name
        st.select=False
    for k,((file,label),tag) in enumerate(zip(TRACKS+[('Nocturne_Reprise','参考混音 · 静音')],[5,6,4,1,2,7,3,8]),2):
        src=('sound/dubs/' if k<9 else 'sound/')+file+'.wav'
        assert (root/src).is_file(),src
        clip=q.strips.new_sound(f'{k:02d}    {label}',str(root/src),channel=k,frame_start=1)
        assert clip.duration==N,(clip.duration,clip.sound.filepath)
        clip.sound.filepath='//'+src
        clip.volume=1.;clip.pan=0.;clip.show_waveform=True
        clip.mute=(k==9);clip.select=False;clip.color_tag='COLOR_%02d'%tag
        q.channels[k].name=label
    q.channels[1].name='画面'
    for f,name in MARKERS.items():scene.timeline_markers.new(name,frame=f)
    scene.frame_set(393)
    q.active_strip=next(o for o in q.strips if o.type=='MOVIE' and o.left_handle==301)
    studio_ui(scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True,relative_remap=False)
    assert output.is_file() and output.stat().st_size>1000
    print('Saved',output.name,output.stat().st_size,flush=True)

def verify(file,dest,short=False):
    dest.mkdir(parents=True,exist_ok=False)
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=True,use_scripts=False)
    s=bpy.context.scene;q=s.sequence_editor;r=s.render
    assert s.frame_current==393 and s.frame_end==N and r.fps==24 and r.use_sequencer
    assert r.resolution_x==2880 and r.resolution_y==1296 and r.resolution_percentage==100
    assert s.view_settings.view_transform=='Standard' and r.ffmpeg.audio_mixrate==48000
    assert {m.frame:m.name for m in s.timeline_markers}==MARKERS
    assert any(a.type=='SEQUENCE_EDITOR' and a.spaces.active.view_type=='SEQUENCER_PREVIEW' for a in bpy.context.screen.areas)
    mov=sorted((o for o in q.strips if o.type=='MOVIE'),key=lambda o:o.left_handle)
    sounds=sorted((o for o in q.strips if o.type=='SOUND'),key=lambda o:o.channel)
    assert len(mov)==7 and len(sounds)==8 and len(q.strips)==15
    report={'blend_sha256':digest(file),'cuts':CUTS[:-1],'movie':[],'audio':[],'start':s.frame_start,
            'stop':s.frame_end,'audio_enabled':s.use_audio,'markers':MARKERS,'assets':{}}
    def media(p):
        assert p.startswith('//') and '..' not in p,p
        path=Path(bpy.path.abspath(p)).resolve()
        assert file.parent in path.parents and path.is_file(),path
        # Blender may return Windows separators for sounds even when the
        # clip was saved with a portable path. Keep one key per actual file.
        rel=path.relative_to(file.parent).as_posix()
        if rel not in report['assets']:report['assets'][rel]=digest(path)
    for a,b,o in zip(CUTS,CUTS[1:],mov):
        media(o.filepath)
        assert not o.mute and o.channel==1 and (o.left_handle,o.right_handle)==(a,b)
        assert o.content_start==1 and o.left_handle_offset==a-1 and o.right_handle_offset==N-b+1
        assert abs(o.fps-24)<1.e-6 and len(o.elements)>0
        assert (o.elements[0].orig_width,o.elements[0].orig_height)==(2880,1296)
        report['movie'].append([o.name,o.left_handle,o.right_handle-1])
    for i,o in enumerate(sounds,2):
        media(o.sound.filepath)
        assert o.mute==(i==9) and o.channel==i and o.content_start==1 and o.duration==N
        assert o.volume==1. and o.pan==0.
        report['audio'].append([o.name,o.mute])
    assert len(report['assets'])==9
    assert all(sum(o.left_handle<=f<o.right_handle for o in mov)==1 for f in range(1,N+1))
    print('Timeline',len(mov),'clips',len(sounds),'audio',N,'frames',flush=True)
    bpy.ops.sound.mixdown(filepath=str(dest/'recovered.wav'),container='WAV',format='F32',codec='PCM',channels='STEREO',mixrate=48000,accuracy=1024)
    r.image_settings.media_type='IMAGE';r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=12
    r.resolution_percentage=100
    report['frames']=[216,217,604,605,1056] if short else REVIEW_FRAMES
    for f in report['frames']:
        s.frame_set(f)
        r.filepath=str(dest/f'shot_{f:04d}.png')
        bpy.ops.render.render(write_still=True,scene=s.name)
        assert Path(r.filepath).is_file()
    (dest/'session.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print('VSE test',len(report['frames']),'native samples, mixdown and timing OK',flush=True)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2])
    cli.add_argument('--video',default='Nocturne_Reprise.mp4')
    cli.add_argument('--write')
    cli.add_argument('--verify')
    cli.add_argument('--dest',type=Path)
    cli.add_argument('--short',action='store_true')
    cli.add_argument('--edl',action='store_true')
    opt=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    root=opt.root.resolve()
    if opt.write:assemble(root,(root/opt.video).resolve(),(root/opt.write).resolve())
    if opt.edl:
        with (root/'Nocturne_Reprise.edl').open('x',encoding='ascii',newline='') as f:f.write(edl('Nocturne_Reprise.mov'))
    if opt.verify:verify((root/opt.verify).resolve(),opt.dest.resolve(),opt.short)
