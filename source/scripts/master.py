"""Assemble a 44 second camera render. Only FFmpeg decodes and encodes pictures.
This script enumerates and verifies the source PNGs, muxes audio, and checks the result.
No rescaling, interpolation, speed changes, display burn-ins or replacement stills.
"""
from pathlib import Path
import hashlib,argparse,json,struct,subprocess,shutil
from fractions import Fraction
import numpy as np
FPS=24
TITLE='NOCTURNE / The Last Mark'
ASPECT=(20,9)
COUNT=1056
LENGTH=COUNT/FPS
CUTS={85,217,301,421,541,605,685,745,853}
STARTS=[1]+sorted(CUTS)
def index_frames(folders,base):
    catalog={}
    for folder in folders:
        if not folder.is_dir():raise FileNotFoundError(str(folder))
        for i in folder.glob(base+'_????.png'):
            k=int(i.stem.split('_')[-1])
            if k in catalog:raise RuntimeError('More than one source for frame '+str(k))
            catalog[k]=i
    diff=set(catalog)^set(range(1,1+COUNT))
    if diff:raise RuntimeError('Wrong frame set: '+str(sorted(diff)[:25]))
    return [catalog[i] for i in range(1,COUNT+1)]

def retakes(src,runs,base):
    # Preserve every source frame, including superseded takes. Replacements
    # must be explicitly indexed with no gaps and may not overlap each other.
    selected=list(src)
    replaced=set()
    for first,last,folder in runs or []:
        first,last=int(first),int(last)
        if not 1<=first<=last<=len(src):raise ValueError('Invalid range for a take')
        if replaced.intersection(range(first,last+1)):raise ValueError('Overlapping takes')
        for i in range(first,last+1):
            fp=Path(folder)/(base+'_%04d.png'%i)
            if not fp.is_file():raise FileNotFoundError(fp)
            if digest(fp)==digest(src[i-1]):raise ValueError(f'Identical take {i}')
            selected[i-1]=fp;replaced.add(i)
    return selected

def from_cache(cache,runs,proof):
    """Read untouched frames directly from the release cache. New takes are explicit."""
    import originals
    if not cache.is_dir():raise NotADirectoryError(cache)
    original=json.loads(proof.read_text(encoding='utf-8'))
    if (original['width'],original['height'],original['picture_cuts'])!=(2880,1296,sorted(CUTS)):
        raise ValueError('Expected the release cut at 2880 x 1296')
    new={}
    for first,last,folder in runs:
        first,last=int(first),int(last)
        if not 1<=first<=last<=COUNT:raise ValueError('Invalid range for a take')
        for i in range(first,last+1):
            if i in new:raise ValueError('Overlapping takes at frame '+str(i))
            src=Path(folder)/f'take_{i:04d}.png'
            if not src.is_file():raise FileNotFoundError(src)
            new[i]=src
    changed=[i for i in sorted(new) if digest(new[i])!=original['source_sha256'][i-1]]
    if new and not changed:raise ValueError('No replacement differs from the released film')
    keep=[i for i in range(1,COUNT+1) if i not in new]
    old=originals.lookup(cache,keep,proof)
    return [new[i] if i in new else old[i][0] for i in range(1,COUNT+1)],changed

