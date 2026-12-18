"""NOCTURNE / THE LAST MARK   |   original stereo score and sound design.
The timeline uses the same frame numbers as director.py. No picture analysis,
samples, online service or recorded voices are required. Coherent 48 kHz PCM,
sample-accurate editorial cues and seven optional premix stems.
"""
import argparse,math,os,sys
from pathlib import Path
import numpy as np
from scipy import signal,ndimage
from scipy.io import wavfile
SR=48000
FPS=24
N=1056*SR//FPS
TAU=2*np.pi
LENGTH=N/SR
ROOT=Path(__file__).resolve().parents[2]
def sec(frame):return (frame-1.)/FPS
def Hz(note):return 440.*2.**((note-69.)/12.)
def tlen(seconds):return np.arange(round(seconds*SR),dtype=np.float64)/SR
def clock(fr=1,stop=1057):return tlen((stop-fr)/FPS)
def env(t,points):
    # Raised-cosine crossfades between the values at the editorial cue points.
    assert all(a[0]<b[0] for a,b in zip(points,points[1:])),points
    arr=np.empty(len(t),np.float32)
    start=0
    step=np.searchsorted(t,[p[0] for p in points]).clip(0,len(t))
    arr[:step[0]]=points[0][1]
    for i,((t0,a),(t1,b)) in enumerate(zip(points,points[1:])):
        k=slice(step[i],step[i+1])
        arr[k]=a+(b-a)*(.5-.5*np.cos(np.pi*(t[k]-t0)/(t1-t0)))
    arr[step[-1]:]=points[-1][1]
    return arr
def cue(t,p):return env(t,[(sec(f),v) for f,v in p])
def unit(q):
    x=np.mean(np.square(q),dtype=np.float64)
    return (q/max(math.sqrt(x),1.e-10)).astype('f')
def osc(t,hz,phi=0.):
    if np.ndim(hz)==0:return np.sin(TAU*hz*t+phi).astype('f')
    return np.sin(TAU/SR*np.cumsum(hz,dtype='d')+phi).astype('f')
def pulse(t,attack,decay):
    return ((-np.expm1(-t/attack))*np.exp(-t/decay)).astype('f')
def filterbank(x,low,high,n=3):
    if low<=0:btype='lowpass';freq=high
    elif high>=SR/2:btype='highpass';freq=low
    else:btype='bandpass';freq=(low,high)
    return signal.sosfilt(signal.butter(n,freq,fs=SR,btype=btype,output='sos'),x,axis=0).astype('f')
def sound(t,lo,hi,n=3):
    return unit(filterbank(rng.standard_normal(len(t),dtype='f'),lo,hi,n=n))
def undulate(t,rate,depth=1.):
    k=max(4,round(t[-1]*rate)+3)
    u=rng.standard_normal(k)
    return (depth*np.interp(t,np.linspace(-1./rate,t[-1]+1./rate,k),u)).astype('f')
def near(t,center,radius):
    return np.exp(-.5*((t-center)/radius)**2).astype('f')
def space(mono,p=0.):
    rad=.25*np.pi*(1.+np.clip(p,-.97,.97))
    return np.column_stack((mono*np.cos(rad),mono*np.sin(rad))).astype('f')
def wash(t,lo,hi,side=.57):
    a=sound(t,lo,hi)
    b=sound(t,lo,hi)*side
    return (np.column_stack((a+b,a-b))*(1./np.sqrt(2.*(1.+side**2)))).astype('f')
def blank():return np.zeros((N,2),dtype='f')
def lay(dst,w,when,level=1.,p=0.):
    i=int(round(when*SR))
    lo=max(0,-i);hi=min(len(w),len(dst)-i)
    if hi<=lo:return
    data=w[lo:hi]
    if w.ndim==1:data=space(data,p if np.ndim(p)==0 else p[lo:hi])
    dst[max(0,i):i+hi]+=data*level
def hit(dst,w,f,level=1.,p=0.):lay(dst,w,sec(f),level,p)
def echo(x,rt60,wet,delay=.024,lo=87,hi=4021,small=False):
    # Two diffuse decays plus five early reflections, separate L/R impulse responses.
    t=tlen(max(.232,rt60*1.31))
    out=x.copy()
    for j in [0,1]:
        src=.75*x[:,j]+.25*x[:,1-j]
        ir=filterbank(rng.standard_normal(len(t),dtype='f'),lo,hi,2)
        ir*=np.maximum(0,-np.expm1(-np.maximum(t-delay,0)/(.0033 if small else .035)))*np.exp(-6.9077*t/rt60)
        ir/=math.sqrt(float(np.sum(ir*ir)))
        for k,w in [(.013,.46),(.022,.36),(.034,.23),(.051,-.19),(.097,.13)]:
            i=int(((.231 if small else 1.)*k+delay+rng.uniform(.0,.002))*SR)
            ir[i]+=w
        out[:,j]+=wet*signal.oaconvolve(src,ir,mode='full')[:len(x)]
    return out
