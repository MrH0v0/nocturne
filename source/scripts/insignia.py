"""Worn paint and fine-scale typographic details on the hunter, all in object space."""
from studio import *
def marks(p,m):
    ink=m['marker'];dark=m['hull']
    def cheek(y,z,offset=.004):return (.722+.012*cos(y*.6)-.06*(z-.42)+offset,y,z)
    # A crest, a hooked snout and fork-shaped tail fit inside the two independently scalloped sails.
    for index in range(6):
        y=-1.306+.286*index;z=.441-.008*index;sz=.096
        def uv(a,b,h=.0061):return cheek(y+sz*a,z+sz*b,h)
        def block(shape,name='Wyvern  /  struck die',mat=ink,h=.0061):
            polygon('%02d  '%(index+1)+name,[uv(a,b,h) for a,b in shape],mat,p)
        if index in (3,5):
            block([(-1.12,-.193),(-1.05,.071),(-.87,.232),(-.732,.297),(-.52,.372),(-.34,.377),(-.185,.4),(-.02,.164),(.089,.019),(.298,.353),(.488,.623),(.706,.681),(.526,.477),(.342,.102),(.828,.398),(.882,.533),(1.105,.641),(.992,.344),(.942,.167),(.965,-.158),(1.051,-.52),(.956,-.427),(.561,-.037),(.441,.022),(.233,-.133),(.01,-.33),(-.28,-.365),(-.501,-.305),(-.357,-.257),(-.29,-.147),(-.569,.064),(-.809,.097),(-.951,.041)])
        else:
            for s in (-1,1):
                wing=[(.07,.185),(.155,.385),(.273,.562),(.374,.687),(.353,.812),(.524,.745),(.631,.608),(.79,.424),(.834,.247),(.873,-.011),(.845,-.328),(.774,-.588),(.626,-.794),(.662,-.537),(.611,-.276),(.506,-.156),(.434,-.171),(.34,-.267),(.322,-.082),(.265,.021),(.162,-.033)]
                block([(s*a,b) for a,b in wing])
                block([(s*a,b) for a,b in [(.362,.568),(.502,.416),(.709,.088),(.594,.365)]],mat=dark,h=.0069)
            block([(-.195,1.072),(-.052,.958),(.029,.982),(.18,1.069),(.151,.89),(.087,.812),(.24,.717),(.239,.63),(.092,.604),(.023,.496),(.144,.211),(.2,.104),(.17,-.087),(.246,-.234),(.49,-.26),(.441,-.381),(.241,-.36),(.044,-.523),(-.05,-.479),(-.168,-.333),(-.285,-.38),(-.335,-.312),(-.212,-.164),(-.181,.153),(-.273,.379),(-.159,.426),(-.107,.74)])
            tail=[(*uv(a,b,.0066),r) for a,b,r in [(.012,-.259,1.37),(-.197,-.482,1.),(-.281,-.599,.92),(-.163,-.743,.89),(.169,-.842,.72),(.335,-.745,.71),(.352,-.631,.37)]]
            silk('Hooked tail',tail,.008,ink,p,1)
            block([(.212,-.708),(.301,-.454),(.429,-.554),(.555,-.726),(.371,-.703),(.309,-.842)])
            block([(.059,.823),(.161,.766),(.067,.761)],mat=dark,h=.0072)
    # The labels are small enough to resolve only in a close tracking shot.
    thin=surface('Stone · screen ink','9b9b91',.12,.634,pattern=(133,'647282'))
    clay=surface('Oxide stencil','a8773a',.11,.626,pattern=(181,'634431'))
    rub=m['joint'];alloy=m['alloy'];nick=m['nickel']
    rng=random.Random(8839)
    cover=[]
    for yc,zc,sz,ma in [(1.142,.425,.055,clay),(-1.839,.351,.059,clay),(2.175,.274,.028,thin)]:
        pts=[cheek(yc+sz*y,zc+sz*z,.007) for y,z in [(0,1),(-1,-.63),(1,-.63)]]
        polygon('Thin outline',pts,rub,p)
        polygon('Inspection ink',[cheek(yc+sz*y*.823,zc+sz*z*.829,.008) for y,z in [(0,1),(-1,-.63),(1,-.63)]],ma,p)
        for j in range(6):
            for k in range(2):
                y=yc+sz*(1.38+1.32*k);z=zc+sz*(.67-.217*j)
                cover.append([cheek(y,z,.007),cheek(y+sz*rng.uniform(.42,1.18),z,.007)])
    for a,b in [(-2.372,-2.14),(-1.996,-1.626),(.64,1.),(1.17,1.46),(1.89,2.072)]:
        ye=(a+b)/2
        for i in range(4):
            z=.535+i*.009
            for y0,y1 in [(a,ye-.027),(ye,b-.005)]:
                cover.append([cheek(y0,z,.004),cheek(y1-rng.random()*.021,z,.004)])
        for i in range(18):
            y=mix(a,b,i/19)
            cover.append([cheek(y,.52,.004),cheek(y,.513-.004*(i%3),.004)])
    chain('Fine labels   ·   registration',cover,.000986,thin,p,1)
    def label(msg,y,z,sz):
        dt=bpy.data.curves.new('Stencil','FONT')
        dt.body=msg;dt.size=sz;dt.space_character=1.12;dt.align_x='CENTER';dt.align_y='CENTER'
        dt.extrude=.00015;dt.resolution_u=5
        ob=obj('Transfer  ·  '+msg,dt,p,cheek(y,z,.00641))
        ob.rotation_euler=(R(90),R(-3.25),R(90.))
        attach(ob,thin)
    for msg,y,z,s in [('EC   07',.817,.452,.042),('CHASSE',.814,.404,.0245),('03',1.274,.252,.064)]:
        label(msg,y,z,s)
    # Recessed frames, latches, and tiny abrasion marks catch the light at oblique angles.
    for y0,y1 in [(-1.98,-1.537),(.577,1.034),(1.646,2.008),(-.562,-.196)]:
        z=.24 if y0<0 else .33
        z0=.169 if y0<0 else .201
        def panel(d):
            return [cheek(y,z1,.002+d*.12) for y,z1 in [(y0+d,z0+.016),(y0+.016,z0+d),(y1-.016,z0+d),(y1-d,z0+.016),(y1-d,z-.016),(y1-.016,z-d),(y0+.016,z-d),(y0+d,z-.016)]]
        line('Template',panel(.0),.0021,rub,p,1,True)
        line('Template lip',panel(.005),.00094,alloy,p,1,True)
        for y in (y0+.019,y1-.019):
            for zz in (z-.017,z0+.017):
                disc('Quarter turn',cheek(y,zz,.004),(1,0,.057),.006,.004,alloy,p,16)
                line('Slot',[cheek(y-.003,zz-.002,.0064),cheek(y+.003,zz+.002,.0064)],.00087,rub,p,0)
    marks=[]
    for i in range(142):
        y=rng.uniform(-2.6,2.71);z=rng.choice([.63,.624,.613,.171,.613,.061,.351])+rng.uniform(-.012,.012)
        marks.append([(*cheek(y,z,.004),rng.uniform(.486,1.66)),(*cheek(y+rng.uniform(.003,.044),z+rng.uniform(-.005,.005),.004),.027)])
    chain('Chipped enamel',marks,.000822,nick,p,0)
    for i in range(19):
        y=-2.106+i*.236
        box('Milled spring clip',(.607,y,.785),(.026,.033,.043),alloy,p,.0021)
        disc('Sill clasp',(.62,y,.792),(1,0,0),.007,.005,nick,p,14)