def probe(path):
    cmd=['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(path)]
    return json.loads(subprocess.check_output(cmd))
def digest(f):
    with f.open('rb') as st:return hashlib.file_digest(st,'sha256').hexdigest()
def inspect(frames):
    assert len(frames)==COUNT
    sig=b'\x89PNG\r\n\x1a\n'
    first=None
    sizes=[];hashes=[]
    for j,f in enumerate(frames,1):
        with f.open('rb') as r:
            b=r.read(29);r.seek(-8,2);tail=r.read()
        if not (b.startswith(sig) and tail==b'IEND\xaeB\x60\x82'):raise ValueError('PNG damaged: '+f.name)
        width,height,depth,mode=struct.unpack('>IIBB',b[16:26])
        dim=(width,height,depth,mode)
        if not first:first=dim
        if dim!=first or depth!=16 or mode!=2 or height*ASPECT[0]!=width*ASPECT[1]:raise ValueError((j,dim,first))
        sizes.append(f.stat().st_size)
        hashes.append(digest(f))
    if len(set(hashes))!=COUNT:raise ValueError('One or more duplicate rendered frames')
    return dict(width=width,height=height,source_bit_depth=depth,source_bytes=sum(sizes),frames=COUNT,unique_frames=len(set(hashes)),source_sha256=hashes)
def call(cmd):
    print(' '.join(str(s) for s in cmd),flush=True)
    subprocess.run(list(map(str,cmd)),check=True)
def stream_encode(args,frames):
    print(' '.join(map(str,args)),flush=True)
    # Feed frames as their original PNG bitstreams. Multiple spools can be read
    # sequentially without creating a second copy of the 16-bit source material.
    with subprocess.Popen(list(map(str,args)),stdin=subprocess.PIPE) as proc:
        for x in frames:
            with x.open('rb') as r:shutil.copyfileobj(r,proc.stdin,1<<20)
        proc.stdin.close()
        status=proc.wait()
        if status:raise RuntimeError('FFmpeg returned '+str(status))
def assemble(src,audio,dest,mov=False):
    pix='yuv422p10le' if mov else 'yuv420p'
    # Preserve the display-referred AgX grade. Map the rendered RGB to studio
    # range with the 709 luma/chroma matrix, then set the video frame metadata
    # explicitly. Some encoders otherwise propagate the PNG's sRGB tag into VUI.
    vf=('scale=in_range=full:out_range=limited:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int:sws_dither=ed,format='+pix+
        ',setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
    args=['ffmpeg','-nostdin','-y','-loglevel','error','-xerror','-threads','4','-f','image2pipe','-framerate',str(FPS),'-c:v','png','-i','pipe:0','-i',audio,
          '-filter_threads','4','-map','0:v:0','-map','1:a:0','-t',str(LENGTH),'-vf',vf,
          '-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-threads:v','6','-pix_fmt',pix,
          '-ar','48000','-ac','2','-metadata',f'title={TITLE}','-metadata',f'comment={LENGTH:g}s / {FPS}fps / {COUNT} original Blender Cycles frames']
    if mov:
        args+=['-c:v','prores_ks','-profile:v','3','-c:a','pcm_s24le','-movflags','+write_colr']
    else:
        args+=['-c:v','libx264','-crf','12','-preset','slow','-profile:v','high','-g','24',
               '-force_key_frames',','.join('%.8f'%((x-1)/FPS) for x in STARTS),'-c:a','aac','-b:a','320k','-movflags','+faststart+write_colr']
    stream_encode(args+[dest],src)
def check(dest,source):
    obj=probe(dest)
    assert len(obj['streams'])==2
    video,track=obj['streams']
    assert video['codec_type']=='video' and track['codec_type']=='audio'
    assert int(video['nb_read_frames'])==COUNT and Fraction(video['avg_frame_rate'])==FPS
    assert video['width']==source['width'] and video['height']==source['height']
    assert abs(float(video['duration'])-LENGTH)<1.e-5 and abs(float(track['duration'])-LENGTH)<.0001
    assert video['color_space']=='bt709' and video['color_transfer']=='bt709'
    assert video['color_primaries']=='bt709' and video['pix_fmt']==('yuv422p10le' if dest.suffix=='.mov' else 'yuv420p')
    assert int(track['sample_rate'])==48000 and int(track['channels'])==2
    call(['ffmpeg','-nostdin','-threads','4','-loglevel','error','-xerror','-i',dest,'-map','0','-f','null','-'])
    scan_h=round(240*ASPECT[1]/ASPECT[0])
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','4','-i',str(dest),
                    '-filter_threads','3','-vf',f'scale=240:{scan_h}:flags=area,format=gray','-an','-f','rawvideo','-'])
    imgs=np.frombuffer(raw,dtype=np.uint8).reshape((COUNT,scan_h,240)).astype('f')
    mean=imgs.mean((1,2))
    delta=np.abs(np.diff(imgs,axis=0)).mean((1,2))
    if np.min(mean)<=1. or np.max(mean)>=254.5:raise ValueError('Entirely blank picture')
    if np.min(delta)<.04:raise ValueError('Frozen frame at '+str(np.argmin(delta)+2))
    audio=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-i',str(dest),
                               '-vn','-ar','48000','-ac','2','-f','f32le','-'])
    wave=np.frombuffer(audio,dtype='<f4').reshape((-1,2))
    assert SR*LENGTH-8<=wave.shape[0]<SR*LENGTH+1025 and np.isfinite(wave).all()
    rms=float(np.sqrt(np.mean(wave**2)));peak=float(np.max(np.abs(wave)))
    assert .025<rms<.4 and .1<peak<1.
    return dict(file=dest.name,sha256=digest(dest),bytes=dest.stat().st_size,codec=video['codec_name'],pixel_format=video['pix_fmt'],
        fps=video['avg_frame_rate'],duration_s=float(video['duration']),decoded_frames=int(video['nb_read_frames']),
        width=video['width'],height=video['height'],audio_codec=track['codec_name'],audio_duration_s=float(track['duration']),
        audio_peak_dbfs=round(20*np.log10(peak),2),audio_rms_dbfs=round(20*np.log10(rms),2),decode_status='ok',
        brightest_frame=int(np.argmax(mean)+1),darkest_frame=int(np.argmin(mean)+1),
        frames_to_review=[int(i+2) for i in np.argsort(-delta) if i+2 not in CUTS][:14],
        means=[round(float(x),2) for x in mean],temporal_mad=[round(float(x),3) for x in delta])