def wind(with_quarry=True):
    t=clock()
    out=blank()
    far=cue(t,[(1,.467),(46,.55),(83,.644),(106,.697),(147,.488),(158,.804),(195,.824),(212,.796),(218,.236),
       (254,.169),(269,.318),(300,.279),(311,.49),(368,.735),(411,.568),(435,.239),(461,.186),(490,.092),
       (529,.069),(550,.172),(582,.101),(600,.117),(614,.479),(675,.509),(689,.302),(729,.236),(750,.443),
       (793,.695),(831,.494),(854,.731),(877,.463),(906,.246),(924,.374),(971,.588),(1009,.787),(1047,.813),(1056,.572)])
    for lo,hi,w,jitter,depth,speed in [(31,108,.062,.223,.14,1.16),(72,327,.093,.154,.334,2.83),
             (213,974,.061,.147,.62,5.6),(828,2670,.028,.212,.579,6.8),(2641,10663,.014,.189,.78,8.25)]:
        gust=np.clip(1.+undulate(t,speed,jitter)+.116*osc(t,.32,rng.random()*TAU),.32,1.58)
        out+=wash(t,lo,hi,depth)*(far*gust*w)[:,None]
    # Resonances of the two airframes. Pitch and occlusion change continuously through the cuts.
    hz=cue(t,[(1,82.13),(71,87.74),(119,84.33),(156,99.32),(191,112.43),(221,87.68),(278,91.6),
       (310,79.46),(365,72.03),(401,69.10),(482,62.21),(559,76.6),(700,57.1),(835,63.9),(878,41.73),
       (924,63.28),(948,87.66),(1001,102.11),(1044,116.37),(1057,131.3)])
    drive=cue(t,[(1,.35),(38,.564),(85,.41),(150,.567),(208,.841),(219,.301),(263,.371),(306,.139),(322,.25),
       (421,.166),(460,.062),(500,.01),(560,.025),(673,.148),(770,.136),(833,.064),(881,.034),(914,.21),(969,.621),(1037,1.),(1057,.631)])
    base=hz*(1.+undulate(t,15.,.00134))
    for ratio,w,p in [(1.,.053,-.134),(1.008,.03,.16),(2.01,.031,-.31),(3.,.019,.234),(4.6,.0091,.15),
                       (5.013,.0051,-.34),(9.01,.0046,.32),(12.7,.0038,-.25)]:
        y=osc(t,base*ratio*(1.+undulate(t,2.1,.0017)),rng.random()*TAU)
        out+=space(y*drive*w*(1.+.16*undulate(t,13.)),p+.19*osc(t,.16))
    # A distant gliding creature, heard first on the left, lost in the wind.
    for i,frame in enumerate([88,125,164,202]):
        t=tlen(1.31)
        env0=pulse(t,.056,.173)
        wing=sound(t,52,209)*.828+.429*sound(t,177,1477)
        wing+=.74*osc(t,49.+61.*np.exp(-t*7.))
        x=wing*env0+.22*sound(t,511,2186)*pulse(t,.021,.131)
        if with_quarry:
            hit(out,x,frame,.079-i*.006,-.717+.339*i+.193*np.tanh((t-.137)*5.1))
            hit(out,x,frame+3.66,.043-i*.003,-.437+.281*i)
    # Two clouds of air crossing from high right to low left overhead.
    for f,span,curve,damp,p0,p1 in [
       (267,6.62,[(0,.0),(.65,.036),(1.39,.602),(2.018,.93),(2.53,.725),(4.41,.327),(6.61,.0)],.92,.813,-.799),
       (834,6.25,[(0,.0),(.31,.271),(1.01,.861),(1.41,.72),(2.518,.314),(3.93,.117),(5.3,.739),(6.25,.0)],.97,-.73,.76),
       (920,6.87,[(0,.0),(.91,.373),(1.71,.536),(2.33,.42),(4.09,.649),(5.202,1.),(5.68,.844),(6.87,.0)],1.23,-.52,.537)]:
        t=tlen(span);amp=env(t,curve)
        near1=amp*(1.+.054*undulate(t,14.))
        rise=.5+.5*np.tanh((t-(1.501 if f<920 else 4.71))*.97)
        pan=p0+(p1-p0)*rise
        v=47.2+54.1*(1.-rise if f!=920 else rise)
        a=osc(t,v+.74*undulate(t,12.))*.57+.373*osc(t,v*2.031)
        x=sound(t,33.,132.)*.61+sound(t,110.,471.)*.31+a
        x+=.236*sound(t,386,2985)*(1.+.27*undulate(t,5.3))
        hit(out,x*near1,f,damp*.167,pan)
        hit(out,wash(t,113.,1482.,.823)*near1[:,None],f+1.11,damp*.055)
        hot=osc(t,(v*8.927+undulate(t,13.,2.24))*(1.-.056*rise))
        hit(out,(hot+.746*osc(t,v*12.43))*near1**2,f,.0103,pan)
    return out
def thunder():
    out=blank()
    # The snap and the atmospheric tail arrive at different times.
    for f,gain,pos,nearby in [(156,.83,.366,False),(393,.69,-.61,False),(481,.366,.193,False),(505,.184,.24,False),(624,.526,-.619,True),
                                (832,.42,.414,False),(849,1.23,-.37,True),(857,.428,.56,False),(885,1.14,.422,True),(898,.46,-.38,True),(923,.22,-.421,False)]:
        t=tlen(4.52)
        head=sec(f)+(.023 if nearby else .197)
        c=0.0
        for j in range(9):
            k=tlen(.72)
            th=.006 if j==0 else rng.uniform(.011,.051)
            charge=(sound(k,94,357)*.67+sound(k,274,939)*.342+sound(k,1513,8514)*(.236 if nearby else .064))*pulse(k,.0017,th)
            lay(out,charge,head+c,gain*.321*(1. if j==0 else rng.uniform(.159,.558)*math.exp(-j*.166)),pos+.243*math.sin(j))
            c+=rng.uniform(.0017,.036)
        pressure=osc(t,32.+87.*np.exp(-t*13.4)+undulate(t,7.,1.36))*pulse(t,.012,.391)
        pressure+=sound(t,21.,79.)*pulse(t,.084,.721)*.71
        x=wash(t,41.,211.,.776)
        x+=.33*wash(t,157,564,.83)
        e=(1.+np.clip(undulate(t,6.1,.34),-.551,.616))*pulse(t,.089,.682)
        lay(out,x*e[:,None],head+.031,gain*.174)
        lay(out,pressure,head,gain*.186,pos*.31)
    return echo(out,2.78,.232,.053,27,1771)
