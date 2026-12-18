"""The Witness as perceived from below. Every tendon belongs to the flight transform."""
from studio import *
import carapace
from lead import front,back,zbody
def palette():
    q={}
    q['chitin']=surface('Ecdyse   ·   basalt nacre','0d1016',.275,.319,.26,pattern=(4.36,'45424b',1.75),bump=(164,.18,.00143),sss=.05)
    q['scute']=surface('Ecdyse   ·   weathered scutes','1f1d28',.41,.354,.18,pattern=(7.3,'504b51',2.13),bump=(185,.19,.001))
    q['os']=surface('Ecdyse   ·   fossil ivory','302a31',.14,.362,.18,pattern=(5.72,'a18a77',1.61),bump=(143,.17,.0017),sss=.12)
    q['lacquer']=surface('Ecdyse   ·   jet / obsidian','060609',.265,.25,.55,pattern=(6.22,'22212b',1.16),bump=(209,.083,.00094))
    q['tendon']=surface('Ecdyse   ·   warm tendon','250f12',.12,.413,.16,pattern=(10.06,'72362b',1.76),bump=(193,.13,.0025),sss=.15)
    q['brass']=surface('Ecdyse   ·   dark electrum','4a2d22',.48,.393,.09,pattern=(36,'9e6140',.368),bump=(96,.19,.0028))
    q['sable']=surface('Ecdyse   ·   cartilage','140d14',.12,.45,.12,pattern=(13,'251720',.91),bump=(135,.25,.0019),sss=.06)
    q['suture']=surface('Ecdyse   ·   burnt umber','120d13',.39,.49)
    q['membrane']=surface('Ecdyse   ·   opalescent sail','100d16',.35,.38,.19,pattern=(3.44,'4a3331',2.11),bump=(78,.27,.0028),sss=.08,sheen=.07)
    q['pearl']=surface('Ecdyse   ·   pearl','383037',.38,.28,.38,pattern=(32,'b8a296',1),bump=(156,.11,.001))
    q['vein']=surface('Ecdyse   ·   dim veins','522019',.26,.36,.1,emit=('ff5221',.68),pattern=(52,'b65e31',1.31))
    q['ember']=lightmat('Ecdyse   ·   glints','ff9b4c',3.6)
    q['socket']=surface('Ecdyse   ·   blind glass','040508',.48,.105,.77,pattern=(5,'1c0d15',1.48))
    for k in ('lacquer','chitin','scute','pearl'):
        a=q[k].node_tree.nodes.get('Principled BSDF')
        if a:
            setin(a,'Thin Film Thickness',331. if k=='chitin' else 408.)
            setin(a,'Thin Film IOR',1.32)
    carapace.antique(q)
    return q