SR=48000
def main():
    global TITLE,ASPECT,COUNT,LENGTH,CUTS,STARTS
    a=argparse.ArgumentParser()
    a.add_argument('folder',type=Path)
    a.add_argument('prefix')
    a.add_argument('audio',type=Path)
    a.add_argument('output',type=Path)
    a.add_argument('--mov',action='store_true')
    a.add_argument('--verify-only',action='store_true')
    a.add_argument('--additional',action='append',type=Path,default=[])
    a.add_argument('--replace',nargs=3,action='append',metavar=('FIRST','LAST','FOLDER'))
    a.add_argument('--proof',action='store_true',help='Compare every video frame to its source and measure audio alignment.')
    a.add_argument('--portraits',action='store_true',help='Assemble the 14s 16:9 portrait room instead of the 44s film.')
    a.add_argument('--eye-cut',action='store_true',help='44s shot continuity edit, reverse angle at frame 821')
    a.add_argument('--from-cache',action='store_true',help='Use the original cache and the packaged qa/master.json for unchanged frames')
    q=a.parse_args()
    if q.from_cache:
        if q.additional or q.portraits or q.prefix!='take':a.error('The cache uses the 44s cut, prefix take and no --additional')
        if q.output.suffix:a.error('Use a new output stem without a file extension')
        if not q.verify_only:
            for ext in ('.mp4','.mov','.json'):
                target=q.output.with_suffix(ext)
                if target.exists() or target.is_symlink():raise FileExistsError(target)
        q.eye_cut=True
    if q.eye_cut:
        if q.portraits:raise ValueError('The reverse shot is in the main film only')
        CUTS={217,301,541,605,821,853}
        STARTS=[1,85,217,301,421,541,605,685,745,821,853]
    if q.portraits:
        TITLE='NOCTURNE / Portraits'
        ASPECT=(16,9)
        COUNT=336
        LENGTH=COUNT/FPS
        CUTS={97,169,241,289}
        STARTS=[1]+sorted(CUTS)
    q.output.parent.mkdir(exist_ok=True,parents=True)
    if q.from_cache:
        original_proof=Path(__file__).resolve().parents[2]/'qa'/'master.json'
        frames,changed=from_cache(q.folder,q.replace or [],original_proof)
    else:
        frames=index_frames([q.folder]+q.additional,q.prefix)
        frames=retakes(frames,q.replace,q.prefix)
    source=inspect(frames)
    if q.from_cache:
        if (source['width'],source['height'])!=(2880,1296):raise ValueError('Expected 2880 x 1296')
        source['base_manifest_sha256']=digest(original_proof)
        source['changed_frames']=changed
        print('Changed frames compared with the released film:',len(changed),flush=True)
    source['chapters']=STARTS
    source['picture_cuts']=sorted(CUTS)
    source['alternate_ranges']=[[int(start),int(end)] for start,end,_ in q.replace or []]
    source['audio_sha256']=digest(q.audio)
    print('Source',source['width'],source['height'],source['unique_frames'],'different frames',flush=True)
    for suffix in (['.mp4','.mov'] if q.mov else ['.mp4']):
        film=q.output.with_suffix(suffix)
        if not q.verify_only:assemble(frames,q.audio,film,suffix=='.mov')
        result=check(film,source)
        if q.proof:
            import fidelity
            result['comparison']=fidelity.compare(frames,q.audio,film,result)
        source[suffix[1:]]=result
        print({k:v for k,v in result.items() if k not in ('means','temporal_mad','comparison')},flush=True)
        if not (q.from_cache and q.verify_only):
            q.output.with_suffix('.json').write_text(json.dumps(source,indent=2,ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':main()
