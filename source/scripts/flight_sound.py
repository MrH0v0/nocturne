"""NOCTURNE | Printmaster cues from the animated model.
The first wing's airstream is heard on the same side as the fleeing wyvern.
A short, two-pitch cry returns as the flight crew begin to imagine a face.
The dub busses contain the print's motion, level rides and final dynamics.
"""
import hashlib, json
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile

def sha(path):
    with path.open('rb') as fd:return hashlib.file_digest(fd,'sha256').hexdigest()

class Session:
    def __init__(self,report):
        source=json.loads(report.read_text(encoding='utf8'))
        rows=[t for t in source['motion'] if 57<=t['frame']<=216]
        assert [a['frame'] for a in rows]==list(range(57,217))
        self.pos=np.array([a['center'] for a in rows])
        self.xy=np.array([a['tips'] for a in rows])
        assert self.xy.shape==(160,2,2)
        self.frame=np.arange(57,217)
        motion=self.xy.mean(axis=1)[:,1]-self.pos[:,1]
        # Projected downward speed relative to the body, cancelling the
        # camera's move, including the incomplete final stroke out of frame.
        d=-np.gradient(motion)
        up=signal.find_peaks(motion,distance=25,prominence=.12)[0].tolist()
        assert len(up)==3,up
        self.strokes=[]
        for a,b in zip([0,*up],[*up,len(motion)]):
            n=int(a+np.argmax(d[a:b]))
            self.strokes.append(int(self.frame[n]))
        assert len(self.strokes)==4 and min(d[n-57] for n in self.strokes)>.009
        self.jaw=int(rows[np.argmin([p['jaw_radians'] for p in rows])]['frame'])
        self.log={'motion_sha256':sha(report),'wing_down':self.strokes,'jaw':self.jaw,
                  'sweeps':[],'stems':[],'rate':48000,'fps':24}
    def pan(self,t):
        u=np.interp(t,self.frame,self.pos[:,0])
        return np.clip(1.615*(u-.5),-.82,.82)
    def cry(self,s):
        # Rough, harmonically related fundamentals and a slightly late
        # upper formant. Re-use the exact same source at a different speed.
        t=s.tlen(1.677)
        freq=s.env(t,[(0.,184.),(.153,214.),(.317,338.),(.526,302.),(.714,224.),
                         (.821,243.),(.987,208.),(1.571,107.),(1.677,103.)])
        f=freq*(1.+.029*s.osc(t,8.11)+s.undulate(t,48.,.022))
        phase=np.cumsum(f,dtype='d')*s.TAU/s.SR
        buzz=np.tanh(1.96*np.sin(phase)+.818*np.sin(.494*phase+.381))
        buzz+=.446*np.sin(phase*2.103)+.277*np.sin(phase*3.72+.04)
        buzz+=.316*s.sound(t,517.,4547.)
        tone=.361*s.filterbank(buzz,79.,470.,2)+.769*s.filterbank(buzz,731.,1291.,2)
        tone+=.267*s.filterbank(buzz,1651.,2766.)+.083*s.filterbank(buzz,3312.,3931.)
        envelope=s.env(t,[(0.,0.),(.117,.076),(.252,.542),(.398,1.),(.486,.783),(.622,.341),
                            (.811,.262),(.923,.522),(1.141,.213),(1.423,.04),(1.677,0.)])
        # Air rushes through two resonant constrictions, briefly breaking
        # the vowel. The upper reed wavers almost independently of the growl.
        rasp=s.sound(t,179.,935.)*.64+s.sound(t,621.,5196.)*.41
        flutter=1.+.651*s.osc(t,46.-17.1*t+s.undulate(t,22.,5.2))
        rub=s.env(t,[(.0,0.),(.158,.173),(.357,.888),(.51,.67),(.728,1.),(1.076,.754),(1.521,.0)])
        reed=s.osc(t,1.727*f+251.+s.undulate(t,126.,31.)+376.*np.exp(-((t-.431)/.127)**2))
        reed+=.7*s.osc(t,3.12*f+797.+134.*s.osc(t,9.1)+s.undulate(t,104.,83.))
        lower=s.osc(t,f*.407+18.+s.undulate(t,41.,9.))*(1.+s.osc(t,17.+f*.043))
        gloss=.45*s.unit(tone)+.484*rasp*flutter+.283*lower+.401*reed*rub
        return s.unit(gloss)*envelope*(1.+s.undulate(t,68.,.139))
    def rushes(self,s):
        out=s.blank()
        for j,stroke in enumerate(self.strokes):
            t=s.tlen(1.062)
            center=stroke-2.14
            x=center+s.FPS*t
            pan=self.pan(x)
            tone=[72.,67.,62.,79.][j]
            # The velocity crest precedes the pressure front. A short wake
            # diffuses inward while the source remains pinned to screen right.
            gain=[.066,.061,.074,.048][j]
            airy=s.sound(t,48,184)*.732+s.sound(t,167,1797)*.366
            airy+=.417*s.osc(t,tone+32*np.exp(-8*t))
            texture=s.sound(t,544,2734)*.38+s.sound(t,1788,5190)*.091
            flutter=1.+.247*s.osc(t,27.9-12.57*t)+s.undulate(t,83.,.09)
            envelope=s.env(t,[(0.,0.),(.053,.194),(.123,.863),(.177,1.),(.26,.417),(.327,.372),(.582,.059),(1.062,0.)])
            tv=(airy+texture*flutter)*envelope
            front=s.space(tv,pan)
            s.hit(out,front,center,gain)
            s.hit(out,s.space(s.filterbank(tv,81,926),.493*pan),center+1.28,gain*.249)
            self.log['sweeps'].append({'stroke':stroke,'position':float(self.pos[stroke-57,0]),
              'pan':float(self.pan(stroke)),'right_over_left_db':float(10.*np.log10(np.mean(front[:,1]**2)/np.mean(front[:,0]**2))),
              'envelope_crest':float(center+.177*s.FPS)})
        return out
    def perform(self,i,track,s):
        # Recover the exact base of the original wind track including its
        # random phase. Check that the performance is the one in the premix.
        if i==0:
            s.rng=np.random.default_rng(937631)
            reference=s.wind()
            s.rng=np.random.default_rng(721140)
            s.last_look(reference,0)
            error=float(np.max(abs(reference-track)))
            self.log['wind_rebuild_peak_error']=error
            assert error<.0001,error
            del reference
            s.rng=np.random.default_rng(937631)
            clean=s.wind(with_quarry=False)
            s.rng=np.random.default_rng(721140)
            s.last_look(clean,0)
            assert np.max(abs(clean[239*2000:]-track[239*2000:]))<1.e-6
            s.rng=np.random.default_rng(2413421)
            performance=self.rushes(s)
            self.voice=self.cry(s)
            onset=self.jaw-9.72
            s.hit(performance,self.voice,onset,.0421,self.pan(onset+np.arange(len(self.voice))/2000))
            s.hit(performance,s.filterbank(self.voice,341.,1514.),onset+2.33,.0112,.084)
            decay=s.echo(performance,1.34,.285,.054,79.,3233.)
            decay*=s.cue(s.clock(),[(1,1.),(212,1.),(217,.313),(225,.09),(231,0.)])[:,None]
            return clean+decay
        if i==2:
            import echoes
            props,self.log['echo']=echoes.in_glass(s)
            track+=props
        if i==4:
            # Same damaged call, lower and wider as the apparition fills the
            # frame. The eye match shifts from reflected scratches to sinew.
            s.rng=np.random.default_rng(18753211)
            distant=s.blank()
            for mul,div,first,width,g in [(22,7,581,-.188,.0222),(13,3,607,.282,.0167)]:
                trace=signal.resample_poly(self.voice,mul,div)
                t=np.arange(len(trace))/s.SR
                s.hit(distant,s.filterbank(trace,46.,1594.),first,g,width*np.cos(t*1.349))
            # A fingertip skates on curved glass. The last rigid overtone
            # continues through the cut, then closes with the main pupils.
            for start,side in [(582.81,-1.),(587.13,1.)]:
                t=s.tlen(1.52);u=t/1.52
                rise=s.env(u,[(0.,.0),(.071,.272),(.272,.154),(.43,.631),(.626,.923),(.711,.781),(.794,.97),(.91,.172),(1.,0.)])
                rng=s.undulate(t,51.,.018)
                rub=s.sound(t,638.,3027.)*.39+s.sound(t,2783.,4562.)*.121
                knot=(1.+.23*s.osc(t,38.+8.*s.osc(t,1.731))+.16*s.undulate(t,123.))
                hz=(873.+137.*side-378.*u-199.*np.exp(-((u-.78)/.12)**2))*(1.+rng)
                sing=s.osc(t,hz)*.39+s.osc(t,hz*2.379)*.198
                pan=side*s.env(u,[(0.,.771),(.6,.276),(1.,.091)])
                s.hit(distant,(rub*knot+sing*rise)*rise,start,.0102,pan)
            effect=s.echo(distant,1.86,.293,.037,44.,1711.)
            track+=effect
        return track
    def finish(self,dest,busses,contour,slope,printmix,s):
        path=dest/'dubs'
        path.mkdir()
        for name,track in busses:
            stem=(s.filterbank(track*contour[:,None],22.,19000.,2)*slope).astype('f')
            stem[0]=0;stem[-1]=0
            wavfile.write(path/(name+'.wav'),s.SR,stem)
            self.log['stems'].append({'name':name,'peak':float(np.max(abs(stem))),'sha256':sha(path/(name+'.wav'))})
        # Re-read what was written. No correction or hidden eighth stem.
        recovered=np.zeros_like(printmix,dtype='d')
        for file in sorted(path.glob('*.wav')):
            rate,samples=wavfile.read(file)
            assert rate==48000 and samples.shape==(2112000,2) and samples.dtype==np.float32
            recovered+=samples
        err=recovered-printmix
        self.log['printed_samples_per_channel']=len(printmix)
        self.log['summed_minus_master_peak']=float(np.max(abs(err)))
        self.log['summed_minus_master_rms']=float(np.mean(err**2)**.5)
        assert self.log['summed_minus_master_peak']<1.0e-6
        assert all(e['right_over_left_db']>4 for e in self.log['sweeps'])
        (dest/'mix_report.json').write_text(json.dumps(self.log,indent=2,allow_nan=False),encoding='utf8')
        print('Printed',self.strokes,'sum error',self.log['summed_minus_master_peak'],flush=True)
