"""NOCTURNE. Route the seven locked foley, weather and score busses in space.

Measured head responses: Bill Gardner and Keith Martin, MIT Media Laboratory,
HRTF Measurements of a KEMAR Dummy-Head Microphone (1994), diffuse.zip.
https://sound.media.mit.edu/resources/KEMAR.html

Three separate monitoring paths: the original stereo mix, two ears (no head
tracking), and five full-range speakers with a dedicated effects channel.
The two new paths both start at the stems. Neither decodes the other.
"""
from pathlib import Path
import argparse, hashlib, io, json, re, subprocess, zipfile
import numpy as np
from scipy import fft, interpolate, signal
from scipy.io import wavfile
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parents[2]
RATE=48000
N=RATE*44
KEMAR='a48e73137390626ef1e45d1de6a4d98530c6aa570e71b40f7c4442241ed5fa22'
HOP=1024
LEN=512
FFT=2*HOP+LEN
CH=['FL','FR','FC','LFE','BL','BR']
F=np.arange(0,N+HOP,HOP)/2000.+1.

def sha(p):
    with p.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()

def cue(points,at):
    # Time in Blender frames, on the 48 kHz clock. Interpolate without
    # overshooting a stationary cue or changing the direction of a pass.
    x,y=zip(*points)
    return interpolate.PchipInterpolator(x,y)(np.clip(at,x[0],x[-1])).astype('f')

def env(points):
    return cue(points,np.arange(N)/2000+1.)

def unit(az,el):
    a=np.deg2rad(az)
    b=np.deg2rad(el)
    return np.stack([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)],axis=-1)

class Ears:
    def __init__(self,data):
        if sha(data)!=KEMAR:raise ValueError('Check diffuse.zip from the MIT KEMAR archive')
        responses={}
        with zipfile.ZipFile(data) as z:
            for name in z.namelist():
                m=re.fullmatch(r'elev-?\d+/H(-?\d+)e(\d{3})a.wav',name)
                if not m:continue
                el,az=map(int,m.groups())
                sr,q=wavfile.read(io.BytesIO(z.read(name)))
                assert sr==44100 and q.shape==(128,2) and q.dtype==np.int16
                r=signal.resample_poly(q.astype('d')/32768.,160,147,axis=0,window=('kaiser',9.4))
                responses[az,el]=r
                if 0<az<180:responses[-az,el]=r[:,::-1]
        assert len(responses)==710,len(responses)
        positions=np.array(list(responses))
        self.index=cKDTree(unit(*positions.T))
        # Remove only a single shared reference phase, keeping the measured
        # phase difference between both ears. Restore the LF roll-off of the
        # short impulses below 250 Hz. Leave elevation notches intact.
        H=fft.rfft(np.stack(list(responses.values())),LEN,axis=1)
        front=H[list(responses).index((0,0))].mean(axis=1)
        hz=fft.rfftfreq(LEN,1./RATE)
        bass=1.-np.clip((hz-160.)/250.,0.,1.)
        H*=((front.conj()/np.abs(front))*(1.+bass*(1./np.maximum(.24,abs(front))-1.)))[None,:,None]
        # A broad, common EQ restores detail lost by angular interpolation.
        # Do not flatten the notches of individual directions.
        contour=np.interp(hz,[0,310,680,1300,3400,7300,11800,16600,21600,24000],
                           [0,0,1.25,2.7,3.24,3.7,4.1,3.9,.6,0])
        H*=10.**(contour[None,:,None]/20.)
        h=fft.fftshift(fft.irfft(H,axis=1),axes=1)
        h*=signal.windows.tukey(LEN,.46)[None,:,None]
        self.bank=fft.rfft(h.astype('f'),FFT,axis=1)
        self.window=np.hanning(2*HOP+1)[:-1].astype('f')
        # Validate handedness, common-delay compensation and directivity on
        # the processed kernels, not just on the filenames.
        self.test={}
        for az,el in [(0,0),(90,0),(-90,0),(0,90)]:
            x=h[list(responses).index((az,el))]
            lag=abs(x).argmax(axis=0)-LEN//2
            gain=np.sqrt((x*x).sum(axis=0))
            if az:
                assert (lag[0]-lag[1])*np.sign(az)>13
                assert (gain[1]-gain[0])*np.sign(az)>.36
            else:
                assert abs(lag[0]-lag[1])<=1
                assert np.max(abs(x[:,0]-x[:,1]))<.005
            self.test[f'{az}/{el}']=dict(peak_sample=lag.tolist(),gain=gain.tolist())

    def trace(self,out,source,az,el):
        # Complementary time windows on the input, linear (zero-padded)
        # convolution at each pose, then overlap-add each complete tail.
        # The impulse centre is stripped once. No half-frame audio delay.
        assert len(source)==N and np.shape(az)==np.shape(el)==F.shape
        dst=np.zeros((N+3*HOP+LEN,2),dtype='f')
        blocks=np.lib.stride_tricks.sliding_window_view(np.pad(source,(HOP,2*HOP)),2*HOP)[::HOP]
        assert len(blocks)==len(F)
        radius,ix=self.index.query(unit(az,el),k=4)
        weights=(.00001+radius**2)**(-1.12)
        weights=(weights/weights.sum(axis=1,keepdims=True)).astype('f')
        for lo in range(0,len(blocks),80):
            sl=slice(lo,lo+80)
            waves=blocks[sl]*self.window
            if np.max(abs(waves))<1.e-10:continue
            H=(weights[sl,:,None,None]*self.bank[ix[sl]]).sum(axis=1)
            patches=fft.irfft(H*fft.rfft(waves,FFT,axis=1)[:,:,None],axis=1)
            for k,p in enumerate(patches,lo):
                dst[k*HOP:k*HOP+FFT]+=p
        start=HOP+LEN//2
        out+=dst[start:start+N]

