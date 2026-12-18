"""Sculpted flight suits, two liveries, integral visor, webbing, oxygen hose."""
from studio import *
import tailoring
def livery(p,m,project,cn=False,mark='helmet'):
    """A conformal 3:2 screenprint. Local u goes left to right on the outside of either shell."""
    if 'flag_red' not in m:
        for k,c in [('red','d52c29'),('gold','ffcf34'),('blue','153c81'),('white','e6e4df'),('rouge','d93742'),('edge','0e141b')]:
            m['flag_'+k]=surface('Silk ink  /  '+k,c,.042,.436,.087,bump=(530,.067,.00013))
    prefix=('CN' if cn else 'FR')+' • '+mark+' • '
    painted=mark=='cockpit sill'
    def ink(k):
        if not painted:return m['flag_'+k]
        n='coating_'+k
        if n not in m:
            import finish
            m[n]=surface('Hull enamel  /  '+k,{'red':'b42422','gold':'ffd045'}[k],.193,.477,.085,
                         pattern=(97,{'red':'8f2424','gold':'e1a431'}[k],.29),bump=(246,.112,.00032))
            finish.weather(m[n],False,.398,1.0)
        return m[n]
    def panel(k,a,b,bot,top,d):
        rows=[[project(x,y,d) for x in np.linspace(a,b,19)] for y in np.linspace(bot,top,13)]
        g=grid(prefix+k,rows,ink(k),p)
        if painted:g.visible_shadow=False
        g['art_department']='CN — Vesper' if cn else 'FR — Hunters'
        return g
    if not painted:panel('edge',-.54,30.54,-.54,20.54,0.)
    if cn:
        panel('red',0.,30.,0.,20.,1.)
        for u,v,r in [(5,15,3),(10,18,1),(12,16,1),(12,13,1),(10,11,1)]:
            phi=0 if r==3 else atan2(5-u,15-v)
            pts=[project(u+sin(phi+i*pi/5)*r*(.381966 if i%2 else 1),v+cos(phi+i*pi/5)*r*(.381966 if i%2 else 1),2.) for i in range(10)]
            star=geo(prefix+'gold',[project(u,v,2.)]+pts,[(0,1+(i+1)%10,1+i) for i in range(10)],ink('gold'),p)
            if painted:star.visible_shadow=False
    else:
        for i,k in enumerate(['blue','white','rouge']):
            panel(k,10*i,10*(i+1),0.,20.,1.)
