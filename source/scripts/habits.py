"""Costume fittings. Closed across the shoulder and around the hose.
Coordinates are local to the fictional characters in the film."""
from edit import *
from seat import visible
def around(S,actor):
    cn=actor['costume']=='CN'
    cap=get('Helmet',actor.children_recursive)
    active('38   WARDROBE    |    Wool and antique nickel')
    start=set(actor.children_recursive)
    import brim
    brim.return_arc(cap)
    def retire(ob):
        ob.animation_data_clear();ob.hide_viewport=True;ob.hide_render=True
    for ob in actor.children:
        if ob.name.startswith(('Layered shoulder','Yoke hem','Kevlar stitching','Harness plate','Jacket',
                               'Quilted flight sleeve','Sleeve seam','Shoulder yoke','Sleeve pocket','Pocket binding','Zipper',
                               'Buckle','Latch','Twill  /  bound lead','Shoulder cable','Woven intercom lead','Curled edge',
                               'Pressure collar','Shaped welt','Soft stitching','Snap on collar','Double-needle seam')):
            retire(ob)
    # Two depths of canvas, with a bias grain around the sternum.
    tone=('171e22','37464b') if cn else ('242824','444942')
    cloth=surface('Dresser   /   ripstop',tone[0],.022,.719,.053,pattern=(71,tone[1],.89),bump=(1322,.617,.000477),sheen=.087)
    dark=mat('Suit   |   web');oiled=mat('Suit   |   welting')
    ink=mat('Cuff   /   oil resistant');piping=mat('Suit   |   trim')
    steel=mat('Cuff   /   machined')
    aged=surface('Dresser   /   brass beneath grey oxide','332d26',.831,.341,.179,pattern=(213,'786b51'),bump=(744,.196,.000138))
    band=surface('Dresser   /   bias tape','141a1d',.041,.514,.039,pattern=(157,'303a3a',.89),bump=(1741,.364,.000453),sheen=.084)
    silk1=surface('Dresser   /   edge cord','3d332a',.049,.631,.022,pattern=(328,'886657'),bump=(967,.141,.00026))
    def weave(m,amp):
        t=m.node_tree;n=t.nodes.get('Principled BSDF')
        setin(n,'Specular IOR Level',.232)
        tc=next(s for s in t.nodes if s.type=='TEX_COORD')
        map1=node(t,'ShaderNodeMapping',-925,-668,Rotation=(.13,.286,.274))
        plug(t,tc,'Object',map1,0)
        norm=n.inputs['Normal'].links[0].from_socket
        for j,d in enumerate(('X','Z')):
            y=-823-441*j
            field=node(t,'ShaderNodeTexWave',-506,y,Scale=558. if j==0 else 428.,Distortion=2.619,Detail=4.81)
            field.bands_direction=d
            plug(t,map1,0,field,0)
            b=node(t,'ShaderNodeBump',-161,y,Strength=amp,Distance=.00029)
            plug(t,field,0,b,'Height');t.links.new(norm,b.inputs['Normal']);norm=b.outputs[0]
        t.links.new(norm,n.inputs['Normal'])
    weave(cloth,.246);weave(band,.294)
    prof=np.array(smooth([
        (-.137,.11,.029,-.104),(-.148,.179,.051,-.144),(-.169,.217,.06,-.146),
        (-.199,.267,.115,-.156),(-.248,.292,.147,-.178),(-.314,.304,.169,-.189),
        (-.393,.314,.179,-.191),(-.501,.316,.194,-.177),(-.619,.298,.207,-.155),
        (-.799,.292,.201,-.155),(-.923,.28,.189,-.147)],17))[::-1].copy()
    def vest(t,a,d=0.):
        z=-.14-.757*t
        w,fore,back=[np.interp(z,prof[:,0],q) for q in prof.T[1:]]
        s=sin(a)
        c=cos(a)
        p=max(0.,c)
        g=.0034*sin(9*a+8.43*t)+.0046*cos(6*a-7.47*t)+.00387*sin(33.6*t+11*a+sin(a*9))
        g+=.0014*sin(84.2*t+7.18*a+2.62*cos(a*13-t*9))+.00111*sin(103*t-14.8*a)
        g+=.0034*max(0.,sin(31*a+7*t+sin(t*11)))**3
        g+=.0092*sin((.7*abs(s)+t)*47.)*exp(-((t-.369)/.253)**2)*abs(s)
        g*=.48+.58*abs(s)
        # The woven tape is laid over a shaped, channelled under-panel.
        press=exp(-((abs(s)-.65)/.183)**2)*p
        g-=.014*press
        return V((s*(w+g+d)+.0101*sin(12*t+.43)*p**13,
                 (back+fore)*.5+(math.copysign(abs(c)**.72,c))*((fore-back)*.5+g+d),
                 z-.00362*cos(a*4.34)*sin(t*17.3)-.025*abs(s)*exp(-t*7.)))
    ts=np.linspace(0.,1.,153)
    suit=grid('Habit  /  canvas',[[vest(t,a) for a in np.linspace(-pi,pi,141,endpoint=False)] for t in ts],cloth,actor,True,False,True)
    def front(t,d,bump=0.):
        return vest(t,d/max(.117,np.interp(-.14-.757*t,prof[:,0],prof[:,1])),.003+bump)
    # Continuous bound zipper tape, two banks of interlocking metal teeth.
    for h in (-1.,1.):
        zs=np.linspace(.075,.856,137)
        strip=grid('Habit  /  waxed zip',[[front(t,h*u,.005+.0019*cos(u*232)) for u in np.linspace(.0003,.032,12)] for t in zs],band,actor,rev=h<0)
        thick=strip.modifiers.new('Facing','SOLIDIFY');thick.thickness=.0036
        for u in [.009,.024,.031]:
            line('Habit  /  cord',[front(t,h*u,.0069) for t in zs],.00198 if u<.02 else .00131,oiled if u>.02 else ink,actor,2)
        chain('Habit  /  lock stitch',[[front(t,h*.021,.0066),front(t+.00451,h*.021,.0066)] for t in np.linspace(.081,.831,108)],.000612,piping,actor,1)
        mesh=[];sides=[]
        for t in np.linspace(.084,.833,84):
            pos=front(t+.00219*h,h*.00331,.00809)
            for j,(r,z) in enumerate(((.00268,-.00197),(.00328,-.00131),(.00328,.00117),(.0026,.00185))):
                a=len(mesh)
                for k in range(8):
                    x=k*tau/8.
                    mesh.append(pos+V((h*r*cos(x)*1.39,r*sin(x),z)))
                if j:
                    for k in range(8):
                        nxt=(k+1)%8
                        sides.append((a+k-8,a+nxt-8,a+nxt,a+k))
                if j in (0,3):sides.append(tuple(range(a,a+8))[::1 if j==3 else -1])
        if h<0:sides=[s[::-1] for s in sides]
        geo('Habit  /  coil teeth',mesh,sides,aged,actor,False)
        for u in [.052,.063,.279,.313]:
            uv=np.linspace(.079,.618,87)
            line('Habit  /  quilting channel',[vest(t,h*(u+.076*sin(t*5.08)),.00381) for t in uv],.00127,dark if u>.1 else piping,actor,1)
        # A long slanted pocket. The last run of its stitching is covered by webbing.
        def slash(t,v):
            return vest(.266+.057*t+.018*v,h*(.109+.438*t-.029*v),.009+.003*(1.-v*v))
        qp=np.linspace(0,1,79)
        lid=grid('Habit  /  pocket lip',[[slash(t,v) for v in np.linspace(-1,1,13)] for t in qp],dark,actor,rev=h<0)
        lid.modifiers.new('Lining','SOLIDIFY').thickness=.0044
        line('Habit  /  blind hem',[slash(t,1.) for t in qp],.00214,oiled,actor)
        chain('Habit  /  bar tack',[[slash(t,.73),slash(t+.016,.73)] for t in np.linspace(.019,.931,34)],.000671,piping,actor,1)
    a=front(.168,.0,.0133)
    box('Habit  /  slide',a,(.021,.013,.026),aged,actor,.00381)
    box('Habit  /  saddle',a+V((0,.0077,-.001)),(.009,.007,.019),steel,actor,.0024)
    ring('Habit  /  suspension ring',a+V((0,.0105,-.011)),.0097,.0097,1,.00209,aged,actor)
    for q in [-1.,1.]:
        silk('Habit  /  textile pull',[a+V((q*.007,.012,-.014)),a+V((q*.005,.016,-.04)),a+V((-.008+q*.007,.028,-.059)),a+V((-.017+q*.001,.022,-.061))],.00287,ink,actor)
    # Soft neck ring. A bias-cut overlap wraps towards the left clavicle.
    def neckline(a,f,d=0.):
        s=sin(a);c=cos(a)
        a1=.007*cos(4*a+3*f)+.006*sin(9*a-.87+1.71*f)+.0021*cos(14*a+7*f)
        r=.174+.021*(1.-f)**.65+.007*sin(pi*f)+a1+d
        r+=.0039*sin(37.*f+3.16*sin(a*3)-a*.8)
        z=-.267+f*(.118+.013*cos(3*a+.77)+.005*sin(8.*a))+.032*c*f
        z-=.021*c+.006*cos(4*a-.3)
        return V((s*r,-.029+r*c*(.912+.089*c),z))
    loop=np.linspace(-.074,tau+.119,159)
    band1=grid('Habit  /  gathered collar',[[neckline(a,v,.0069*sin(2*a)) for a in loop] for v in np.linspace(0,1,52)],dark,actor,rev=True)
    band1.modifiers.new('Plied canvas','SOLIDIFY').thickness=.0078
    for v,r in [(0.,.00493),(.09,.0012),(.875,.0015),(1.,.0065)]:
        line('Habit  /  rolled edge',[neckline(a,v,.0069*sin(2*a)) for a in loop],r,band if v==1. else oiled,actor,3)
    for a in [loop[0],loop[-1]]:
        line('Habit  /  bound return',[neckline(a,t,.0069*sin(2*a)) for t in np.linspace(0,1,62)],.00414,band,actor,2)
    chain('Habit  /  needlework',[[neckline(a,.921,.003+.0069*sin(2*a)),neckline(a+.018,.921,.003+.0069*sin(2*a))] for a in np.linspace(.11,tau,168)],.000675,piping,actor,1)
    def flap(t,f):
        a=.83*t-.361+.052*f
        return neckline(a,.236+f*.461,.018+.00271*sin(t*11.)+.00202*sin(f*pi))
    lid=grid('Habit  /  neck tab',[[flap(t,f) for t in np.linspace(0,1,102)] for f in np.linspace(0,1,17)],cloth,actor,rev=True)
    lid.modifiers.new('Facing','SOLIDIFY').thickness=.0062
    for f in [0.,1.]:line('Habit  /  return',[flap(t,f) for t in np.linspace(0,1,101)],.00221,band,actor,2)
    for t in [.0,1.]:line('Habit  /  binding',[flap(t,f) for f in np.linspace(0,1,51)],.0021,band,actor,2)
    for t in [.129,.371]:
        at=flap(t,.485)
        axis=V((.83*t-.361+.027,1.,0.)).normalized()
        for d1,r,hz,mt in [(.001,.0121,.0048,ink),(.0036,.0109,.0038,aged),(.0056,.0083,.0029,ink),(.0068,.00261,.0014,steel)]:
            disc('Habit  /  press stud',at+d1*axis,axis,r,hz,mt,actor,42,.0006)
    # A small retaining hook on each side, turned about the front strap tangent.
    for h in (-1.,1.):
        def anchor0(x,y,z):
            return V((h*(.163+x-z*.177),.213+y-.154*x+.099*z,-.409+z))
        for y in [-.006,.007]:
            choose=ink if y<0 else steel
            vs=[(-.045,-.038),(.045,-.038),(.052,-.034),(.053,.037),(.048,.042),(-.047,.042),(-.052,.037),(-.052,-.034),(-.045,-.038)]
            pts=[anchor0(u,y,z) for u,z in vs]
            line('Habit  /  frame',smooth(pts,6),.00671 if y<0 else .00474,choose,actor,4)
        for z in [.026,.019,-.024]:
            line('Habit  /  bridge',[anchor0(x,.012,z) for x in [-.052,.052]],.00486,aged if z==.019 else steel,actor,4)
        for x in (-.051,.051):
            for z in (-.027,.023):
                a=anchor0(x,.012,z)
                disc('Habit  /  frame pin',a,(0.,1.,.01),.0071,.0042,aged,actor,32,.00087)
                disc('Habit  /  inset',a+V((0.,.0021,0.)),(0.,1.,.01),.0031,.0009,ink,actor,6,.0002)
        band2=grid('Habit  /  locking tongue',[[anchor0(x,.011+.0056*cos(u*pi),-.020-.191*u) for x in np.linspace(-.038,.038,13)] for u in np.linspace(0,1,21)],band,actor,rev=h>0)
        band2.modifiers.new('Loose end','SOLIDIFY').thickness=.0032
        for x in [-.033,.033]:
            chain('Habit  /  tie',[[anchor0(x,.012+.0056*cos(u*pi),-.020-.191*u),anchor0(x,.012+.0056*cos((u+.019)*pi),-.020-.191*(u+.019))] for u in np.linspace(.054,.924,24)],.00062,silk1,actor,1)
        # Both leads turn around the shoulder into a shaped cable shoe.
        for j in (0,1):
            x=.115+j*.023
            tip=V((h*(x+.169),.094,-.327))
            bend=[(h*x,-.289,-.154),(h*(x+.076),-.185,-.113),(h*(x+.14),-.094,-.134),
                  (h*(x+.148),.029,-.154),(h*(x+.158),.111,-.186),(h*(x+.176),.143,-.255),
                  (h*(x+.177),.142,-.283),tuple(tip),(h*(x+.149),.062,-.348)]
            rad=.0071 if j==0 else .00491
            silk('Habit  /  bound lead',bend,rad,ink,actor,3)
            axis=(V(bend[6])-tip).normalized()
            for dz,wid,dia,mt in [(.01,.021,.0051,band),(.022,.015,.0034,steel),(.031,.0026,.0023,aged),
                                  (.035,.0021,.00269,aged),(.039,.0032,.00206,ink)]:
                disc('Habit  /  shoe',tip+axis*dz,axis,rad+dia,wid,mt,actor,29,.00043)
            ring1=[]
            for r in np.linspace(0.,1.,61):
                ring1.append(tip+axis*(.029+.043*r)+V((.0088*h*cos(tau*4*r),.007*sin(tau*4*r),-.003*sin(tau*4*r))))
            line('Habit  /  crimp',ring1,.00101,band,actor,2)
        shoe=V((h*.293,.088,-.329))
        box('Habit  /  boot',shoe,(.071,.049,.073),band,actor,.013,(.44,h*-.29,h*.212))
        for h2 in [-1.,1.]:
            disc('Habit  /  shoe eye',shoe+V((h2*.023,.025,.003)),(0,1.,.2),.0051,.013,steel,actor,27,.0005)
        # The cap is continuous with the sleeve. The folded edge and needle
        # trail travel around the actual fabric as it meets the shoulder.
        def dart(a,q,d=0.):
            rad=sin(min(q*2.751,1.)*pi*.533)**.491
            wrinkle=.00361*sin(21*q+1.71*sin(a*3.46))+.00314*sin(q*44.+1.691*cos(3.*a))+.00446*cos(6*a-19.*q)
            wrinkle+=.0014*sin(q*96.+1.813*sin(12.*a+3*q))+.00111*sin(q*119.+11*a)+.0018*cos(8*a+7*q)
            wrinkle+=.0061*sin(51*q+3.2*cos(a*3.31))*q-.0036*exp(-((q-.191-.057*sin(a))/.021)**2)
            r=(.119+.008*sin(q*3.818))*rad+wrinkle*(.223+rad*.812)+d
            x=h*(.266+.091*q+.025*sin(pi*q)+.011*rad+(r-.007)*cos(a))
            y=.031+.063*q*q+(r+.007)*1.081*sin(a)
            z=-.216-.498*q+.005*cos(4.*a+7.*q)+.00198*sin(12.*a+sin(29*q))-.018*cos(a)+.028*q*sin(a)
            return V((x,y,z))
        steps=np.linspace(0,tau,123,endpoint=False)
        drape=grid('Habit  /  dart',[[dart(a,q) for a in steps] for q in np.linspace(.0001,1.,126)],cloth,actor,True,h>0,True)
        for q in [.173,.189,.818]:
            path=[dart(a,q+.051*sin(a+.262),.0024) for a in steps]
            line('Habit  /  joint',path,.00126 if q==.189 else .00287,dark,actor,2,True)
        edge=[[dart(a,.193+.051*sin(a+.262),.0034),dart(a+.032,.193+.051*sin(a+.294),.0034)] for a in np.linspace(0.,tau,103,endpoint=False)]
        chain('Habit  /  overlock',edge,.000603,piping,actor,1)
        for a in (-.887,1.179):
            path=[dart(a+.061*sin(7*q),q,.00246) for q in np.linspace(.057,.978,125)]
            line('Habit  /  arm seam',path,.00223,band,actor,2)
        def pocket(t,q,d=.0042):
            return dart(-.667+1.42*t,.282+.416*q+.042*sin(2.93*t),d+.0081*(sin(t*pi)*sin(q*pi))**.845)
        pocket0=grid('Habit  /  utility pocket',[[pocket(t,q) for t in np.linspace(0.,1.,42)] for q in np.linspace(0.,1.,43)],dark,actor,rev=h>0)
        pocket0.modifiers.new('Folded edge','SOLIDIFY').thickness=.0057
        for q in (0.,.046,1.):
            line('Habit  /  welted slit',[pocket(t,q,.0061) for t in np.linspace(0.,1.,64)],.00251,band,actor,2)
        for t in (0.,1.):
            line('Habit  /  bag edge',[pocket(t,q,.0051) for q in np.linspace(0.,1.,64)],.00232,band,actor,2)
        chain('Habit  /  full length zipper',[[pocket(t,.004,.0072),pocket(t,.034,.007)] for t in np.linspace(.09,.928,61)],.00104,aged,actor,2)
        for q in (.179,.813):
            chain('Habit  /  shoulder stitch',[[pocket(t,q,.0057),pocket(t+.012,q+.0007,.0057)] for t in np.linspace(.023,.962,44)],.000574,piping,actor,1)
        side0=pocket(.799,.02,.009)
        ring('Habit  /  pull',side0+V((.001,.0,-.011)),.006,.016,0,.00174,aged,actor,42)
        # Round the side housings into a continuous gasket, behind the enamel.
        contour=[(-.119,.064),(-.085,.105),(-.048,.116),(.028,.113),(.079,.059),(.094,-.036),(.063,-.103),(.021,-.116),(-.052,-.109),(-.102,-.084),(-.127,-.036)]
        def side(a,b,off):
            return V(((.2035-.0098*(a/.117)**2-.009*(b/.119)**2+off)*h,a-.027,b-.014))
        rows=[]
        for u in np.linspace(0,1,15):
            margin=.994-.069*u*u+.006*sin(pi*u)
            rows.append([side(a*margin,b*margin,-.0012-.045*u) for a,b in contour])
        md=grid('Habit  /  contoured earpad',rows,ink,cap,True,h>0)
        bevel(md,.0026,3)
        for j in [3,6]:
            line('Habit  /  slip ring',rows[j],.00182,steel if j==6 else band,cap,2,True)
        # Dished caps and a punched slot in the flange at the jaw.
        for i in range(3):
            pt=side(-.091+i*.019,-.049-(.006 if i==0 else .0),.00216)
            disc('Habit  /  stud',pt,(h,0,0),.0041,.0023,aged,cap,32,.00071)
            disc('Habit  /  punch',pt+V((h*.00132,0.,0.)),(h,0,0),.0018,.00064,ink,cap,6,.00019)
    for ob in set(actor.children_recursive)-start:
        if ob.type not in ('MESH','CURVE'):continue
        if ob.parent==cap and not cn:vis2(ob,1,852)
        else:visible(ob,cn)
def apply_costume(S,info):
    import twill
    lead=get('Hunter · lead')
    guest=next(o for o in S.objects if o.get('costume')=='CN')
    active('38   WARDROBE    |    Wool and antique nickel')
    if not group('Twill  /  load tape',lead.children):twill.suit(S,lead)
    for performer in (lead,guest):around(S,performer)
    info('dressers',len(group('Habit  /  contoured earpad')))