def water_and_seals():
    out=blank()
    # Windshield droplets excite short shifting modes in curved acrylic.
    for first,last,count,g in [(1,216,472,.616),(217,300,66,.459),(301,420,196,.511),(421,477,43,.281),
            (541,604,71,.324),(605,687,98,.343),(745,849,158,.408),(854,931,122,.468)]:
        t=tlen(.054)
        for start in rng.uniform(first,last,count):
            p=rng.uniform(-.93,.94)
            h=rng.lognormal(7.81,.62)
            h=min(h,6377)
            env0=pulse(t,.00025,rng.uniform(.0014,.0047))
            sig=(osc(t,h*(.874+.543*np.exp(-t*792.)))+.39*osc(t,h*1.867))*env0
            sig+=rng.standard_normal(len(t),dtype='f')*.294*env0
            hit(out,sig,start,g*rng.uniform(.0065,.078),p)
    for start,amp,pos in [(23,.032,.24),(49,.025,.468),(86,.056,-.54),(121,.052,-.172),(153,.043,.3),(164,.069,.59),
                              (225,.044,-.26),(249,.069,.127),(260,.071,.12),(291,.053,-.21),(309,.061,.43),(391,.069,.15),
                              (396,.035,-.52),(474,.039,.71),(548,.051,.027),(553,.086,-.112),(576,.046,-.362),(596,.054,.53),
                              (616,.061,.189),(639,.04,.53),(763,.061,-.42),(816,.048,.62),(849,.093,-.024),(887,.073,-.03)]:
        for j in range(3):
            x=tlen(.319)
            p=rng.uniform(183.,397.)
            rattle=osc(x,p)*pulse(x,.0016,.017)+.617*osc(x,p*1.976)*pulse(x,.0004,.036)
            rattle+=.485*sound(x,726.,3327.)*pulse(x,.00041,.0061)
            hit(out,rattle,start+rng.uniform(.433,.894)*j,amp*(1.-.29*j),pos)
        t1=tlen(.845)
        friction=(sound(t1,421.,1442.)*.49+sound(t1,2178.,9267.)*.21)
        hit(out,friction*near(t1,.177,.089)*(1.+.169*osc(t1,27.64+undulate(t1,41.,7.23))),start-2.114,amp*.35,pos)
    # Soft hiss behind the side of the head, broken by the seal as the head turns.
    t=clock()
    e=cue(t,[(1,.23),(76,.54),(104,.477),(211,.58),(217,.95),(246,.79),(260,1.1),(277,.82),(300,.53),
             (306,.27),(411,.16),(433,.0),(537,0.),(544,.82),(560,.642),(577,.361),(604,.13),(614,0.),(1057,.0)])
    out+=wash(t,1239,8567,.341)*(e*.0137)[:,None]
    return echo(out,.213,.193,.0025,303,8110,True)

def breath():
    out=blank()
    # The second phase of the intake pulls against the valve. No spoken words.
    for start,length,weight,inlet in [
        (39,1.32,.216,True),(81,1.84,.263,False),(142,1.39,.245,True),(182,1.18,.218,False),
        (215,1.219,.721,True),(245,.368,.394,False),(259,.827,.766,True),(284,1.52,.477,False),
        (327,.971,.384,True),(357,.841,.309,False),(378,1.21,.483,True),(413,.905,.292,False),
        (446,1.04,.216,True),(490,.537,.095,False),(540,.387,.541,True),(554,.891,1.,True),
        (577,.533,.608,False),(596,.896,.923,True),(621,.486,.331,False),(653,.648,.339,True),
        (676,1.11,.349,False),(747,.637,.338,True),(773,.433,.266,False),(792,1.42,.361,True),(831,.781,.429,False)]:
        t=tlen(length)
        freq=117. if inlet else 85.
        hiss=sound(t,680,2843,2)*.413+sound(t,1740,5130,2)*.197
        whistle=sound(t,359.,608.,2)*.371+sound(t,149.,468.,2)*.366
        grain=sound(t,972.,1160.,2)*.26
        whistle+=.116*osc(t,(1.+undulate(t,21.,.042))*(freq+18.*osc(t,.6)))
        strain=1.+.09*undulate(t,24.)+.027*osc(t,61.21)
        if inlet:
            contour=env(t/length,[(.0,.0),(.052,.338),(.139,.776),(.32,.849),(.58,.517),(.76,.48),(.98,.069),(1.,0.)])
            pressure=1.017*grain+.9*whistle+hiss
        else:
            contour=env(t/length,[(.0,.0),(.073,.613),(.201,.732),(.451,.823),(.754,.463),(.926,.169),(1.,0.)])
            pressure=.671*grain+1.046*whistle+.739*hiss
        hit(out,pressure*strain*contour,start,.138*weight,-.134 if inlet else .138)
        x=tlen(.096)
        movement=sound(x,188.,586.)*pulse(x,.0013,.0123)+.886*osc(x,227.)*pulse(x,.0003,.0082)
        hit(out,movement,start-.51,.064*weight,-.282)
        hit(out,movement,start+1.05,.032*weight,.124)
    out=echo(out,.261,.187,.004,130.,3311,True)
    # A real double pulse, with the breath held in the silence before the apparition.
    for i,frame in enumerate([207,233,258,282,304,325,346,367,387,407,426,445,464,482,500,517,533,548,563,577,590,602,614,626,638,650,662,674,686,698,709,720,731,742,753,764,775,786,797,808,819,830,841]):
        amp=np.interp(frame,[202.,260.,361.,429.,465.,516.,539.,554.,597.,614.,697.,752.,807.,851.],
                      [.0,.044,.058,.029,.064,.087,.144,.158,.154,.077,.062,.059,.078,.131])
        t=tlen(.433)
        for lag,gain,tone in [(0.,1.,49.),(2.37,.65,64.)]:
            x=osc(t,tone+40.*np.exp(-t*21.))*pulse(t,.0054,.049)
            x+=sound(t,46.,111.)*.27*pulse(t,.005,.068)
            hit(out,x,frame+lag,amp*gain,.018)
    return out