def spine(root,q):
    active('08   VEIL    |    Sclerites')
    ebony=q['lacquer'];os=q['os'];bone=q['chitin'];plate=q['scute'];st=q['suture']
    # An axial barque. Seven overlapping shields give way to an elongated eyeless brow.
    trunk=[(0,-7.31,.027,.031,.044),(0,-6.46,.068,.57,.455),(0,-5.77,.11,.92,.58),
           (0,-3.51,.16,1.01,.77),(0,-1.7,.18,1.21,.89),(0,-.38,.19,1.71,.926),
           (0,1.13,.24,1.82,.94),(0,1.98,.35,1.54,1.081),(0,2.74,.463,1.19,1.027),
           (0,3.57,.646,1.048,.89),(0,4.69,.77,.964,.841),(0,5.59,.69,.737,.812),
           (0,6.23,.58,.532,.521),(0,6.52,.462,.103,.07)]
    prof=np.array(smooth(trunk,15));rho=lambda y,i:float(np.interp(y,prof[:,1],prof[:,i]))
    def skin(x,y,lift=0):return (x,y,rho(y,2)+rho(y,4)*sqrt(max(.03,1-(x/rho(y,3))**2))+lift)
    tube('Axial husk',trunk,st,root,56,10,(1,0,0),flutes=.014)
    # Ventral overlapping enamel plates with fluted surfaces and gilded hairline borders.
    rng=random.Random(801)
    for h in [-1,1]:
        for index,(f,g,mt) in enumerate([(-6.58,-5.45,bone),(-5.63,-4.41,plate),(-4.57,-3.52,bone),(-3.69,-2.65,plate),(-2.77,-1.77,plate),(-1.93,-.84,bone),(-1.04,.44,bone),(.09,1.25,plate),(1.08,2.22,bone),(1.97,3.45,plate)]):
            def valve(t,u):
                y=mix(f,g,t)+(.14+index*.009)*sin(pi*u)**1.61-.36*u**2+.055*t
                x=h*rho(y,3)*(.027+.936*u)
                z=.05+.067*sin(pi*t)**.71+.053*sin(pi*u)**.73+.018*sin(9*pi*u+t)
                return skin(x,y,z)
            rows=[[valve(t,u) for u in np.linspace(0,1,37)] for t in np.linspace(0,1,13)]
            grid('Imbricated plates',rows,mt,root,rev=h<0)
            line('Retained seam',rows[-1],.024,ebony,root)
            line('Polished margin',rows[-2],.009,q['brass'] if index in [3,6,9] else plate,root)
            for u in [.053,.801,.87]:
                line('Scute rib',[valve(t,u) for t in np.linspace(.07,.956,16)],.011,bone if u<.1 else ebony,root,1)
            if index in [2,4,6,8]:
                for u in [.17,.76,.83]:
                    ball('Pore',valve(.83,u),(.032,.042,.016),q['brass'],root,n=12)
        # Paired ribs flanking a shrouded spine.
        for i in range(16):
            w=i/15; y=-5.53+6.74*w
            r=rho(y,3)
            path=[(h*r*.65,y+.26,rho(y,2)+.37,.035),(h*r*.88,y+.09,.69,.099),(h*r*1.146,y-.34,.35,.067),(h*r*1.24,y-.84,.106,.01)]
            tube('Floating rib',path,bone if i%4 else q['pearl'],root,12)
        for i in range(6):
            y=-5.16+.438*i
            silk('Dorsal sinew',[(h*.12,-6.58,.37),(h*(.365+.056*i),y-.41,.83),(h*(.757+.063*i),y,.66),(h*(.864+.047*i),y+.62,.664)],.024,plate if i%2==0 else ebony,root)
        # Swept-back blade-like twin fans at the rear.
        for i in range(4):
            x=h*(.382+.271*i)
            tube('Siphon',[(h*.49,-3.7,.24,.21,.16),(x,-5.06,.31,.223,.174),(x*1.08,-6.6,.22,.13,.091),(x*1.12,-7.15+.16*i,.19,.057,.041),(x*1.22,-7.86+.32*i,.13,.003,.002)],ebony if i%2 else plate,root,14,axis=(1,0,0))
            line('Cilia',[(x*1.12,-7.09+.16*i,.221,1),(x*1.22,-7.81+.32*i,.128,.05)],.014,q['brass'],root)
    silk('Central pearled keel',[(*skin(0,y,.061),.87+.194*sin(y*3)) for y in np.linspace(-6.84,2.784,24)],.057,bone,root,3)
    for i in range(49):
        y=-6.19+.173*i
        ball('Pearled keel',skin(0,y,.122),(.058,.076,.045),q['pearl'] if i%6==0 else ebony,root,n=16)
    # The face under the fingers is an unbroken mask. Tiny choanae take the place of eyes.
    for h in [-1,1]:
        def face(t,u):
            y=2.48+3.714*t-.318*sin(pi*u)*sin(pi*t)+.037*u
            x=h*(.014+rho(y,3)*.968*u)
            return skin(x,y,.128+.315*sin(pi*t)**.85+.087*sin(pi*u)**.85+.03*cos(2*pi*u+.4))
        rows=[[face(t,u) for u in np.linspace(0,1,46)] for t in np.linspace(0,1,70)]
        grid('Blind, bivalve mask',rows,q['os'],root,rev=h<0)
        line('Cheek seam',[row[-1] for row in rows],.033,bone,root,3)
        for u0 in [.016,.682,.722,.772,.922]:
            pts=[(*face(t,u0-.065*sin(pi*t*2)*sin(u0*pi)),sin(t*pi)**.49) for t in np.linspace(0,1,55)]
            line('Cranial groove',pts,.009 if u0<.9 else .021,st if u0!=.722 else q['brass'],root,1)
        for i,(x,y,r) in enumerate([(.096,.895,.048),(.29,.875,.06),(.462,.852,.049),(.606,.82,.034),(.205,.834,.031),(.384,.81,.026),(.53,.784,.016)]):
            xx,yy,zz=face(y,x)
            ball('Vent bezel',(xx,yy,zz), (r*1.21,r*1.41,r*.76),bone,root,n=20)
            ball('Sense pit',(xx,yy,zz+.022), (r*.925,r*1.07,r*.72),q['socket'],root,n=20)
            if i in (1,3,4):ball('Catchlight',(xx+h*r*.34,yy-.008,zz+.022+r*.69),r*.304,q['ember'],root,n=12)
        for i in range(5):
            pts=[(*face(t,.668+.054*i-.616*(t-.85)/.15),sin(pi*(t-.85)/.149)**.62) for t in np.linspace(.851,.998,13)]
            line('Bone folds',pts,.016,plate,root,1)
        # Narrow lateral joints reminiscent of folded jaws.
        tube('Maxilla',[(h*.52,2.31,1.227,.205,.15),(h*1.09,3.09,1.126,.216,.164),(h*.874,4.551,1.135,.169,.112),(h*.57,5.66,.998,.105,.077),(h*.309,6.205,.901,.009,.006)],ebony,root,21)
        for i in range(9):
            x=.93-.038*i;y=4.316+.16*i
            tube('Vestigial spine',[(h*x,y,1.18,.041),(h*(x+.073),y+.17,1.14,.027),(h*(x+.11),y+.345,1.125,.002)],q['pearl'] if i%4==0 else bone,root,11)
        for i in range(5):
            u=i/4
            silk('Trigeminal nerve',[(h*1.47,1.76,.82),(h*1.36,2.58,.52),(h*(1.26+.09*u),3.31,.53+u*.3),(h*.942,4.85,.52+u*.28),(h*.594,5.671,.441+u*.3),(h*.239,6.029,.439+u*.3)],.067-.008*i,q['tendon'] if i in [1,2] else ebony,root)
    # Inverted hood and narrow hanging cowl.
    tube('Pelagic cowl',[(0,5.17,.416,.339,.133),(0,5.798,.477,.586,.362),(0,6.43,.532,.717,.484),(0,7.134,.445,.619,.284),(0,7.48,.368,.277,.114),(0,7.56,.323,.075,.023)],ebony,root,38,axis=(1,0,0))
    for h in [-1,1]:
        for i in range(8):
            u=i/7
            silk('Hood cartilage',[(h*(.48+.186*u),5.47,.72),(h*(.654+.073*u),6.16,.797),(h*(.621-.183*u),6.789,.821),(h*(.377-.309*u),7.191,.622),(h*.029,7.49-u*.229,.471)],.026,plate if i==0 else q['sable'],root,1)
    tube('Umbilicus',[(0,5.91,1.28,.23),(0,6.32,1.36,.148),(0,6.83,1.22,.114),(0,7.13,.82,.062),(0,7.18,.684,.022)],q['lacquer'],root,21)
    for i in range(7):
        ring('Necklace',(0,6.24+i*.081,1.356-.014*i),.177-.0084*i,.14-.003*i,1,.013,q['brass'] if i%3==0 else bone,root,n=27)
