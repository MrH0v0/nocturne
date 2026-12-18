"""Tracking insert. Curved cockpit glazing and projected in-world markings."""
from studio import *
from crew import crew
import laminate
def hunter(m):
    active('01   HUNTER    |    Tandem')
    p=anchor('HUNTER  ·  tracking platform')
    g=m['gasket'];h=m['hull'];nick=m['nickel'];k=m['coal'];j=m['joint'];a=m['alloy']
    hull=smooth([(0,-5,-.2,.565,.762),(0,-2.51,-.28,.72,.996),(0,0,-.31,.75,1.02),(0,2.49,-.39,.687,1.06),(0,4.2,-.55,.494,.957),(0,5.3,-.63,.21,.615),(0,6,-.6,.04,.091)],8)
    tube('Fuselage',hull,h,p,64,0,(1,0,0))
    # Asymmetrical cheek trim and rivet rows.
    yc=np.linspace(-3.,3.25,90)
    for s in [-1,1]:
        def surf(y,z):return (s*(.722+.012*cos(y*.6)-.06*(z-.42)),y,z)
        grid('Raised cheek',[[surf(y,z) for y in yc] for z in np.linspace(.037,.69,13)],h,p,rev=s<0)
        for z,r,mat in [(.675,.029,k),(.652,.009,nick),(.617,.016,a),(.158,.0055,j),(.141,.0028,nick),(.04,.012,a)]:
            line('Longeron',[surf(y,z-.008*y) for y in yc],r,mat,p)
        for y in [-2.50,-2.065,.48,1.615,2.16,2.69]:
            line('Scribe',[surf(y-.15*z,z) for z in np.linspace(.043,.606,5)],.0026,j,p,1)
            for q in range(8):
                z=.084+.069*q
                ball('Flush rivet',surf(y-.15*z+.026,z),(.003,.006,.006),a,p,n=10)
        for i in range(52):
            ball('Rim rivet',surf(-2.48+.095*i,.585),(.004,.006,.006),nick if i%5==0 else a,p,n=10)
        box('Inner sill',(.574*s,0,.702),(.257,5.082,.21),k,p,.05)
        for z,x,mat,r in [(.793,.615,g,.024),(.753,.675,h,.035),(.73,.679,a,.014),(.811,.604,nick,.005)]:
            line('Moulding',[(x*s,y,z-.006*y*y) for y in yc],r,mat,p)
        for i in range(27):
            box('Inner sill pad',(.471*s,-2.28+.178*i,.695),(.063,.147,.122),g,p,.011)
    box('Interior',(0,0,.166),(1.31,5,.268),j,p,.05)
    from insignia import marks
    marks(p,m)
    # frame splines on the ellipse swept along the fuselage
    def canopy(y,t,off=0):
        v=y+.04
        r=math.sqrt(max(.0001,1-(v/2.58)**2))
        return V(((.616*r**.64+off)*sin(t),y,.778-.007*y*y+((.947-.071*y)*r**1.03+off)*cos(t)))
    rows=[[canopy(y,t) for t in np.linspace(-pi/2,pi/2,75)] for y in np.linspace(-2.615,2.535,109)]
    glass=grid('Glass   ·   continuous bubble',rows,m['canopy'],p);glass.visible_shadow=False
    laminate.acrylic(m['canopy'],False)
    laminate.leaves(p,m,canopy)
    for s in [-1,1]:
        for q,r,mat in [(1.56,.039,k),(1.5,.019,h),(1.46,.004,nick)]:
            line('Rail',[canopy(y,q*s,.004) for y in np.linspace(-2.605,2.52,94)],r,mat,p)
    for y,r in [(-2.49,.049),(-2.413,.014),(-.216,.019),(1.681,.026),(2.406,.017)]:
        for ofs,rs,mat in [(0,r,k),(.011,r*.79,h),(.016,r*.47,a)]:
            path=[canopy(y+.086*cos(t)+ofs,t,ofs) for t in np.linspace(-1.565,1.565,59)]
            line('Bow frame',path,rs,mat,p,4)
        for s in [-1,1]:
            for d in range(8):ball('Retainer',canopy(y+.086*cos(d*.168),s*d*.168,r*.99),.005,m['nickel'],p,n=10)
    for y in [-1.315,.419]:
        for s in [-1,1]:box('Cockpit side coaming',(s*.397,y,.787),(.119,.867,.23),k,p,.04)
        x=y+.936
        box('Soft coaming',(0,x,.923),(.921,.364,.28),g,p,.053,(.16,0,0))
        box('Panel',(0,x-.16,.91),(.78,.111,.29),a,p,.024,(.22,0,0))
        for i in range(3):
            box('Dial',(i*.245-.245,x-.233,.912),(.20,.028,.19),j,p,.012,(.22,0,0))
            for l in range(3):
                box('Dial edge',(i*.245-.276,x-.25-.004*l,.883+l*.018),(.098-.024*l,.003,.004),m['aqua'],p)
        for s in [-1,1]:
            silk('Display strut',[(s*.195,x-.036,1.003),(s*.212,x-.04,1.111),(s*.214,x+.025,1.203),(s*.209,x+.109,1.264)],.014,k,p)
        box('Optical combiner',(0,x+.052,1.189),(.404,.006,.223),m['hud'],p,.002,(-.683,0,0))
    active('02   HUNTER    |    Crew')
    crew('Hunter · lead',p,(0,.705,1.207),1.045,m)
    crew('Hunter · second',p,(0,-1.103,1.292),1.025,m,False,True)
    active('03   WEATHER    |    Canopy')
    # bonded wire with rounded corners
    for y,length,phi in [(-.17,1.91,-.58),(-2.44,2.299,.784)]:
        pts=[]
        for q in range(151):
            u=q/150
            t=phi+.21*math.tanh(2.66*sin(u*6.42*pi+.623))
            pts.append(canopy(y+length*u,t,-.004))
        line('Canopy transfer cord',pts,.0029,k,p,2)
    laminate.running_water(p,m)
    # Opposite heading. The insert and cockpit share the hunter's reference frame.
    p.rotation_euler.z=pi
    return p

