"""Preserve the H.264 stream and provide three selectable lossless soundtracks."""
import argparse, hashlib, json, subprocess, tempfile
from pathlib import Path
import numpy as np

HOME=Path(__file__).resolve().parents[2]
CHAPTERS=[(1,'刻痕'),(85,'追猎'),(217,'抬眼'),(301,'倒悬'),(421,'对视'),
          (541,'倒影'),(605,'异瞳'),(685,'遮面'),(745,'翼膜'),(821,'闭眼'),(853,'破云')]
TRACKS=['01   耳机 · Binaural', '02   扬声器 · Stereo', '03   环绕 · 5.1']
N=2112000

def sha(file):
    with file.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()

def get(cmd):
    return subprocess.check_output([str(x) for x in cmd])

def inspect(path):
    result=get(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters',
                '-print_format','json',path])
    return json.loads(result)

def mux(video,stereo,space,dest):
    assert dest.suffix.lower()=='.mkv' and not dest.exists()
    dest.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        p=Path(temp)/'marks.ffmeta'
        cues=[';FFMETADATA1']
        for j,(f,title) in enumerate(CHAPTERS):
            end=CHAPTERS[j+1][0] if j+1<len(CHAPTERS) else 1057
            cues+=['[CHAPTER]','TIMEBASE=1/24','START='+str(f-1),'END='+str(end-1),'title='+title]
        p.write_text('\n'.join(cues)+'\n',encoding='utf8')
        cmd=['ffmpeg','-nostdin','-v','error','-n','-i',video,'-i',space/'Nocturne_Headphones.wav',
             '-i',stereo,'-i',space/'Nocturne_51.wav','-f','ffmetadata','-i',p,
             '-map','0:v','-map','1:a','-map','2:a','-map','3:a','-map_metadata','-1','-map_chapters','4',
             '-c:v','copy','-c:a','flac','-threads:a','2','-compression_level','8','-sample_fmt:a','s32',
             '-metadata','title=NOCTURNE    /    最后一道刻痕',
             '-metadata','comment=Headphones with KEMAR HRTF by Bill Gardner and Keith Martin, MIT Media Laboratory, 1994.']
        for i,t in enumerate(TRACKS):
            cmd+=['-metadata:s:a:'+str(i),'title='+t,'-disposition:a:'+str(i),'default' if i==0 else '0']
        for i,(_,title) in enumerate(CHAPTERS):
            cmd+=['-metadata:c:'+str(i),'title='+title]
        subprocess.run(cmd+[dest],check=True)

def decode(p,stream=0,n=2):
    pcm=get(['ffmpeg','-nostdin','-v','error','-xerror','-i',p,'-map',f'0:a:{stream}',
             '-vn','-f','f32le','-'])
    data=np.frombuffer(pcm,dtype='<f4').reshape((-1,n))
    assert data.shape==(N,n) and np.isfinite(data).all()
    return data

def frames(movie):
    cmd=['ffmpeg','-nostdin','-loglevel','error','-xerror','-threads','3','-i',movie,
        '-an','-fps_mode','passthrough','-f','framehash','-hash','sha256','-']
    hashes=[row.split(',')[-1].strip() for row in get(cmd).decode('ascii').splitlines()
            if row and not row.startswith('#')]
    assert len(hashes)==len(set(hashes))==1056
    return hashes

def verify(video,stereo,space,dest):
    obj=inspect(dest)
    assert len(obj['streams'])==4
    v,*a=obj['streams']
    assert v['codec_name']=='h264' and v['width']==2880 and v['height']==1296 and v['avg_frame_rate']=='24/1'
    assert abs(float(obj['format']['duration'])-44)<.001
    assert [t['tags']['title'] for t in obj['chapters']]==[n for f,n in CHAPTERS]
    for j,entry in enumerate(obj['chapters']):
        err=abs(float(entry['start_time'])-(CHAPTERS[j][0]-1)/24)
        assert err<.00051
    shown=get(['ffprobe','-v','error','-select_streams','v:0','-show_frames',
               '-show_entries','frame=best_effort_timestamp_time','-of','json',dest])
    pts=[float(f['best_effort_timestamp_time']) for f in json.loads(shown)['frames']]
    assert len(pts)==1056
    maxerr=max(abs(x-i/24.) for i,x in enumerate(pts))
    assert maxerr<.00051
    ref=frames(video)
    assert frames(dest)==ref
    report=dict(source=sha(video),film=sha(dest),video_matching_frames=len(ref),max_timestamp_error=maxerr,
                frame_digest=hashlib.sha256(''.join(ref).encode()).hexdigest(),chapters=CHAPTERS,sound=[])
    for i,(stream,wave) in enumerate(zip(a,[space/'Nocturne_Headphones.wav',stereo,space/'Nocturne_51.wav'])):
        n=6 if i==2 else 2
        assert stream['codec_name']=='flac' and int(stream['bits_per_raw_sample'])==24
        assert int(stream['sample_rate'])==48000 and stream['channels']==n
        assert stream['channel_layout']==('5.1' if i==2 else 'stereo') and float(stream['start_time'])==0
        assert stream['tags']['title']==TRACKS[i] and stream['disposition']['default']==int(i==0)
        decoded=decode(dest,i,n)
        original=decode(wave,n=n)
        err=float(abs(decoded-original).max())
        assert err<1.3e-7 and (i==1 or err==0.)
        report['sound'].append(dict(name=TRACKS[i],channels=n,sha256=sha(wave),
            decoded_peak_difference=err,samples=len(decoded),layout=stream['channel_layout']))
        del decoded,original
    return report

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--movie',type=Path,default=HOME/'Nocturne_Reprise.mp4')
    cli.add_argument('--stereo',type=Path,default=HOME/'sound/Nocturne_Reprise.wav')
    cli.add_argument('--space',type=Path,default=HOME/'sound/space')
    cli.add_argument('--verify-only',action='store_true')
    cli.add_argument('out',type=Path)
    q=cli.parse_args()
    args=q.movie,q.stereo,q.space,q.out
    if not q.verify_only:mux(*args)
    stats=verify(*args)
    print(json.dumps(stats,ensure_ascii=False),flush=True)
    if not q.verify_only:
        with q.out.with_suffix('.json').open('x',encoding='utf8') as file:
            json.dump(stats,file,ensure_ascii=False,allow_nan=False,indent=2)