def chitin():
    out=blank()
    # Hold a small metallic friction upstream of the first cut into the eyes.
    for i,(frame,span,w,p) in enumerate([(302,2.41,.022,.64),(389,1.03,.026,-.73),(439,1.648,.015,-.21),(461,2.73,.026,.23),
         (480,1.041,.029,.64),(501,1.431,.053,-.59),(510,.561,.053,.45),(520,.71,.074,.37),(535,1.15,.116,-.07),
         (557,.736,.042,-.52),(571,1.058,.052,.16),(592,1.316,.097,.36),(617,2.152,.069,.71),(654,1.72,.061,-.33),
         (683,2.48,.083,-.44),(704,1.39,.091,.46),(721,1.18,.059,-.18),(747,1.42,.071,-.31),(777,2.079,.074,.41),(805,1.166,.071,.532)]):
        t=tlen(span)
        body=env(t/span,[(0,.0),(.087,.332),(.396,1.),(.611,.27),(.741,.411),(1.,0.)])
        friction=undulate(t,rng.uniform(24.,78.))
        grain=np.clip(abs(friction)*.751+.09,.02,1.24)
        pitch=rng.choice([98.,128.,147.,289.,187.])*(1.-.23*t/span+.094*osc(t,1.6)+undulate(t,51.,.021))
        r=.451*osc(t,pitch)+.304*osc(t,pitch*3.483)+.21*osc(t,pitch*5.417)
        rub=.431*sound(t,211.,1311.)+.269*sound(t,1138.,3431.)
        hit(out,(r*grain+rub*np.sqrt(grain))*body,frame,w,p+.181*np.sin(5.1*t))
        for f in rng.uniform(0.,span,round(11.*span)+3):
            t1=tlen(.091)
            a=osc(t1,rng.uniform(461,1307))*pulse(t1,.00054,.0067)
            a+=.461*sound(t1,1359.,8793.,2)*pulse(t1,.00031,.00455)
            hit(out,a,frame+f*24,rng.uniform(.264,1.371)*w*(.3+.7*np.sin(np.pi*f/span)),p)
    # Nail strikes excite modes of the glass rather than a row of identical clicks.
    for frame,w,p in [(440,.118,-.41),(472,.069,.47),(491,.21,-.53),(502,.24,.623),(513,.671,-.16),(516,.46,.25),
       (521,.4,-.24),(527,.69,.18),(532,.841,-.4),(538,1.,.12),(609,.584,-.332),(615,.519,.66),(631,.533,.41),
       (649,.54,-.27),(667,.374,.31),(687,.726,-.61),(701,.846,.38),(709,.704,-.275),(726,.719,.48),(743,.748,.01),(773,.492,-.63),(813,.633,.34)]:
        t=tlen(.781)
        detune=rng.uniform(.91,1.09)
        ring=np.zeros_like(t,dtype='f')
        for f,a,decay in [(126,.884,.051),(335.,.771,.099),(728,.321,.055),(1763,.233,.227),(2441,.109,.141),(3719,.11,.057)]:
            ring+=a*osc(t,f*detune*(1.+.029*np.exp(-t/.0041)))*pulse(t,.00046,decay)
        click=sound(t,354,11879)*pulse(t,.00028,.006)*.968
        hit(out,ring+click,frame,.097*w,p)
        hit(out,ring,frame+.54,.026*w,-.82*p)
    # The pilot hears the shape of the creature before the wide shot arrives.
    for f,dur,note,vol,pan in [(417,6.3,43.65,.031,-.53),(441,5.41,65.41,.024,.339),
          (555,5.784,39.02,.067,-.66),(601,6.173,55.13,.084,.428),(665,4.43,34.16,.07,-.217),
          (730,4.96,42.43,.071,.496),(762,3.56,29.26,.121,-.38)]:
        t=tlen(dur);u=t/dur
        base=note*env(u,[(0,1.81),(.244,1.2),(.518,.84),(.94,.69),(1.,.67)])
        base*=1.+.074*osc(t,3.9)+undulate(t,37.,.043)
        larynx=osc(t,base)+.396*osc(t,2.001*base+.39)+.651*osc(t,3.01*base+.12)
        rasp=np.tanh(2.84*larynx+.411*sound(t,23,463))*sound(t,73.,318.,2)
        throat=larynx+.324*rasp+.253*sound(t,38.,189.)
        y=env(u,[(0,.0),(.13,.291),(.427,1.),(.573,.618),(.709,.73),(1.,.0)])
        hit(out,throat*y,f,vol,pan*np.cos(np.pi*u))
    return echo(out,1.74,.314,.032,76.,4944.)