def helmet(p,m,visitor):
    k=m['coal'];j=m['joint'];n=m['nickel'];g=m['gasket'];edge=m['alloy']
    a=m['ivory'] if visitor else m['enamel']
    b=m['alloy'] if visitor else m['enamel']
    c=m['nickel'] if visitor else m['gold']
    visor=m['visor']
    witness=visitor and visor.name.startswith('Witness')
    if witness:
        from gaze import polarise,gaze
        polarise(visor)
        gaze(p)
    ball('Hood',(0,-.026,-.036),(.158,.166,.165),g,p,n=48)
    def shell(phi,theta,layer=0):
        u=sin(phi);v=cos(phi)
        return V(((.186+layer)*u*cos(theta),(.203+layer)*u*sin(theta)-.019,(.199+layer)*v+.01))
    def panel(lo,hi,mat,layer):
        rows=[]
        for i in range(16):
            vs=[]
            for l in range(73):
                t=tau*l/72
                z=(1.89-.35*max(0,sin(t))-.06*cos(2*t))*mix(lo,hi,i/15)
                vs.append(shell(z,t,layer))
            rows.append(vs)
        grid('Composite shell',rows,mat,p,rev=True)
    panel(.004,1.005,b,0)
    panel(.002,.526,c,.001)
    panel(.526,.536,m['ivory'],.001)
    panel(.536,.794,a,.001)
    # Contrasting crown stripes running fore to aft.
    for h in (-1,1):
        rows=[]
        for i in range(31):
            t=-1.95+3.12*i/30
            row=[]
            for l in range(11):
                x=h*(.099+.141*l/10)
                row.append((.189*sin(x),.205*sin(t)*cos(x)-.019,.202*cos(t)*cos(x)+.01))
            rows.append(row)
        grid('Crown band',rows,a,p)
        for r0 in (.101,.241):
            line('Trim',[(h*.1895*sin(r0),.206*sin(t)*cos(r0)-.019,.203*cos(t)*cos(r0)+.01) for t in np.linspace(-1.94,1.16,41)],.00069,c,p,1)
    # Swept shroud and thin frame.
    def face(t,a,l=0):
        x=sin(a)*(.190+l)
        w=1-.36*abs(sin(a))**2
        z=.018+.099*t*w+.04*abs(sin(a))**3-.015*cos(a*1.9)
        return (x,cos(a)*(.234+l-.045*t*t)+.002,z)
    for lift,border,mat in [(0.,1.12,k),(.006,1.,visor)]:
        rows=[[face(q*border,t*border,lift) for t in np.linspace(-1.295,1.295,53)] for q in np.linspace(-1,1,19)]
        if witness and lift==0.:
            for start,end in ((-1.12,-.971),(.971,1.12)):
                grid('Visor surround',[[face(q,t) for t in np.linspace(-1.45,1.45,62)] for q in np.linspace(start,end,7)],mat,p,rev=True)
            for d in [-1,1]:
                grid('Visor surround',[[face(q,t*d) for t in np.linspace(1.27,1.451,8)] for q in np.linspace(-1.12,1.12,21)],mat,p,rev=d>0)
        else:
            plate=grid('Visor wrap',rows,mat,p,rev=True)
            if witness:plate.visible_shadow=False
        for top in [-1,1]:line('Rubber lip',[face(top*border,t*border,lift) for t in np.linspace(-1.295,1.295,53)],.0045 if lift else .0065,edge if lift else g,p)
    silk('Visor rail',[(-.178,.071,.093),(-.137,.155,.125),(0,.185,.138),(.137,.155,.125),(.178,.071,.093)],.009,k,p)
    for h in [-1,1]:
        ball('Comm fairing',(h*.157,-.038,-.046),(.034,.101,.088),k,p,n=36)
        # A single contoured side fairing, with paint projected onto the actual shell.
        ctr=V((h*.183,-.028,-.018))
        contour=[(-.119,.064),(-.085,.105),(-.048,.116),(.028,.113),(.079,.059),(.094,-.036),(.063,-.103),(.021,-.116),(-.052,-.109),(-.102,-.084),(-.127,-.036)]
        def side(y,z,off=0):
            return ((.2035-.0098*(y/.117)**2-.009*(z/.119)**2+off)*h,y-.027,z-.014)
        rows=[[side(y*t,z*t) for y,z in contour] for t in np.linspace(.002,1.,17)]
        grid('Raked ear shell',rows,b,p,True,rev=h<0)
        line('Shell gasket',rows[-1],.0039,g,p,2,True)
        line('Paint pinstripe',rows[-2],.0009,a,p,1,True)
        livery(p,m,lambda u,v,d:side(-.024+h*(u-15)*.00418,.003+(v-10)*.00418,.00105+.00024*d),visitor)
        tailoring.detail(p,m,shell,side,h)
        for i in [0,3,5,8,10]:
            y,z=contour[i]
            ball('Lock',side(y*.88,z*.89,.001),(.0017,.003,.003),edge,p,n=10)
        for x,r,mat in [(.185,.034,k),(.200,.024,edge),(.209,.0085,n)]:
            disc('Latch',(h*x,.054,.047),(h,0,0),r,.014,mat,p)
        silk('Mask strap',[(h*.179,.026,-.083),(h*.157,.108,-.101),(h*.117,.155,-.11),(h*.078,.191,-.116)],.013,edge,p)
        box('Clamp',(h*.127,.144,-.105),(.009,.047,.026),n,p,.003,(0,.1,h*.66))
        silk('Rim',[(h*.171,-.085,-.073),(h*.152,-.12,-.085),(h*.10,-.163,-.087),(0,-.19,-.085)],.007,g,p)
    tube('Oxygen mask',[(0,.169,-.165,.046,.02),(0,.195,-.13,.081,.061),(0,.207,-.082,.09,.05),(0,.22,-.045,.054,.036),(0,.222,-.018,.021,.013)],g,p,n=32,axis=(1,0,0))
    tube('Mask armour',[(0,.215,-.162,.042,.01),(0,.239,-.122,.073,.025),(0,.243,-.089,.073,.024),(0,.249,-.053,.043,.014),(0,.244,-.026,.012,.005)],edge,p,n=30,axis=(1,0,0))
    for d in [-1,1]:
        for i in range(4):
            silk('Louvre',[(d*.012,.263,-.124+i*.009),(d*.035,.26,-.12+i*.009),(d*.052,.252,-.116+i*.009)],.002,j,p)
    disc('Breath coupling',(0,.247,-.142),(0,.7,-.7),.043,.056,k,p,36,.003)
    disc('Bayonet',(0,.262,-.158),(0,.7,-.7),.04,.008,n,p)
    tailoring.underhood(p,m)
    ball('Neck sock',(0,-.035,-.162),(.137,.13,.129),g,p,n=32)
    points=smooth([(0,.261,-.162),(.023,.298,-.21),(.051,.326,-.298),(.095,.36,-.397),(.172,.347,-.48),(.23,.293,-.542),(.238,.183,-.61)],14)
    line('Hose liner',points,.028,g,p,3)
    hose=[]
    for i,v in enumerate(points):
        if i%2==0:continue
        a=(V(points[i+1])-V(points[i-1])).normalized()
        b=a.cross(V((1,0,0))).normalized();u=a.cross(b)
        hose.append([V(v)+.029*(b*sin(t)+u*cos(t)) for t in np.linspace(0,tau,18,endpoint=False)])
    chain('Hose convolutions',hose,.0047,k,p,1,True)
