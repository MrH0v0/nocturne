"""Independent full-frame comparison against the selected frame sequence and mix.
These values measure encoding drift, not the artistic quality of the shot.
"""
from pathlib import Path
import json,subprocess,tempfile,shutil,re,hashlib
from fractions import Fraction
import numpy as np

def hash_file(path):
    with path.open("rb") as r:return hashlib.file_digest(r,'sha256').hexdigest()

def pcm(p):
    b=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(p),
         '-vn','-map','0:a:0','-ar','48000','-ac','2','-f','f32le','-'])
    return np.frombuffer(b,dtype='<f4').reshape((-1,2)).astype('f8')

def compare(src,audio,dest,metadata):
    count=len(src)
    assert metadata['sha256']==hash_file(dest) and metadata['decoded_frames']==count
    vid=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_frames','-show_entries','frame=best_effort_timestamp:stream=time_base,pix_fmt,width,height',
        '-of','json',str(dest)]))
    fmt=vid['streams'][0];t=Fraction(fmt['time_base'])
    rows=vid['frames']
    assert len(rows)==count
    for k,v in enumerate(rows):assert t*int(v['best_effort_timestamp'])==Fraction(k,24),(k,v)
    assert fmt['width']==metadata['width'] and fmt['height']==metadata['height']
    pix=fmt['pix_fmt']
    assert pix==metadata['pixel_format']
    scale='scale=in_range=full:out_range=limited:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int:sws_dither=ed,format='+pix
    # Compare only after the same RGB-to-studio-range mapping as the film print.
    graph='[0:v]'+scale+',settb=1/24,setpts=N[ref];[1:v]settb=1/24,setpts=N[copy];[copy][ref]ssim=stats_file=compare.dat:shortest=1:repeatlast=0[out]'
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-f','image2pipe','-framerate','24','-c:v','png','-i','pipe:0',
        '-threads','3','-i',str(dest.resolve()),'-filter_complex_threads','3','-filter_complex',graph,'-map','[out]','-an','-f','null','-']
    with tempfile.TemporaryDirectory(dir=dest.parent,prefix='check_') as wd:
        with subprocess.Popen(cmd,stdin=subprocess.PIPE,cwd=wd) as proc:
            for path in src:
                with path.open('rb') as f:shutil.copyfileobj(f,proc.stdin,1<<20)
            proc.stdin.close()
            if proc.wait():raise RuntimeError('SSIM decoding error')
        lines=(Path(wd)/'compare.dat').read_text(encoding='ascii').splitlines()
    scores=[]
    for f,l in enumerate(lines,1):
        values=dict(re.findall(r'(\w+):([-0-9.]+)',l))
        assert int(values['n'])==f
        scores.append([float(values[k]) for k in ('Y','U','V','All')])
    z=np.array(scores)
    assert z.shape==(count,4) and np.isfinite(z).all()
    assert z[:,3].min()>.935,(z[:,3].min(),1+z[:,3].argmin())
    ref=pcm(audio);render=pcm(dest)
    n=count*2000
    assert len(ref)==n and n<=len(render)<n+1025
    wave=render[:n]
    corr=[];err=[]
    for left,right in zip(wave.T,ref.T):
        corr.append(float(np.corrcoef(left,right)[0,1]))
        err.append(float(np.sqrt(np.mean((left-right)**2))))
    assert min(corr)>.989,(corr,err)
    if dest.suffix.lower()=='.mov':assert max(err)<2e-7,err
    stats=dict(presentation_timestamps_checked=count,all_at_24fps=True,
        samples_compared_per_channel=n,audio_timeline_correlation=corr,audio_rms_difference=err,
        ssim_min_frame=int(np.argmin(z[:,3]))+1,ssim_min=float(z[:,3].min()),ssim_average=float(z[:,3].mean()),
        ssim_planes=['Y','U','V','All'],ssim_each_frame=scores)
    print(dest.name,'SSIM min %.6f avg %.6f; channel correlations %.7f %.7f'%(stats['ssim_min'],stats['ssim_average'],*corr),flush=True)
    return stats
