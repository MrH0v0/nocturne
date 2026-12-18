"""Measure the two visible sweeps on the encoded movie and the timing of a recurring pitch.
Only checks this cut and camera. Review the performance and colour in playback.
"""
import argparse,subprocess,json,hashlib
from pathlib import Path
import numpy as np

def grab(movie):
    frames={}
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-ss','9','-i',str(movie),
         '-filter_threads','1','-vf','scale=1440:648:flags=area,format=rgb24',
         '-an','-frames:v','84','-f','rawvideo','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as dec:
        for i in range(217,301):
            d=dec.stdout.read(1440*648*3)
            if len(d)!=1440*648*3:raise IOError('Missing frame '+str(i))
            frames[str(i)]=measure(np.frombuffer(d,dtype=np.uint8).reshape(648,1440,3),i)
        assert not dec.stdout.read(1) and dec.wait()==0
    return frames

def measure(x,i):
    h,w,_=x.shape
    frames=[217,230,245,262,280,300]
    u=np.interp(i,frames,[.435,.412,.382,.338,.285,.243])
    v=np.interp(i,frames,[.386,.403,.433,.498,.566,.681])
    cx,cy=round(u*w),round(v*h)
    r,g,b=np.moveaxis(x[cy-111:cy+112,cx-110:cx+111,:].astype('f'),-1,0)
    yy,xx=np.ogrid[-111:112,-110:111]
    # A generous oval tracks only the sweep, excluding the badge and the face.
    mask=((xx-3.)/99.)**2+(yy/108.)**2<1.
    amber=mask&(r>g*1.18)&(g>b*1.16)&(r>=96.)
    mint=mask&(g>r*1.12)&(g>b*1.042)&(g>78.)
    return dict(amber_pixels=int(amber.sum()),green_pixels=int(mint.sum()),
                amber_mass=round(float((r[amber]-b[amber]).sum()),2))

def pitch(samples,t):
    out=[]
    for f in t:
        n=round((f-1)*2000)
        y=samples[n+140:n+3940].astype('d')
        win=np.hanning(len(y))
        carrier=np.exp(-2j*np.pi*1174.6*np.arange(len(y))/48000)
        z=(win*carrier)@y*2./win.sum()
        out.append(dict(frame=f,local_tone_db=round(float(20*np.log10(max(1e-10,np.max(abs(z))))),3)))
    return out

def run(movie,dest,report):
    score=json.loads(report.read_text(encoding='utf8'))['echo']
    rows=grab(movie)
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(movie),
        '-vn','-t','12','-ac','2','-ar','48000','-f','f32le','-'])
    audio=np.frombuffer(raw,'<f4').reshape(-1,2)
    tones=pitch(audio,score['returns']+[score['empty']])
    assert len(rows)==84 and np.isfinite(audio).all() and len(audio)==576000
    print('Measured',[(i,rows[str(i)])for i in [219,241,261,278]],flush=True)
    print('Tone in delivered audio',tones,flush=True)
    assert rows['219']['amber_pixels']>0 and rows['261']['green_pixels']>0
    assert rows['219']['amber_mass']>rows['261']['amber_mass'] and rows['241']['amber_mass']>rows['261']['amber_mass']
    assert min(r['local_tone_db']for r in tones[:3])>tones[3]['local_tone_db']
    with movie.open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
    data=dict(file=movie.name,sha256=h,frames=rows,test_resolution=[1440,648],tone_hz=1174.6,levels=tones,
              notes='Short-window projection onto one cue pitch. In-frame colour counts are taken around the sweep, excluding the badge.')
    with dest.open('x',encoding='utf8')as fp:json.dump(data,fp,indent=2,allow_nan=False)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('movie',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--mix',type=Path,default=Path(__file__).resolve().parents[2]/'qa/mix.json')
    a=p.parse_args()
    run(a.movie,a.output,a.mix)
