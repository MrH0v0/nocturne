"""A small companion cue for the portrait room. The film mix is independent."""
import argparse,sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
import score as m

def compose():
    m.rng=np.random.default_rng(746519)
    t=m.clock(1,337);out=np.zeros((len(t),2),dtype=np.float32)
    for opts in [
        (-18,117,[26,(33,.61),38],'horn',.0213,1.6,1.47,.58,2,-.017),
        (-3,124,[45,(50,.56),57],'strings',.0141,1.81,.96,.47,3),
        (39,150,[62,(69,.51)],'strings',.0063,1.64,.98,.53,3),
        (75,184,[31,38,(41,.536)],'horn',.0224,1.09,1.33,.469,3,-.007),
        (92,197,[(48,.47),53,57],'strings',.0167,1.04,1.21,.51,3),
        (139,249,[38,(45,.39),50],'strings',.0148,1.76,1.33,.53,3),
        (149,266,[29,36,(41,.52)],'horn',.0187,.963,1.2,.54,2),
        (162,250,[57,(64,.49)],'vowel',.0097,.491,.962,.56,2),
        (214,309,[33,40,(43,.62)],'horn',.021,.611,1.761,.54,2,.011),
        (224,313,[52,(57,.61),61],'strings',.0077,.94,.94,.48,3),
        (253,340,[26,(33,.713),38],'horn',.0197,1.2,.913,.53,2),
        (264,341,[50,(57,.619),62],'vowel',.0123,1.33,.9,.55,2),
        (281,341,[(64,.39),69],'strings',.0051,.87,1.31,.49,3)]:
        m.section(out,*opts)
    for f,n,p,g in [(3,62,-.5,.014),(16,69,-.25,.008),(23,65,.08,.012),(42,61,.46,.009),
                    (66,57,.31,.008),(88,62,-.08,.013),(99,53,-.44,.019),(122,60,-.16,.007),
                    (157,65,.03,.011),(171,57,.326,.017),(199,64,.141,.009),(217,69,-.19,.007),
                    (245,61,-.39,.012),(269,57,.07,.008),(290,62,.19,.019),(297,69,-.178,.006)]:
        m.cup(out,f,m.Hz(n),g,p)
    for f,k in [(96,50),(168,57),(240,61),(289,62)]:
        m.cup(out,f,m.Hz(k),.008,0.,True)
    for f,g in [(3,.019),(97,.041),(169,.034),(241,.026),(289,.037)]:
        m.timpani(out,f,m.Hz(26 if f in (3,289) else 31 if f==97 else 29 if f==169 else 33),g,-.071)
    space=m.echo(out,2.86,.246,.038,128,6103)
    # Cloth and filter air, kept below the harmonic floor.
    space+=m.wash(t,67.,336.,.48)*.0024
    for f,p in [(54,-.38),(135,-.234),(200,.288),(261,-.17),(310,.214)]:
        air=m.near(t,m.sec(f),.391)
        coat=m.sound(t,323.,1433.)*.0039+m.sound(t,1800.,6400.)*.000714
        space+=m.space(coat*air*(1.+m.undulate(t,24,.13)),p)
    shape=m.cue(t,[(1,0.),(7,.831),(35,.967),(96,.729),(108,1.),(165,.804),(177,1.),
                     (235,.721),(251,.914),(284,.68),(296,.891),(311,.782),(330,.227),(337,.0)])
    out=m.limit(space*shape[:,None])*.709
    out[0]=out[-1]=0.
    assert out.shape==(672000,2) and np.isfinite(out).all()
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('path',type=Path)
    q=p.parse_args()
    assert not q.path.exists(),q.path
    w=compose()
    q.path.parent.mkdir(parents=True,exist_ok=True)
    peak=np.abs(resample_poly(w,4,1,axis=0)).max()
    assert peak<.871
    wavfile.write(q.path,m.SR,w.astype('f'))
    print('Portraits',q.path.name,len(w),20*np.log10(peak),'dBTP',20*np.log10(np.std(w)),'dB RMS')