def voice(t,fundamental,part='alto',breath0=.02):
    """Band-limited source with an inharmonic bow and a moving harmonic comb.
    The almost-human chord never uses a word or a recorded singer."""
    p=np.cumsum(fundamental,dtype=np.float64)/SR
    if part=='strings':
        # Continuously drifting bridge and hair noise with independent front desks.
        saw=(p%1.)*2.-1.
        saw+=.314*np.sin(TAU*(p*1.0063+.15))+.458*np.sin(TAU*p*1.9961)
        saw+=sound(t,330,6407)*breath0
        tone=filterbank(saw,56.,2877.,3)*.739+filterbank(saw,196.,841.,2)
        tone+=.214*filterbank(saw,1211.,1812.,2)+.128*filterbank(saw,2144.,2741.,2)
        return unit(tone)
    raw=np.tanh(np.cos(TAU*p)*2.137+.416*np.sin(2*TAU*p))+np.sin(TAU*p*.9973)*.319
    if part=='horn':
        raw+=.358*np.tanh((p%1.-.5)*4.3)+.073*sound(t,43,422)
        high=filterbank(raw,331,674,2)
        return unit(filterbank(raw,31,932)*1.041+.46*high+.323*filterbank(raw,629,1198))
    vowels={'alto':[(695,133,1.22),(1290,194,.751),(2576,291,.331),(3136,157,.17)],
            'tenor':[(494,116,.882),(901,178,1.114),(2183,246,.444),(2677,183,.266)],
            'vowel':[(345,96,.953),(994,161,.671),(2224,357,.291),(2931,186,.173)]}
    v=.297*raw
    # Two independent vocal tracts with a small pressure change.
    source=(p%1.)-.5+.053*sound(t,236,5947)
    source+=.094*np.sin(2.*TAU*p+.27)
    for center,band,amp in vowels[part]:
        b,a=signal.iirpeak(center,center/band,fs=SR)
        v+=signal.lfilter(b,a,source).astype('f')*(amp*2.381)
    v+=breath0*sound(t,320.,3890.)
    return unit(filterbank(v,56.,4340))
def section(out,start,stop,notes,part,gain,attack=.3,release=.36,swell=.5,divisi=2,glide=.0):
    dur=(stop-start)/FPS;t=tlen(dur);u=t/dur
    attack=min(attack,dur*.276);release=min(release,dur*.281)
    shape=env(t,[(0.,.0),(attack,.68),(dur*max(.306,min(.699,swell)),1.),(dur-release,.652),(dur,.0)])
    for i,value in enumerate(notes):
        if isinstance(value,tuple):
            note,w=value
        else:note,w=value,1.
        hz=Hz(note);offset=rng.uniform(.0,TAU)
        for j in range(divisi):
            center=(i+(j+.5)/divisi)/len(notes)
            vib=(.00241 if part in ('horn','vowel') else .00593)*osc(t,rng.uniform(4.43,5.89),offset+j*2.18)
            drift=undulate(t,2.86,.00211 if part!='strings' else .00313)
            tuner=rng.uniform(-.0067,.0067)
            base=hz*(1.+tuner+vib*shape+drift+glide*(1.-u)**3+.0018*undulate(t,7.41))
            phrase=voice(t,base,part)
            dynamics=np.clip(1.+.123*undulate(t,1.93)+.011*undulate(t,14.),.67,1.21)
            st=phrase*dynamics*shape
            pan=(center-.5)*1.371+np.sin(TAU*t*.063+offset)*.117
            if hz<92:pan*=.312
            hit(out,st,start,gain*w/np.sqrt(len(notes)*divisi),pan)