def wings(root,q):
    active('09   VEIL    |    Ray fans')
    for h in [-1,1]:
        side=anchor('Ribbed fan',root)
        def pt(t,u):
            xx=1.18+u*6.9
            a=front(xx)-1.86*exp(-((xx-.42)/1.87)**2)
            b=back(xx)-.33*sin(4*pi*u)**2
            yy=mix(a,b,t)-.161*(sin(12*pi*u)**2)*t
            zz=zbody(xx,yy)+.055+.19*exp(-((xx-1.15)/1.516)**2)*sin(pi*t)
            zz+=.22*sin(pi*t)*sin(2.1*pi*u)+.008*cos(28*pi*u+2.06*yy)+.012*cos(8.6*pi*t)
            return V((h*xx,yy,zz))
        grid('Sail membranes',[[pt(t,u) for u in np.linspace(0,1,134)] for t in np.linspace(.003,.994,74)],q['membrane'],side,rev=h>0)
        strands=[];veins=[];caps=[]
        for i in range(8):
            a=.024+.123*i
            def spl(t,du=0):
                u=.014+.89*a**1.27+.224*t+.138*sin(t*pi)*sin(pi*a)+du*t
                return pt(t,clamp(u))
            tube('Whalebone rib',[(*(spl(t)+V((0,0,.005))),(.021+.074*(1-t)**1.4)*(.5+.68*sin(pi*a)),.018+.082*(1-t)**1.86) for t in np.linspace(.008,.974,17)],q['chitin'] if i%3 else q['scute'],side,12,2)
            for j in range(1,6):
                t0=j*.136
                for d in [-1,1]:
                    strand=[]
                    for f in np.linspace(0,1,13):
                        t=t0+(1-t0)*f**1.4
                        strand.append((*(spl(t,d*(.0023+.007*j)*f)+V((0,0,.034))),.194+.867*(1-f)))
                    (veins if j==3 and i%3==0 else strands).append(strand)
            for j in range(4):
                t=.754+.054*j
                caps.append([(*(spl(t+u*.033,u*.034)+V((0,0,.035))),1-abs(u)*.95) for u in np.linspace(-1,1,9)])
        for t0 in [.009,.045,.122]:
            pts=[(*(pt(t0,u)+V((0,0,.072))),.035+.994*(1-u)**.589) for u in np.linspace(0.,1,83)]
            line('Swept cartilage',pts,.138 if t0<.02 else .077,q['chitin'] if t0<.05 else q['pearl'],side,3)
        chain('Irregular branching capillaries',strands,.013,q['sable'],side,1)
        chain('Blood beneath resin',veins,.011,q['vein'],side,1)
        chain('Serration',caps,.026,q['scute'],side,1)
        for x in [2.41,3.64,4.62,5.51,6.4,7.15]:
            u=(x-1.18)/6.9
            t=pt(.81,u)
            tube('Barb',[(*t,.136,.087),(*(t+V((h*.273,-.574,-.112))),.083,.046),(*(t+V((h*.451,-1.2,-.139))),.006,.005)],q['lacquer'],side,15)
        keys(side,'rotation_euler',[(65,(0,R(-h*.5),0)),(81,(0,R(-h*3.6),R(-h*1.4))),(96,(0,R(-h*5.),R(-h*1.2)))])