def filt(a,lo,hi,order=3):
    taps=signal.butter(order,[lo,hi],btype='bandpass',output='sos',fs=RATE)
    return signal.sosfilt(taps,a,axis=0).astype('f')

# Each cue gives azimuth centre, half-width, elevation, fraction to rear
# speakers. In the last pass the right channel reaches the listener first.
PATHS=[
 [(1,0,54,0,.24),(85,0,44,7,.21),(200,3,38,11,.22),(219,0,57,5,.39),
  (266,0,59,11,.41),(302,5,66,47,.59),(340,-2,52,62,.53),(410,0,42,56,.44),
  (472,0,41,27,.29),(544,0,62,9,.28),(615,0,57,24,.37),(750,0,62,56,.61),
  (821,0,36,10,.07),(846,0,28,9,.03),(871,-8,67,21,.63),(932,0,42,5,.24),
  (1014,0,30,3,.09),(1035,-5,36,9,.17),(1042,23,42,24,.39),
  (1048,88,32,19,.86),(1057,129,29,5,.94)],
 [(1,0,71,21,.53),(146,-8,84,37,.58),(158,2,63,35,.48),(190,0,93,38,.66),
  (300,0,91,55,.61),(397,0,82,45,.57),(593,0,82,39,.58),(812,0,93,28,.54),
  (840,0,37,12,.06),(851,0,73,45,.61),(880,0,85,52,.76),(940,0,104,20,.83)],
 [(1,0,33,5,.14),(216,0,45,2,.11),(245,0,66,19,.28),(329,0,84,42,.49),
  (487,0,57,11,.31),(555,0,56,0,.19),(707,0,74,25,.36),(844,0,31,7,.08)],
 [(1,0,17,0,.045),(221,0,13,-3,.021),(340,0,21,-8,.052),(513,0,19,-5,.034),
  (550,0,11,-7,.022),(773,0,24,-6,.094),(823,0,10,-3,.02),(845,0,8,-1,0.)],
 [(220,0,74,41,.45),(301,-10,67,60,.49),(388,-8,64,73,.57),(454,-4,45,58,.46),
  (501,0,37,38,.23),(540,0,58,26,.38),(572,0,63,15,.32),(603,0,24,7,.21),
  (615,0,21,8,.14),(650,-6,63,33,.44),(716,-9,72,44,.57),
  (792,-5,101,55,.78),(812,-1,102,59,.73),(825,0,34,12,.11),(844,0,20,4,.019)],
 [(1,0,41,3,.26),(211,0,43,3,.31),(476,0,42,6,.29),(608,0,49,12,.43),
  (737,0,54,17,.51),(809,0,49,13,.47),(824,0,31,3,.14),(843,0,28,0,.05),
  (880,0,46,11,.34),(1016,0,43,5,.32),(1057,0,50,4,.38)],
 [(1,0,31,-7,.24),(284,0,37,-4,.26),(540,0,45,2,.31),(651,0,52,-3,.47),
  (816,0,56,8,.48),(837,0,27,0,.075),(874,0,51,4,.38),(1057,0,35,0,.26)]]

