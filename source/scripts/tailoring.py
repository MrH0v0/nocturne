"""Flight-wardrobe closeups. Soft tubular cloth cut on a bias, bindings and tension wrinkles."""
from studio import *
def textile(m):
    if 'khaki' in m:return
    for k,c1,c2,sh in [('khaki','131d23','283330',.052),('web','141c20','343c38',.027),('welting','171e1c','3a4238',.055),('trim','242d34','636c64',.045)]:
        g=m[k]=surface('Suit   |   '+k,c1,.012,.823,pattern=(13,c2,.46),bump=(693,.41,.00092),sheen=sh)
        t=g.node_tree;pp=t.nodes.get('Principled BSDF')
        setin(pp,'Specular IOR Level',.14)
        tex=next(n for n in t.nodes if n.type=='TEX_COORD')
        wave=node(t,'ShaderNodeTexWave',-714,-800,Scale=262.,Distortion=2.41,Detail=4.)
        wave.bands_direction='DIAGONAL';plug(t,tex,'Object',wave,'Vector')
        layer=node(t,'ShaderNodeBump',-203,-738,Strength=.218,Distance=.00032)
        plug(t,wave,'Fac',layer,'Height')
        t.links.new(pp.inputs['Normal'].links[0].from_socket,layer.inputs['Normal']);plug(t,layer,'Normal',pp,'Normal')
def underhood(p,m):
    textile(m)
    # The fabric returns under the cheek pad and the lower mask. A series of
    # swept rings continues onto the neck; do not cap the eye opening.
    def fit(angle,s):
        c=cos(angle);d=sin(angle)
        wrinkle=.0027*sin(7*angle+4*s)+.0021*cos(angle*9-17*s)+.0017*cos(angle*7+41*s)
        cuffs=.0065*sum(exp(-((s-.385-.084*i-.023*sin(angle+.2))/.031)**2) for i in range(3))
        wrinkle+=cuffs
        x=c*(.142+.024*s+wrinkle)
        y=-.031+.049*s+d*(.137+.047*s+.009*sin(s*7.)+wrinkle)
        y+=.037*ease((d-.2)/.53)*exp(-((s-.767)/.195)**2)
        y-=.035*ease((s-.919)/.081)*ease((d-.195)/.538)
        z=-.292+.257*s+.0019*sin(8*angle+s*1.7)+.016*s*d
        return (x,y,z)
    grid('Undercowl   ·   knit',[[fit(a,v) for a in np.linspace(0,tau,111,endpoint=False)] for v in np.linspace(0,1,97)],m['web'],p,True)
    for v in (.362,.626):
        line('Undercowl   ·   bound seam',[fit(a,v) for a in np.linspace(0.,tau,145)],.00122,m['welting'],p,1)
def collar(p,m):
    textile(m)
    mat=m['khaki'];ed=m['welting'];web=m['web'];metal=m['alloy']
    def edge(t,s,d=0):
        r=.183+.023*(1-s)**1.8+.012*cos(t*3-.6)*cos(3.7*s)
        r+=.009*sin(5*t+1.4*s)+.005*cos(t*7+7*s)+.0036*cos(10*s-3*t)+.0039*sin(19*s+2*t)+d
        z=-.313+s*(.162-.022*cos(3*t)+.022*sin(2*t))+.012*sin(t*5+s*1.5)+.012*cos(2*t)*(1.-s)
        return V((cos(t)*r,-.036+r*.949*sin(t),z))
    ts=np.linspace(1.83,7.65,132)
    rows=[[edge(t,s) for t in ts] for s in np.linspace(0.,1.,26)]
    grid('Pressure collar · woven shell',rows,mat,p)
    grid('Pressure collar · facing',[[edge(t,s,-.022) for t in ts] for s in np.linspace(.35,1.,16)],web,p,rev=True)
    for s in [0.,1.]:
        tube('Shaped welt',[(*edge(t,s,-.011),.016,.011) for t in ts],web,p,n=16,d=0)
    for off in [0,.013]:
        for q in [0,-1]:
            line('Curled edge',[edge(ts[q],s,-off) for s in np.linspace(.04,.96,16)],.0072,web,p)
    for u in [.17,.796,.934]:
        line('Double-needle seam',[edge(t,u,.0014) for t in ts],.0015,ed,p,1)
    chain('Soft stitching',[[edge(t,.886,.0016),edge(t+.022,.886,.0016)] for t in ts[::2]],.00089,m['trim'],p,0)
    for s in [.234,.668]:
        disc('Snap on collar',edge(6.671,s,.004),(.93,.36,.0),.0123,.007,metal,p,24,.001)
    for h in (-1,1):
        # Turned-over harness. Width and crown taper independently at the bend.
        yoke=[]
        for t in np.linspace(0.,1.,34):
            a=-1.91+3.14*t
            x=.21+.034*sin(t*3.4)-.031*t+.009*sin(3*a)
            y=-.06+.25*sin(a)
            z=-.496+.259*cos(a)+.009*sin(t*19.)
            row=[]
            for u in np.linspace(-1.,1.,17):
                w=.087+.009*cos(5*a)
                v=.013*(1.-u*u)+.003*cos(3*pi*u+t*7)+.003*sin(t*21.-u*1.91)-.023*u
                row.append((h*(x+w*u),y+sin(a)*v,z+cos(a)*v))
            yoke.append(row)
        grid('Layered shoulder piece',yoke,web,p,rev=h<0)
        for i in [0,2,13,16]:
            line('Yoke hem',[row[i] for row in yoke],.0037 if i in (0,16) else .0011,ed,p,2)
        for i in [3,9]:
            chain('Kevlar stitching',[[row[i],v[i]] for row,v in zip(yoke[::2],yoke[1::2])],.0009,m['trim'],p,0)
        for i in [0,1]:
            silk('Woven intercom lead',[(h*(.143+.008*i),-.164,-.091),(h*(.175+.016*i),-.202,-.175),(h*(.221+.011*i),-.177,-.237),(h*(.233+.013*i),-.061,-.206),(h*(.269+.014*i),.121,-.36)],.0083,m['gasket'],p)
        tube('Harness plate',[(h*.261,-.006,-.229,.018,.007),(h*.267,.021,-.239,.017,.007),(h*.266,.046,-.261,.016,.004)],metal,p,n=10,axis=(1,0,0))
