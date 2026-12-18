"""Garment-scale surfaces for the close focal lengths."""
from edit import *
from mathutils.bvhtree import BVHTree
from finish import op,calc,layer,connect,mapped
def make(cap):
    steel=mat('Cuff   /   machined')
    seal=mat('Cuff   /   oil resistant')
    slate=mat('Seal   /   black fluoropolymer')
    trim=mat('Suit   |   trim')
    pat=surface('Tarnish  /  smoke nickel','293333',.787,.363,.062,pattern=(207,'73766e'),bump=(1210,.367,.000218))
    edge=surface('Tarnish  /  edge polish','3a4449',.82,.231,.058,pattern=(372,'a7a7a1'),bump=(618,.142,.000064))
    shadow=surface('Baffle  /  acoustic felt','020306',.023,.802,.019,pattern=(514,'0c0e10'),bump=(1222,.473,.00037))
    tape=surface('Fleck  /  wear','52453d',.39,.49,.038,pattern=(229,'8c8373'),bump=(1173,.371,.000139))
    rng=random.Random(24547)
    # Shallow conical vent returns. The recessed woven screen is geometry throughout.
    for e in list(cap.children):
        if e.name.startswith(('Helmet vent','Service strip')): 
            e.animation_data_clear()
            e.hide_render=True;e.hide_viewport=True
    def tangent(u,v,d):
        return .2035-.0098*(u/.117)**2-.009*(v/.119)**2+d
    def plate(h,u,v,d):
        return V((h*tangent(u,v,d),u-.027,v-.014))
    for h in [-1,1]:
        rows=[];wire=[];flecks=[];clock=[]
        for i,u in enumerate([-.087,-.059,-.031,-.003,.025]):
            v=-.089+.007*((u+.024)*13.)**2
            def at(a,r,z):
                return plate(h,u+cos(a)*r,v+sin(a)*r,z)
            arc=np.linspace(0.,tau,48,endpoint=False)
            for mt,rad in [(seal,[.00683,.00667,.00626,.00599]),(pat,[.00612,.00595,.00546,.00522]),(edge,[.00525,.00502,.00484,.00473]),(slate,[.00489,.00462,.00432,.00409])]:
                heights={seal:(-.00018,.00082,.00134,.00142),pat:(.00143,.00195,.00228,.00238),edge:(.00237,.00244,.00236,.00208),slate:(.00205,.00189,.000964,.0005)}[mt]
                grid('Press  /  rolled flange',[[at(a,r,d) for a in arc] for r,d in zip(rad,heights)],mt,cap,True,rev=h<0)
            grid('Press  /  black inset',[[at(a,r,.00058) for a in arc] for r in [.00001,.0043]],shadow,cap,True,rev=h>0)
            for j in range(-6,7):
                x=j*.000597
                width=sqrt(.0041**2-x*x)
                wire.append([plate(h,u+x,v+y,.000798+.000034*cos(4163*y)) for y in np.linspace(-width,width,14)])
                wire.append([plate(h,u+y,v+x,.000809+.000041*sin(4163*y)) for y in np.linspace(-width,width,14)])
            a=rng.uniform(.1,4)
            flecks.append([(*at(a+k*.004,.00529,.00245),.194+sin(pi*k/12)) for k in range(13)])
        chain('Press  /  acoustic mesh',wire,.000111,pat,cap,0)
        chain('Press  /  scuffed finish',flecks,.000196,tape,cap,0)
        # Compression marks around a peripheral seam.
        pth=[]
        for j in range(45):
            y=-.090+j*.00255
            v=-.058-.002*abs(sin(11.4*y))
            pth.append(plate(h,y,v,.00065))
            if j%4==0:
                clock.append([plate(h,y,v-q,.00095) for q in (.003,.005 if j%12 else .0073)])
        line('Press  /  channel',pth,.00069,seal,cap,2)
        chain('Press  /  embossed marks',clock,.000297,pat,cap)
        # Machined arcs, the four actual inset sockets and the key detail.
        for j in range(4):
            a=.271+j*pi*.5
            pivot=V((.2092*h,.054+.0186*cos(a),.047+.0186*sin(a)))
            d=V((h,0,0))
            for r,z,m,n in [(.00343,.0,seal,28),(.00296,.00057,steel,28),(.00154,.00102,shadow,6)]:
                disc('Press  /  set screw',pivot+z*d,d,r,.00108,m,cap,n,.00017)
        c=V((.2253*h,.054,.047));d=V((h,0,0))
        ring('Press  /  rim of slot',c,.0045,.0045,0,.00059,pat,cap,32)
        disc('Press  /  key',c+.00062*d,d,.0035,.00077,edge,cap,40,.00024)
        q=V((0,.00221,.00141));c+=.0011*d
        line('Press  /  recessed key',[c-q,c+q],.00057,shadow,cap)
        # A smooth welt follows the cheek, sampled directly on the scan.
        mask=get('Breath  /  folded rubber',cap.children)
        m=mask.data
        bvh=BVHTree.FromPolygons([v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons])
        def proj(y,z,lift):
            pt,n,_,_=bvh.ray_cast(V((h*.247,y,z)),V((-h,0.,0.)))
            if pt is None:return None
            if n.x*h<0:n=-n
            return pt+V((h*lift,.0,.0))+.00008*n
        def seam(x,m,r):
            if len(x)<4:return
            b=[x[0]]+[(a+2*b+c)*.25 for a,b,c in zip(x,x[1:],x[2:])]+[x[-1]]
            line('Press  /  cheek weld',[(*v,.057+sin(pi*k/(len(b)-1))**.25) for k,v in enumerate(b)],r,m,cap,2)
        for off,rd,mt in [(0.,.00099,slate),(-.00143,.00041,seal),(.00132,.00039,steel)]:
            row=[]
            for k in np.linspace(0.,1.,125):
                y=.264-.0472*k+.00271*sin(4.74*k);z=-.0309-.0384*k-.005*sin(3.774*k)+off
                v=proj(y,z,.00041)
                if v is None or row and (row[-1]-v).length>.00343:
                    seam(row,mt,rd);row=[]
                if v is not None:row.append(v)
            seam(row,mt,rd)
    # Felt millwork visible between the annular ribs of the central mouthpiece.
    d=V((0.,.941,.34)).normalized();cp=V((0,.300,-.090))
    side=V((1.,0.,0.));up=side.cross(d)
    def relief(r,z,span,steps=83):
        return [cp+d*z+r*(cos(a)*side+sin(a)*up) for a in np.linspace(*span,steps,endpoint=False)]
    for r,z,r0,mt in [(.0328,.0081,.00062,pat),(.0292,.01,.00047,slate),(.0253,.0132,.00058,pat),(.022,.0151,.000461,edge),(.0061,.0167,.0004,pat)]:
        line('Press  /  reeded valve',relief(r,z,(0.,tau)),r0,mt,cap,1,True)
    flutes=[];knurl=[]
    for i in range(93):
        a=tau*i/93.
        pt=cos(a)*side+sin(a)*up
        knurl.append([cp+d*z+pt*.03351 for z in [.0002,.0013,.0059]])
    for i in range(68):
        a=tau*i/68.+.1
        pt=cos(a)*side+sin(a)*up
        flutes.append([cp+d*.01485+pt*r for r in [.0136,.0148,.0175]])
    chain('Press  /  rolled rim',knurl,.000273,slate,cap,1)
    chain('Press  /  gauze screen',flutes,.000219,pat,cap,1)
    disc('Press  /  inner ring',cp+d*.01464,d,.0172,.00028,shadow,cap,72,.0001)
    # Only a few local knocks break the painted perimeter. Isolated, never a uniform line.
    w=[]
    for i in range(28):
        a=rng.uniform(.0,tau);arc=rng.uniform(.016,.134)
        row=relief(.0328,.00861,(a,a+arc),11)
        w.append([(*v,rng.uniform(.431,1.35)*sin(pi*j/10.)) for j,v in enumerate(row)])
    chain('Press  /  wear',w,.000296,tape,cap,1)