def orchestration():
    out=blank()
    # A minor second is missing from the cadence. At the end the released
    # note comes back as an open sixth over D, while the cloud is still moving.
    for args in [
        (-21,129,[26,(33,.48),38],'horn',.0293,1.61,1.43,.43,2,-.043),
        (38,161,[(50,.74),57,62.07],'strings',.0138,1.914,1.26,.59,2),
        (70,184,[29,36,41],'horn',.031,1.446,1.373,.58,2,-.021),
        (95,208,[33,43,(48,.673)],'strings',.0193,1.77,1.846,.54,2),
        (148,231,[26,(45,.69)],'horn',.041,.62,1.24,.46,2,-.019),
        (184,263,[50,51,(60,.413)],'strings',.0164,1.2,1.24,.54,2,-.031),
        (224,317,[33,38,39.08],'strings',.019,1.74,1.19,.72,3,-.073),
        (264,378,[27,(34,.53),(45,.445)],'horn',.052,1.07,1.84,.49,3,.061),
        (299,429,[38,45,(53,.813),(62,.216)],'strings',.0231,1.04,1.39,.57,2,.027),
        (353,448,[26,33,38,(50,.419)],'horn',.042,1.074,1.43,.5,2),
        (383,474,[46.,53,62.05],'vowel',.0133,1.6,1.74,.47,3),
        (430,537,[50.1,(51.,.83),(62.01,.539)],'strings',.0123,1.77,2.14,.52,2,-.011),
        (507,575,[31,32.02],'horn',.021,.639,.621,.437,1,.07),
        (546,619,[37.,38.04,(55.,.333)],'strings',.027,.894,.776,.71,2,-.099),
        (578,687,[26.,33,42,45.17],'horn',.066,1.239,1.556,.44,2,-.046),
        (594,701,[50,56.11,(62,.771)],'strings',.0221,1.11,1.37,.56,3,.043),
        (603,715,[45.04,(53,.834),57.08],'tenor',.027,1.467,1.38,.526,2,-.061),
        (632,743,[(53,.81),55.82,62.7],'alto',.019,1.06,1.53,.573,3,-.051),
        (675,757,[22,34,41,46.05],'horn',.054,.774,.651,.34,2,-.044),
        (692,793,[49.,52.05,58.95,(65.04,.72)],'strings',.023,1.13,.984,.53,3,.011),
        (696,822,[41.16,46,53.09,55.97],'vowel',.026,1.74,1.993,.498,2,-.031),
        (718,853,[57.1,60.91,(63.,.723)],'alto',.0381,1.93,.738,.66,3,-.041),
        (735,837,[25,32.11,41,44],'horn',.0661,1.183,.787,.51,2,-.033),
        (773,852,[49.,50.,(56.03,.733),(61,.423)],'tenor',.035,1.065,.281,.656,3,-.013),
        (797,853,[26,27.06,38,(45,.63)],'horn',.076,.581,.167,.716,3,-.176),
        (807,852,[45,51.,57.,63.08],'strings',.038,.711,.179,.66,2,-.078),
        (863,921,[39.13,(40.,.873)],'vowel',.012,1.08,.746,.41,2,-.172),
        (894,996,[26,33,38,45],'horn',.0543,1.729,1.317,.47,3,-.052),
        (903,985,[50,57,62],'vowel',.0236,1.886,1.163,.39,3),
        (910,980,[50,57,62,64],'strings',.0269,1.325,.847,.456,3,-.041),
        (937,1014,[31,38,45,(47,.727)],'horn',.051,.712,.974,.416,2),
        (948,1025,[50,55,59,64,71],'strings',.0214,.803,.891,.515,3),
        (969,1075,[26,33,38,45,(54,.713)],'horn',.068,.729,1.267,.477,3,-.027),
        (981,1077,[42,50,57,61.99],'tenor',.021,.918,1.2,.47,2),
        (989,1065,[62,66,69,76],'strings',.0245,.881,.91,.59,3,-.012),
        (1011,1078,[50,(54,.81),57.02,64,69],'alto',.0163,.773,.864,.588,3)
    ]:section(out,*args)
    return echo(out,2.863,.274,.034,87.,5236.)
def timpani(out,frame,f,g,p=.0):
    t=tlen(2.94)
    partial=np.zeros_like(t,dtype='f')
    for k,a,r in [(1.,1.0,.741),(1.505,.561,.449),(1.987,.369,.356),(2.14,.189,.164),(2.684,.097,.211),(3.489,.194,.114),(5.137,.084,.083),(6.3,.0931,.058)]:
        tone=osc(t,f*k*(1.+.241*np.exp(-t*17.)+.061*np.exp(-t*4.1)),rng.uniform(.0,TAU))
        partial+=a*pulse(t,.0027,r)*tone
    tap=sound(t,388.,2220.)*.421+sound(t,162.,671.)
    hit(out,partial+.515*tap*pulse(t,.0011,.031),frame,g,p)
def cup(out,frame,f,g,p=.0,reverse=False):
    t=tlen(4.17)
    ph=np.zeros_like(t,dtype='f')
    for k,a,r in [(1.,.92,1.27),(1.0041,.761,1.01),(2.001,.62,.911),(2.414,.194,.345),(3.018,.109,.244),(5.563,.119,.167),(9.83,.031,.074)]:
        ph+=a*osc(t,f*k*(1.+.0041*np.exp(-t*3.62)),rng.uniform(.0,TAU))*pulse(t,.0017,r)
    ph+=sound(t,1100,6450)*pulse(t,.0005,.007)*.041
    if reverse:hit(out,ph[::-1].copy(),frame-4.17*24,g,p)
    else:hit(out,ph,frame,g,p)