def sleeve(p,m,h):
    textile(m)
    def cv(t,q,off=0.):
        # Radiating compression wrinkles below the armpit, biased fabric at the shoulder.
        r=(.122+.017*sin(3*t))*max(.005,sin(min(1,t*1.83)*pi*.541))**.42
        r+=t**.5*(.0062*sin(19*t+2*q)+.0079*sin(31*t-2.62*sin(q+.92))+.0041*cos(62*t+3*q)+.0022*sin(77*t-6*q))+.0017*cos(7*q+7*t)+off
        return (h*(.28+.051*t**.38+r*cos(q)+.016*sin(t*pi)),.023+t*t*.094+1.071*r*sin(q),-.266-.449*t+.036*sin(q+.36)*t)
    qs=np.linspace(0,tau,68,endpoint=False)
    grid('Quilted flight sleeve',[[cv(t,q) for q in qs] for t in np.linspace(0.,1.,93)],m['khaki'],p,True,rev=h>0,close=True)
    for q in [-.863,-.826,.86]:
        line('Sleeve seam',[cv(t,q,.002) for t in np.linspace(.064,1,63)],.0019,m['welting'],p)
    for k in [.108,.123]:
        line('Shoulder yoke',[cv(k+.094*sin(q+.3)**2,q,.002) for q in qs],.00165,m['web'],p,1,True)
    ridges=[]
    for j in range(9):
        s=.42+.063*j
        ridges.append([cv(s+.041*sin(2*q+.52)+.038*q,q,.006) for q in np.linspace(-.83,.647,41)])
    grid('Sleeve pocket',ridges,m['web'],p,rev=h>0)
    line('Pocket binding',ridges[0],.0037,m['gasket'],p)
    line('Zipper',[ridges[0][i] for i in range(4,34)],.00198,m['nickel'],p,1)
    tube('Forearm',[(.345*h,.086,-.592,.111),(.347*h,.129,-.728,.113),(.32*h,.38,-.668,.09),(.254*h,.536,-.613,.078)],m['khaki'],p,n=24)
def detail(p,m,shell,side,h):
    k=m['coal'];j=m['joint'];mt=m['nickel'];ringmat=m['alloy']
    # Brushed metal, neoprene and painted composite have visibly different lobe widths.
    for rad,dp,mat in [(.0146,.004,ringmat),(.0107,.004,k),(.0067,.003,mt)]:
        disc('Pivot assembly',(h*(.215+(.015-rad)),.054,.047),(h,0,0),rad,dp,mat,p,34,.001)
    for i in range(3):
        t=i*tau/3+.31;u=.054+.0182*cos(t);v=.047+.0182*sin(t)
        disc('Visor pivot screw',(h*.209,u,v),(h,0,0),.0026,.0036,mt,p,14)
    for k1 in (0,1):
        pts=[side(u,.070+k1*.008+.015*sin(u*19.),.00135) for u in np.linspace(-.09,-.018,19)]
        line('Lower temple trim',pts,.00123,ringmat,p,1)
    cap=[]
    for j1 in range(11):
        v=-.076+.011*j1
        for i in range(2 if j1%3 else 1):
            u=-.073+.0097*i
            cap.append([side(v,u,.00126),side(v+.007,u,.00126)])
    chain('Service strip',cap,.00069,mt,p,0)
    for v in [-.090,-.059,-.028,.003,.034]:
        r=.0053
        disc('Helmet vent',side(v,-.091,.002),(h,0,0),r,.002,j,p,16)
    aft=[]
    for i in range(11):
        x=-.145+.028*i
        a=-pi/2+h*(.44+.017*i)
        aft.append([shell(1.264+x+.026*sin(q*7),a+q*h,.00261) for q in np.linspace(-.105,.1,15)])
    grid('Helmet keeper',aft,m['coal'],p)
    for col0 in [0,14]:
        line('Keeper seam',[row[col0] for row in aft],.0017,ringmat,p,1)
    for i in [1,9]:
        ball('Strap snap',aft[i][7],(.0056,.0056,.0056),mt,p,n=12)
    path=[(h*.177,-.096,-.071),(h*.191,-.104,-.102),(h*.185,-.148,-.152),(h*.169,-.177,-.19),(h*.154,-.182,-.242),(h*.131,-.157,-.295),(h*.114,-.133,-.333)]
    silk('Headset return',path,.0051,k,p)
    for q in range(7):
        r=.0064
        u=-.081+q*.0103;v=.134+.022*q
        x=.190*sqrt(max(.004,1-(v/.221)**2))
        if v<.2:disc('Cam buckle eyelet',(h*x,v,u),(h,.5,0),r*.63,r,ringmat,p,n=12)