def gauntlet(p,q,origin,elbow,wrist,angle,scale,handed,lag,gesture,rank):
    # Radius changes below index the length of the limb, not the path's world Z.
    o=V(origin);e=V(elbow)-o;w=V(wrist)-o
    dark=q['lacquer'];bone=q['chitin'];iv=q['pearl'];brass=q['brass']
    root=anchor('Votive arm %d'%rank,p,o)
    keys(root,'rotation_euler',[(f,(0.,R(h*.12),R(h))) for f,h in [(64,handed*gesture),(68+lag,handed*gesture*.88),(79+lag,handed*gesture*.09),(87+lag,0),(96+lag,-handed*.65)]])
    def segment(a,b,i):
        tangent=(b-a).normalized()
        normal=tangent.cross(V((0,0,1))).normalized()
        z=normal.cross(tangent)
        width=scale*(1.37 if i==0 else 1.199)
        def spine(f):
            return a.lerp(b,f)+(normal*handed*(-.135 if i==0 else .078)+z*.054)*sin(pi*f)*width+normal*.046*sin(tau*f)
        def radius(t):
            return float(np.interp(t,[0,.085,.23,.34,.57,.81,.961,1],[.115,.171,.188,.173,.13,.077,.096,.10]))*width*(1.+.021*sin(t*37))
        pts=[(*spine(t),radius(t)*.92,radius(t)) for t in np.linspace(.021,.982,13)]
        tube('Brachial carapace' if not i else 'Long radius',pts,dark,root,22,3,axis=z,flutes=.027)
        for k in [-1,1]:
            layer=[]
            for t in np.linspace(.065,.912,24):
                rad=radius(t)
                layer.append((*(spine(t)+normal*(k*.68*rad)+z*(.578*rad)),.002+.063*width*sin(pi*t)**.88,.002+.036*width*sin(pi*t)**.76))
            tube('Layered cuticle',layer,bone,root,11,1,axis=normal)
            s=[]
            for t in np.linspace(.016,.971,15):
                s.append((*(spine(t)+normal*(k*radius(t)*.52)+z*radius(t)*.817),.2+sin(t*pi)))
            line('Sinew',s,.007*scale,iv if k==handed else q['tendon'],root,1)
        for f in [.09,.115,.77,.805]:
            center=spine(f);r=radius(f)
            line('Tarsus',[(center+(normal*cos(t)+z*.933*sin(t))*(r*1.032)) for t in np.linspace(0,tau,32)],.009*width,brass if f==.115 and rank<4 else q['suture'],root,1)
    segment(V((0,0,0)),e,0);segment(e,w,1)
    carapace.flesh(root,rank,handed,q,e,w,scale)
    for pt,mag in [(V((0,0,0)),.225),(e,.168),(w,.115)]:
        r=scale*mag
        ball('Articulation',pt,(r,r,r*.92),bone,root,n=24)
        ball('Sclerite cup',pt+V((0,0,r*.694)),(r*.715,r*.715,r*.31),dark,root,n=16)
    # Articulated hands. The code only changes the temporal arc of each phalanx,
    # preserving the ungual tips and the spacing of the four fingers and the thumb.
    palm=anchor('Hand %d'%rank,root,w,(0,0,R(angle)))
    palm.scale=(scale*1.068,scale*1.21,scale*1.089)
    def kpt(a,b,c):return (a,b*handed,c)
    met=[(0,0,0,.103,.089),(.124,.003,.02,.158,.092),(.325,.026,.057,.214,.093),(.487,.029,.052,.235,.088),(.622,.021,.042,.191,.05)]
    tube('Palm',[(x,y*handed,z,dy,dz) for x,y,z,dy,dz in met],dark,palm,22,4,axis=(0,1,0))
    for i,(delta,dl) in enumerate([(-.156,.67),(-.047,.90),(.063,.937),(.178,.809)]):
        start=.511-.052*abs(i-1.54)
        digit=anchor('Finger %d'%(i+1),palm,kpt(start,delta,.045))
        keys(digit,'rotation_euler',[(f,(.012*handed,R(a),R(handed*(i-1.5)*s))) for f,a,s in [
            (64,-31,11.5),(72+lag+i,-12,7.3),(81+lag+i,4.2,1.82),(90+lag+i,5.2+(1 if i in (1,3) else -1)*2.7,2.43),(99,5.56,1.55)]])
        silk('Metacarpal tendon',[(0.,0.,.077),(.181,.51*delta*handed,.125),(.366,delta*handed*.88,.159),(start,delta*handed,.114)],.017,bone,palm,2)
        path=[(0,0,0),(.386*dl,.012*(i-1)*handed,.079),(.722*dl,.035*(i-1)*handed,.036),(.899*dl,.034*(i-1)*handed,-.014),(1.102*dl,.042*(i-1)*handed,-.076)]
        for j in range(4):
            a,b=V(path[j]),V(path[j+1])
            r=(.064,.053,.043,.028)[j]*(.84 if i==0 else 1)
            if j==0:r*=1.12
            mid=a.lerp(b,.42)+V((.0,.0,r*.31))
            tube('Tapered phalanx',[(*a,r*.91,r),(*mid,r,r*.86),(*b,r*.78 if j<3 else .001,r*.72 if j<3 else .001)],dark if j<3 else iv,digit,13,4,axis=(0,1,0))
            ball('Knuckle',a,(r*1.16,r*1.047,r*1.05),bone,digit,n=14)
            if j in [1,2]:
                silk('Knuckle fold',[(a.x+.016,a.y-r*.772,a.z+r*.49),(a.x+.042,a.y,a.z+r*.99),(a.x+.016,a.y+r*.772,a.z+r*.49)],.00476,brass,digit,1)
        tube('Translucent nail',[(*(V(path[-3])+V((.019,0,.029))),.029,.014),(*(V(path[-2])+V((.02,0,.027))),.027,.012),(*(V(path[-1])+V((.058,0,-.017))),.001,.001)],q['os'],digit,10,3,axis=(0,1,0))
    tube('Opposable thumb',[(*kpt(.16,-.056,.02),.118),(*kpt(.319,-.203,.03),.098),(*kpt(.54,-.324,.011),.072),(*kpt(.761,-.317,-.058),.049),(*kpt(.908,-.271,-.113),.003)],bone,palm,18,5)
    for pt in [(.322,-.192,.027),(.543,-.325,.018),(.751,-.31,-.049)]:
        ball('Thumb joint',kpt(*pt),(.068,.069,.06),dark,palm,n=16)
    return root