def bronze():
    out=blank()
    # Six metallic notes, grouped 3 / 1 / 2 like the marks on the hull.
    for f,n,p,a in [(11,62,-.568,.027),(22,69,-.339,.021),(32,65,-.122,.023),(46,61,.079,.03),
                    (61,57,.248,.025),(73,62,.495,.031),(116,50,.34,.018),(145,57,.11,.016),
                    (205,61,-.36,.019),(219,62,.46,.012),(252,57,.24,.011),(277,61,-.46,.019),
                    (302,50,-.149,.024),(359,45,-.47,.017),(394,50,.26,.051),(435,57,-.37,.013),
                    (474,62,.616,.012),(497,61,-.22,.016),(522,50,.37,.018),(540,51,.12,.022),
                    (556,38,-.24,.016),(591,43,.166,.019),(604,38,.214,.029),(685,46,.381,.026),
                    (716,49,-.54,.021),(750,38,-.38,.027),(787,50,.42,.016),(826,51,-.29,.023),
                    (884,57,-.21,.017),(925,50,.234,.024),(937,62,-.437,.037),(949,69,-.23,.024),
                    (960,66,-.08,.027),(975,71,.13,.034),(988,69,.28,.029),(1000,74,.49,.048),(1031,62,.1,.034)]:
        cup(out,f,Hz(n),a,p)
    for f,n,g,p in [(85,50,.016,.38),(156,45,.019,-.51),(301,38,.022,.313),(509,61,.014,.51),(539,38,.029,-.056),
        (605,38,.031,-.534),(748,57,.019,-.36),(849,50,.022,.491),(937,50,.028,-.48),(1000,50,.034,.32)]:
        cup(out,f,Hz(n),g,p,True)
    for f,n,g in [(7,26,.063),(46,33,.048),(84,26,.088),(110,33,.042),(138,26,.076),(157,29,.062),(181,31,.062),(208,26,.093),
       (227,33,.047),(261,33,.053),(286,27,.067),(301,26,.161),(308,33,.046),(333,26,.063),(364,33,.056),(393,26,.107),
       (420,38,.038),(480,33,.042),(514,27,.043),(538,26,.087),(557,31,.045),(581,26,.046),(595,26,.071),(605,26,.169),
       (610,38,.084),(632,33,.078),(659,26,.11),(680,34,.053),(685,22,.134),(700,29,.066),(719,22,.076),(734,34,.077),
       (746,25,.16),(755,37,.072),(772,32,.088),(792,25,.121),(803,37,.051),(814,25,.09),(826,26,.111),(837,33,.074),
       (843,26,.072),(850,26,.158),(886,33,.067),(918,26,.065),(937,26,.135),(950,33,.061),(961,38,.078),
       (975,31,.104),(988,38,.072),(1001,26,.153),(1014,33,.071),(1025,38,.081),(1038,26,.127),(1049,33,.074)]:
        timpani(out,f,Hz(n),g,rng.uniform(-.27,.27))
    return echo(out,2.64,.297,.029,59,4317)

def limit(bus,transfer=False):
    # One detector for both channels. Preserve stereo geometry and low transients.
    bus=filterbank(bus,22.,19000.,2)
    peak=np.max(np.abs(bus),axis=1)
    measured=math.sqrt(float(np.mean(bus*bus)))
    k=.128/max(measured,.0005)
    true0=ndimage.maximum_filter1d(peak*k,size=int(SR*.057),mode='nearest')
    ramp=ndimage.uniform_filter1d(true0,size=int(.021*SR))
    scale=np.minimum(1.,.839/np.maximum(.004,ramp))
    # Mild saturation followed by a stereo post-trim.
    result=.973*np.tanh((k*1.127*scale)[:,None]*bus)
    if transfer:
        # The same linked gain and pointwise soft saturation are applied
        # to all busses. Their sum follows the nonlinear full-mix print.
        g=(k*1.127*scale)[:,None].astype('d')
        z=g*bus.astype('d')
        slope=.973*g*np.divide(np.tanh(z),z,out=np.ones_like(z),where=np.abs(z)>1.e-11)
        return result.astype('f'),slope
    return result.astype('f')
STEMS=[('01_Flight',wind,.737),('02_Thunder',thunder,.949),('03_Acrylic',water_and_seals,.92),
       ('04_Breath',breath,.923),('05_Mirage',chitin,.847),('06_Choir_and_strings',orchestration,1.89),('07_Marks',bronze,1.127)]

def last_look(track,i):
    # Begin hearing the interior a fraction before the reverse angle.
    # There is no dead silence. As the pilot shuts his eye the choir and air
    # narrow to bone conduction, then the first clap re-opens the stereo field.
    start,stop=806,867
    window=slice((start-1)*2000,(stop-1)*2000)
    t=clock(start,stop)+sec(start)
    v=track[window].copy()
    depth=cue(t,[(806,0.),(815,.01),(818,.24),(821,.77),(824,.918),(831,.937),
                 (840,.982),(843,.99),(845,.934),(848,.112),(850,.04),(858,0.),(867,0.)])
    if i==3:
        gain=cue(t,[(806,1.),(816,1.),(821,1.61),(827,1.19),(834,1.55),(840,1.02),
                    (844,.22),(848,.42),(852,1.),(867,1.)])
        track[window]=v*gain[:,None]
        x=tlen(.61)
        edge=sound(x,217.,494.)*.547+sound(x,915.,2220.)*.365+sound(x,3050.,5680.)*.102
        rag=env(x,[(.0,.0),(.049,.341),(.13,.943),(.237,.52),(.296,.609),(.379,.284),(.51,.019),(.61,.0)])
        hit(track,edge*rag*(1.+undulate(x,37.,.062)),817.72,.167,-.062)
        for f,tone,level in [(824.3,63.,.256),(826.95,49.,.127),(837.81,61.,.173),(840.53,52.,.075)]:
            x=tlen(.228)
            pulse0=osc(x,tone+47.*np.exp(-x*45.))+.18*sound(x,57.,160.)
            hit(track,pulse0*pulse(x,.006,.043)*env(x,[(.166,1.),(.228,0.)]),f,level,.034)
    else:
        low=filterbank(v,0.,[265,211,712,0,354,274,218][i],2)
        mid=low.mean(axis=1,keepdims=True)
        transmitted=.263*low+.737*mid
        g=[.43,.34,.52,0,.24,.375,.299][i]
        track[window]=v*(1.-depth[:,None])+g*transmitted*depth[:,None]
    if i==0:
        # Let the last note hang behind the passing air. Its movement and
        # rapidly falling pitch lead the wing out of the right of the frame.
        x=tlen(1.95)
        turn=.5+.5*np.tanh((x-1.24)*6.7)
        amp=env(x,[(0.,0.),(.91,.282),(1.16,.754),(1.26,1.),(1.42,.779),(1.76,.206),(1.93,.017)])
        air=.45*sound(x,50.,206.)+.31*sound(x,227.,1840.)+.15*sound(x,1167.,6012.)
        hum=.11*osc(x,633.-316.*turn)+.49*osc(x,125.-70.*turn)
        hit(track,(air+hum)*amp,1010,.19,-.59+1.30*turn)