def channel(i,track,hrtf,binaural,room):
    route=PATHS[i]
    center,width,above=[cue([(p[0],p[j]) for p in route],F) for j in (1,2,3)]
    back=env([(p[0],p[4]) for p in route])
    # In-head breathing is mostly dry. Keep the string ensemble and bass
    # rooted in the front, distinct from the rising sound of the apparition.
    amount=[.67,.76,.56,.23,.81,.23,.39][i]
    level=[1.06,1.08,1.02,1.045,1.113,1.008,1.018][i]
    if i==0:
        wet=env([(1,.55),(215,.52),(327,.80),(450,.73),(576,.53),(731,.64),
                 (845,.32),(874,.61),(1000,.59),(1031,.7),(1048,.984)])
    else:wet=np.float32(amount)
    direct=np.zeros((N,2),dtype='f')
    for side in range(2):
        hrtf.trace(direct,track[:,side]*wet,center+(2*side-1)*width,above)
        binaural[:,side]+=level*(1.-wet)*track[:,side]
    # Two coherent sources in front would double the bass. Normalise
    # their common field separately from the pinna/detail band.
    direct-=.29*signal.sosfiltfilt(signal.butter(2,248.,'lowpass',fs=RATE,output='sos'),direct,axis=0).astype('f')
    binaural+=direct*(level*.75)
    # Rear and side early returns travel a longer distance. The paths
    # below are sends, never copies of the final stereo print.
    echo=filt(track,166.,[5280,3535,6630,3070,5140,3230,2350][i])
    room_level=[.148,.287,.125,.057,.221,.172,.2][i]
    lift=env([(1,1.),(808,1.),(821,.192),(840,.018),(846,.045),(865,1.0),
              (1043,1.),(1057,0.)])
    for side in range(2):
        sign=2*side-1
        taps=[(.0143+.0028*side,.66),(.039-.0021*side,.4),(.0782+.0058*side,.24),
              (.131+.017*side,.137),(.237-.013*side,.084)]
        tail=np.zeros(N,dtype='f')
        for j,(dt,g) in enumerate(taps):
            offset=round((dt+.00131*i)*RATE)
            tail[offset:]+=g*echo[:-offset,side^(j%2)]
        tail*=room_level*lift
        hrtf.trace(binaural,tail,np.full_like(F,sign*(116.+3*i)),above*.31+5.)
        room[:,4+side]+=tail
    # Speaker alternative, FFmpeg 5.1 order. Dialog position is reserved
    # for the pilot's breathing, forward foley and the centre of the mask.
    c=[.21,.19,.36,.932,.34,.091,.305][i]
    mid=track.mean(axis=1)
    room[:,2]+=mid*(np.sqrt(2.)*c)
    for j in range(2):
        send=back
        if i==0 and j==1:
            send=back+env([(1,0.),(1036,0.),(1043,.128),(1048,.058),(1057,0.)])
        src=track[:,j]+(np.sqrt(1.-c*c)-1.)*mid
        room[:,j]+=np.sqrt(1.-send*send)*src
        room[:,4+j]+=send*src
    # All full-range channels retain their bass. LFE is an independent,
    # band-limited send for the thunder, low vocal and two heartbeat pulses.
    g=[.122,.294,0.,.09,.124,.018,.15][i]
    room[:,3]+=g*mid