def arms(root,q):
    active('10   VEIL    |    Eight votive arms')
    # The two main hands overlap diagonally instead of forming a mechanical grille.
    for i,h in enumerate([-1,1]):
        gauntlet(root,q,(h*1.5,1.18,.782),(h*2.853,4.111-.424*i,1.373),(h*.61,5.178-.908*i,2.344-.106*i),(-13 if h<0 else 194),1.196,h,2*i,32,i+1)
        gauntlet(root,q,(h*1.41,-.32,.613),(h*3.452,1.73-.377*i,.765),(h*.619,2.971-.837*i,2.018-.196*i),(14 if h<0 else 187),1.021,h,1+2*i,23,i+3)
        gauntlet(root,q,(h*1.27,-.81,.313),(h*2.529,2.73,.313),(h*.973,4.79-.36*i,.883),(67 if h<0 else 111),.922,h,3+i,9,i+5)
        gauntlet(root,q,(h*1.37,.148,.5),(h*1.83,-1.687,.835),(h*1.045,-2.263-i*.634,1.032),(4 if h<0 else 187),.802,h,1+i,11,i+7)
        for k in range(6):
            x=1.15+.149*k
            silk('Hanging filament',[(h*x,.96,.327,.72),(h*(3-.147*k),2.96,.681+.095*k,.81),(h*(2.341-.09*k),3.91,.91,.76),(h*(1.719-.18*k),5.225+.11*k,.573,.47),(h*(.886+.069*k),6.06+.114*k,.686,.16),(h*(.19+.06*k),6.39+.08*k,.72,.016)],.048 if k%2 else .022,q['sable'] if k%2 else q['brass'],root,2)
            silk('Vestigial antenna',[(h*1.6,1.33,.622,1),(h*(2.36+.111*k),1.78,.354,.79),(h*(3.89+.432*k),-.048-.167*k,.084,.42),(h*(4.05+.466*k),-1.25-.421*k,-.097,.012)],.037,q['pearl'],root,2)
