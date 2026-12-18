"""Validate the cut samples and the actual Blender mixdown against their source.
This is a read-only test of source files. Writes results only to the test directory.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path
import numpy as np

def sha(p):
    with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def pcm(p):
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(p),
        '-vn','-ar','48000','-ac','2','-f','f32le','-'])
    return np.frombuffer(raw,dtype='<f4').reshape(-1,2)
def rgb_cmd(p):
    return ['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-i',str(p),'-filter_threads','2','-an']
def plane(p):
    raw=subprocess.check_output(rgb_cmd(p)+['-pix_fmt','rgb24','-f','rawvideo','-'])
    return np.frombuffer(raw,dtype=np.uint8).reshape(1296,2880,3)
def measure(a,b):
    d=a.astype('f')-b
    field=d.mean(axis=(0,1),dtype='d')
    raw=float(np.mean(abs(d)))
    d-=field.astype('f')
    return raw,float(np.sqrt(np.mean(d*d,dtype='d')))
def stamp(text):
    hh,mm,ss,ff=map(int,text.split(':'))
    assert hh==0 and 0<=mm<60 and 0<=ss<60 and 0<=ff<24
    return (mm*60+ss)*24+ff
def check(root,renders,quick=False):
    data=json.loads((renders/'session.json').read_text(encoding='utf8'))
    assert data['start']==1 and data['stop']==1056
    names=data['assets']
    for name,signature in names.items():
        src=(root/name).resolve()
        assert root in src.parents and sha(src)==signature,src
    film=next(q for q in names if q.lower().endswith(('.mp4','.mov')))
    assert len(data['movie'])==7 and len(data['audio'])==8 and data['audio'][-1][-1]
    if not quick:
        assert len(data['frames'])==52 and len(data['markers'])==11
        assert set(data['frames'])>={217,219,241,251,261,281,300,887,888,910,932,970,1003,1035}
        edl=(root/'Nocturne_Reprise.edl').read_text('ascii').splitlines()
        items=[v.split() for v in edl if v and v[0].isdigit()]
        assert len(items)==7 and edl.count('* FROM CLIP NAME: Nocturne_Reprise.mov')==7
        for i,(row,(_,start,end)) in enumerate(zip(items,data['movie']),1):
            assert int(row[0])==i and row[1:4]==['NCTRNE','V','C']
            assert list(map(stamp,row[4:]))==[start-1,end,start-1,end]
    reference=pcm(root/'sound'/'Nocturne_Reprise.wav')
    test=pcm(renders/'recovered.wav')
    assert len(reference)==2112000 and len(reference)<=len(test)<len(reference)+1024
    diff=reference-test[:len(reference)]
    data['audio_samples_checked_per_channel']=len(reference)
    data['mixdown_extra_samples']=len(test)-len(reference)
    data['peak_difference']=float(np.max(abs(diff)))
    data['rms_difference']=float(np.sqrt(np.mean(diff**2)))
    assert data['peak_difference']<1.e-6,(data['peak_difference'],data['rms_difference'])
    frames=data['frames']
    ids=sorted({i for f in frames for i in [f-1,f,f+1] if 1<=i<=1056})
    assert all(f in frames and f-1 in frames for f in data['cuts'][1:]) or quick
    # Preserve all sampled frames and neighbours while keeping the FFmpeg
    # expression shallow. Consecutive selections form closed, zero-based runs.
    runs=[]
    for i in ids:
        if runs and runs[-1][1]+1==i-1:runs[-1][1]=i-1
        else:runs.append([i-1,i-1])
    assert [i+1 for a,b in runs for i in range(a,b+1)]==ids
    terms=[f'between(n\\,{a}\\,{b})' for a,b in runs]
    while len(terms)>1:
        terms=['('+'+'.join(terms[i:i+2])+')' for i in range(0,len(terms),2)]
    vf='select='+terms[0]+',scale=in_color_matrix=bt709:flags=bilinear,format=rgb24'
    cmd=rgb_cmd(root/film)+['-vf',vf,'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
    tests=[];buffer={}
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as pipe:
        for i in ids:
            raw=pipe.stdout.read(2880*1296*3)
            assert len(raw)==2880*1296*3,i
            buffer[i]=np.frombuffer(raw,dtype=np.uint8).reshape(1296,2880,3)
            for f in ((i-1,i) if i==1056 else (i-1,)):
                if f not in frames:continue
                output=plane(renders/f'shot_{f:04d}.png')
                rawdiff,rms=measure(output,buffer[f])
                near={str(g):measure(output,buffer[g])[1] for g in [f-1,f+1] if g in buffer}
                tests.append({'frame':f,'absolute_difference':rawdiff,'centered_rms':rms,'adjacent':near})
            for k in list(buffer):
                if k<=i-2:del buffer[k]
        assert not pipe.stdout.read(1) and pipe.wait()==0
    data['comparison']=tests
    data['max_absolute_mean']=max(x['absolute_difference'] for x in tests)
    data['max_rms']=max(x['centered_rms'] for x in tests)
    data['wrong_nearest']=[x['frame'] for x in tests if x['centered_rms']>=min(x['adjacent'].values())]
    out=renders/'verified.json'
    out.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf8')
    print('Verified timing',len(data['movie']),'shots,',len(tests),'native checks, max mean/rms',data['max_absolute_mean'],data['max_rms'])
    print('Closer to neighbour',data['wrong_nearest'],'audio peak difference',data['peak_difference'],'extra samples',data['mixdown_extra_samples'])
    assert [x['frame'] for x in tests]==frames
    assert not data['wrong_nearest'] and data['max_absolute_mean']<3 and data['max_rms']<3.5
    return data

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2])
    cli.add_argument('--renders',type=Path,required=True)
    cli.add_argument('--short',action='store_true')
    args=cli.parse_args()
    check(args.root.resolve(),args.renders.resolve(),args.short)