def meter(path):
    txt=subprocess.check_output(['ffmpeg','-nostdin','-hide_banner','-nostats','-i',str(path),
        '-af','ebur128=peak=true:framelog=verbose','-f','null','-'],stderr=subprocess.STDOUT).decode('utf8','replace')
    return {key:float(re.findall(r'\b'+needle+r':\s+(-?[\d.]+)',txt)[-1]) for key,needle in
            [('LUFS','I'),('range_LU','LRA'),('true_peak','Peak')]}

def save(path,mix,layout,level):
    # Measured gain only. No new compressor to undo the blink or the final swell.
    mix*=10.**(level/20.)
    fade=np.sin(np.linspace(0.,np.pi/2,360))**2
    mix[:len(fade)]*=fade[:,None]
    mix[-len(fade):]*=fade[::-1,None]
    peak=np.max(np.abs(mix),axis=0)
    if max(peak)>=.997:raise ValueError(('peak',peak.tolist()))
    cmd=['ffmpeg','-nostdin','-n','-loglevel','error','-f','f32le','-ar','48000','-ac',str(len(peak)),
         '-channel_layout',layout,'-i','pipe:0','-c:a','pcm_s24le','-channel_layout',layout,str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for start in range(0,N,RATE):
            proc.stdin.write(mix[start:start+RATE].astype('<f4').tobytes())
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError('Error encoding multichannel WAV')
    sr,x=wavfile.read(path)
    assert sr==RATE and x.shape==mix.shape and x.dtype==np.int32
    for i in range(len(peak)):
        err=abs(x[:,i].astype('d')/2**31-mix[:,i])
        assert err.max()<1.3e-7
    info=meter(path)
    info.update(sha256=sha(path),samples=len(x),headroom_db=(-20*np.log10(peak)).tolist(),
                levels=(20*np.log10(np.std(mix,axis=0,dtype='d'))).tolist(),gain_db=level)
    print(path.name,info,flush=True)
    return info

def printmix(args):
    src=args.source
    label=args.out
    if label.exists():raise FileExistsError(label)
    inputs=sorted(src.glob('*.wav'))
    assert len(inputs)==7 and all(p.name.startswith(f'{i+1:02}_') for i,p in enumerate(inputs))
    ears=Ears(args.kemar)
    audit=dict(credit='Bill Gardner and Keith Martin, MIT Media Laboratory, KEMAR (1994)',
        reference='https://sound.media.mit.edu/resources/KEMAR.html',
        hrir_sha256=sha(args.kemar),axes=ears.test,order=CH,rate=RATE,stems={})
    label.mkdir(parents=True)
    phones=np.zeros((N,2),dtype='f')
    cinema=np.zeros((N,6),dtype='f')
    for i,p in enumerate(inputs):
        sr,w=wavfile.read(p)
        assert sr==RATE and w.dtype==np.float32 and w.shape==(N,2)
        audit['stems'][p.name]=sha(p)
        channel(i,w,ears,phones,cinema)
        print(p.name,round(float(np.max(abs(phones))),5),round(float(np.max(abs(cinema))),5),flush=True)
    cinema[:,3]=filt(cinema[:,3],24,84,5)
    audit['headphones']=save(label/'Nocturne_Headphones.wav',phones,'stereo',args.head)
    audit['speakers']=save(label/'Nocturne_51.wav',cinema,'5.1',args.room)
    (label/'listening.json').write_text(json.dumps(audit,allow_nan=False,indent=2),encoding='utf8')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--source',type=Path,default=ROOT/'sound/dubs')
    cli.add_argument('--kemar',type=Path,default=ROOT/'sound/space/KEMAR_diffuse.zip')
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--head',type=float,default=-1.)
    cli.add_argument('--room',type=float,default=-3.5)
    printmix(cli.parse_args())