def crew(name,p,loc,sc,m,visitor=False,rear=False):
    root=anchor(name,p,loc);root.scale=(sc,sc,sc)
    root['costume']='CN' if visitor else 'FR'
    coal=m['coal'];g=m['gasket'];n=m['nickel'];h=m['suit'];st=m['tape']
    box('Seat tub',(0,-.25,-.54),(.67,.22,.96),coal,root,.065,(-.15,0,0))
    box('Headrest',(0,-.272,-.024),(.415,.121,.386),g,root,.029,(-.146,0,0))
    box('Rear shell',(0,-.353,-.023),(.449,.093,.421),coal,root,.016,(-.14,0,0))
    for i in range(8):
        box('Rear shell flange',(0,-.397-.005*i,-.157+.039*i),(.439,.018,.013),m['alloy'],root,.004,(-.14,0,0))
    for s in [-1,1]:
        silk('Seat wiring',[(s*.147,-.397,-.131),(s*.193,-.419,.016),(s*.107,-.462,.139),(s*.03,-.393,.174)],.009,coal,root)
        for w in range(2):
            silk('Harness webbing',[(s*(.157+w*.02),-.127,-.208),(s*(.169+w*.02),-.189,-.121),(s*(.18+w*.02),-.221,.123),(s*(.167+w*.02),-.346,.179),(s*(.13+w*.02),-.401,.136)],.013,st,root)
    for a1 in (-1,1):
        box('Seat cheek',(a1*.216,-.261,-.059),(.032,.134,.338),g,root,.009,(-.149,0,a1*.09))
        for q in range(5):
            box('Seat cheek inset',(a1*.234,-.242,-.157+q*.047),(.006,.042,.024),m['alloy'],root,.004,(-.183,.13*a1,.03*a1))
        box('Harness anchor',(a1*.178,-.241,.15),(.05,.071,.046),n,root,.006)
        silk('Headrest piping',[(a1*.221,-.168,.102),(a1*.228,-.19,.169),(0,-.206,.177)],.004,st,root)
        for zz in [-.152,.036,.112]: disc('Recessed pin',(a1*.239,-.226,zz),(a1,0,0),.012,.005,n,root,16)
        box('Seat rail',(a1*.309,-.273,-.493),(.041,.075,.66),m['alloy'],root,.007,(-.14,0,0))
    tube('Jacket',[(0,.032,-.93,.257,.15),(0,.024,-.642,.321,.203),(0,.014,-.44,.345,.188),(0,-.017,-.283,.283,.16),(0,-.029,-.207,.157,.132)],h,root,n=36,axis=(1,0,0))
    for side in (-1,1):
        tailoring.sleeve(root,m,side)
        seg=[(side*.213,-.211,-.325,.039,.033),(side*.219,-.077,-.251,.046,.036),(side*.205,.089,-.267,.044,.032),(side*.16,.162,-.435,.043,.02),(side*.123,.236,-.674,.042,.014)]
        tube('Webbing',seg,st,root,n=12,axis=(1,0,0))
        for h1 in [-.033,.033]:silk('Piped edge',[(x+h1,y+.006,z+.015) for x,y,z,*_ in seg],.004,coal,root)
        box('Buckle',(.168*side,.183,-.42),(.107,.062,.139),m['alloy'],root,.012,(.28,.1*side,0))
        box('Buckle face',(.168*side,.213,-.41),(.071,.022,.075),g,root,.006,(.28,.1*side,0))
        ball('Latch',(.168*side,.23,-.407),(.014,.009,.015),m['gold'],root,n=12)
        silk('Shoulder cable',[(.18*side,-.143,-.082),(.224*side,-.175,-.196),(.270*side,-.157,-.285),(.27*side,-.045,-.36)],.016,g,root)
    tailoring.collar(root,m)
    pivot=anchor(name+' | cervical',root,(0,-.025,-.182))
    mount=anchor('Helmet',pivot,(0,.025,.182))
    helmet(mount,m,visitor)
    pose=[(1,-3,-3),(24,1,-2),(36,12,-10),(52,32,10),(66,49,13),(92,54,8),(115,51,5),(144,42,-2)]
    if rear:pose=[(1,-6,5),(23,4,-1),(37,26,11),(64,50,9),(105,37,4)]
    if visitor:pose=[(1,19,0),(42,25,0),(49,39,-15),(52,51,-22),(58,68,-4),(61,71,-1),(67,67,1),(73,62,1),(100,41,0),(123,4,-4),(144,0,-2)]
    keys(pivot,'rotation_euler',[(f,(R(a),R(b*.24),R(b))) for f,a,b in pose])
    return root

