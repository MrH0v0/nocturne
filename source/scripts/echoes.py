"""Last echo. A staged cockpit sound in the same key as the cue on the hull.
Pitch and amplitude are aesthetic choices for this fictional scene.
The last two sounds in the sequence are a return and a matching absence.
"""
import numpy as np

def in_glass(s, base=.078):
    # One turn of the little light on the helmet. We hear the distant
    # instrument twice before the cut, then from the pilot's position.
    steps=360./8.47
    cues=[219.-steps*2,219.-steps,219.]
    empty=cues[-1]+steps
    w=s.blank()
    previous=getattr(s,'rng',None)
    s.rng=np.random.default_rng(943290)
    t=s.tlen(.716)
    for j,fr in enumerate(cues):
        # Very short mechanical air behind the narrow band, with nonuniform
        # pitches to avoid a sample being repeated over rain.
        low=s.osc(t,586.+14.7*np.exp(-t*146.)-3.7*t)
        a=s.osc(t,1174.6+13.*np.exp(-t*189.)-3.77*t+.777*s.osc(t,11.21))
        b=s.osc(t,2351.*(1.+.012*np.exp(-t*77.1)+.00093*np.sin(9.*t)))
        noise=s.sound(t,571.,3460.)*.17+s.sound(t,1920.,2010.)*.24
        tick=.73*s.sound(t,511.,1278.)+.21*s.sound(t,2491.,7800.)
        key=s.env(t,[(0.,0.),(.0032,.87),(.0091,1.),(.036,.904),(.088,.861),(.093,.05),(.096,.0),(.104,.0)])
        tone=(a+.226*b+.125*low+noise*.358)*key
        tail=(.723*b+.618*low+.616*a+.146*noise)*s.pulse(t,.0111,.0954)
        edge=(s.osc(t,2360.+197.*np.exp(-t*77.))*.281+tick)*s.pulse(t,.00039,.0037)
        combined=tone+.223*tail+.268*edge
        p=[.28,.183,-.21][j]
        if j!=2:
            combined=s.filterbank(combined,215.,1571.+j*99.,2)
        onset=fr-.068
        gain=base*[.76,.884,1.][j]
        s.hit(w,combined,onset,gain,p)
        # Reflection in the far canopy reaches the other ear a little late.
        s.hit(w,s.filterbank(combined,377.,1963.,2),onset+.458,gain*.293,-p*.79)
        s.hit(w,s.filterbank(tail,262.,1144.,2),onset+1.142,gain*.286,p*.23)
        answer=(s.osc(t,1157.4+28.*np.exp(-t*93.))+ .133*s.osc(t,2344.)+noise*.22)
        answer*=s.env(t,[(0.,0.),(.005,.7),(.013,1.),(.038,.31),(.069,.09),(.16,0.)])
        s.hit(w,answer,onset+2.682,gain*.373,p*.667)
    # A gentle contact sound when the pilot reflexively changes his gaze.
    # The expected pitched response, one turn after the last, is absent.
    shift=s.tlen(.298)
    release=s.sound(shift,100.,328.)*.71+s.sound(shift,1191.,4022.)*.196
    s.hit(w,release*s.pulse(shift,.0007,.0198),empty-.81,.0372,-.236)
    s.hit(w,s.osc(shift,185.+41.*np.exp(-shift*91.))*s.pulse(shift,.002,.0251),
          empty-.77,.022,-.182)
    s.rng=previous
    assert np.isfinite(w).all() and np.count_nonzero(w[:132*2000])==0 and not np.count_nonzero(w[270*2000:])
    return w,dict(returns=[round(f,4)for f in cues],empty=round(empty,4),level=base,
                  peak_before_bus=float(np.abs(w).max()))