def vision(p,body,m):
    q=palette()
    active('08   VEIL    |    Sclerites')
    root=anchor('MIRAGE   ·   a perceptual double',p)
    # Let the physical skin retreat into the growing carapace before the
    # visibility handoff. The flight master itself is never rescaled.
    keys(body,'scale',[(1,(1,1,1)),(69,(1,1,1)),(73,(.984,.966,.912)),(76,(.936,.887,.653)),(78,(.886,.831,.54)),(97,(1,1,1))])
    keys(body,'location',[(1,(0,0,0)),(71,(0,0,0)),(76,(0,0,-.069)),(79,(0,0,-.125)),(97,(0,0,0))])
    spine(root,q);carapace.diadem(root,q);wings(root,q);arms(root,q)
    keys(root,'scale',[(1,(.954,.973,.025)),(64,(.954,.973,.035)),(69,(.97,.98,.366)),(75,(.986,.999,.869)),(81,(1.,1.,1.114)),(88,(1.007,1.003,1.133)),(97,(1.006,1.001,1.168)),(103,(1.,1.,.03))])
    keys(root,'location',[(63,(0,0,-.165)),(73,(0,0,-.007)),(79,(0,0,.042)),(103,(0,0,0))])
    for coll in list(bpy.data.collections):
        if coll.name[:2] in ('08','09','10'):
            for o in coll.objects:
                if o.type!='EMPTY':vis(o,67,102)
        elif coll.name[:2] in ('05','06','07'):
            for o in coll.objects:
                if o.type=='EMPTY':continue
                for tag in ('hide_render','hide_viewport'):
                    keys(o,tag,[(1,False),(77,True),(103,False)])
    return root