def main():
    global rng
    cli=argparse.ArgumentParser()
    cli.add_argument('--dest',type=Path,default=ROOT/'sound')
    cli.add_argument('--stems',action='store_true')
    cli.add_argument('--reconstruct',action='store_true')
    cli.add_argument('--eye-cut',action='store_true',help='Print the reverse-angle mix with a breathing pre-lap')
    cli.add_argument('--trim',type=float,default=0.)
    cli.add_argument('--picture',type=Path,help='Wing motion JSON. Also print seven finished, synchronized busses.')
    cli.add_argument('--from-stems',type=Path,help='Read premixes from this folder instead of the destination.')
    args=cli.parse_args()
    output=args.dest
    output.mkdir(parents=True,exist_ok=True)
    if args.stems:(output/'premix').mkdir(exist_ok=True)
    source=args.from_stems or output/'premix'
    if args.picture:
        if not (args.reconstruct and args.eye_cut):raise ValueError('Supply --reconstruct --eye-cut with --picture')
        if (output/'Nocturne_Reprise.wav').exists() or (output/'dubs').exists():raise FileExistsError('Choose a fresh --dest')
        from flight_sound import Session
        desk=Session(args.picture)
        busses=[]
    bus=blank()
    for i,(stem,fn,w) in enumerate(STEMS):
        rng=np.random.default_rng(937631+241*i)
        filename=source/(stem+'.wav') if args.reconstruct else output/'premix'/(stem+'.wav')
        if args.reconstruct:
            rate,track=wavfile.read(filename)
            assert rate==SR and track.dtype==np.float32
        else:
            track=fn()
        assert track.shape==bus.shape and np.isfinite(track).all()
        print(stem,round(float(np.std(track)),4),round(float(np.max(abs(track))),3),flush=True)
        if args.stems and not args.reconstruct:wavfile.write(filename,SR,track.astype('f'))
        if args.eye_cut:
            rng=np.random.default_rng(721140+i)
            last_look(track,i)
        if args.picture:track=desk.perform(i,track,sys.modules[__name__])
        if i==0:
            a0=cue(clock(),[(1,.691),(70,.812),(93,1.08),(191,1.06),(233,.806),(267,.932),(303,1.128),(413,.877),(440,.78),(549,.69),
                      (663,.814),(751,.663),(842,.601),(905,.749),(935,.668),(960,.633),(984,.761),(1040,.942),(1057,.86)])
            contribution=track*(a0*w)[:,None]
        elif i in [5,6]:
            a0=cue(clock(),[(1,1.051),(66,1.277),(174,1.053),(242,1.156),(301,.939),(364,1.074),(408,1.01),(455,.863),(536,.672),(566,.748),
                       (619,.967),(733,1.036),(843,1.),(861,.811),(909,1.016),(949,1.207),(998,1.163),(1030,1.159),(1057,.87)])
            contribution=track*(a0*w)[:,None]
        else:contribution=track*w
        bus+=contribution
        if args.picture:busses.append((stem,contribution))
        del contribution,track
    t=clock()
    contour=cue(t,[(1,0.),(5,.728),(10,1.),(81,1.),(146,.93),(190,1.),(219,1.024),(303,.946),(382,.961),
                  (407,.936),(443,.914),(485,.832),(528,.878),(541,.635),(558,.759),(576,.794),(600,.823),(610,1.),
                  (695,.93),(721,.93),(745,.991),(824,1.),(851,.979),(859,.714),(879,.913),(888,.977),(898,.746),
                  (908,.532),(921,.839),(939,.99),(973,1.),(1041,1.),(1049,.779),(1057,.0)])
    if args.picture:
        out,transfer=limit(bus*contour[:,None],transfer=True)
    else:out=limit(bus*contour[:,None])
    out*=10.**(args.trim/20.)
    peak=float(np.abs(out).max())
    assert peak<.8999,peak
    out[0]=0;out[-1]=0
    if args.picture:
        desk.finish(output, busses, contour, transfer * 10.**(args.trim/20.), out, sys.modules[__name__])
    path=output/('Nocturne_Reprise.wav' if args.picture else 'Last_blink.wav' if args.eye_cut else 'Nocturne_source.wav')
    wavfile.write(path,SR,out)
    print(path.name,len(out),round(20*math.log10(peak),3),round(20*np.log10(float(np.std(out))),3),flush=True)
if __name__=='__main__':main()

