"""NOCTURNE. A hand keeps its shape when the shell opens.
Deform a continuous slice of each finger including its free edge, capillaries
and crease lines. All geometry and performance are in the apparition rig.
"""
from edit import *
from passage import lightset,bank
from mathutils.bvhtree import BVHTree
def body_bvh(root):
    verts=[];faces=[];inv=root.matrix_world.inverted()
    for o in root.children:
        if o.type!='MESH' or not o.name.startswith(('Blind, bivalve mask','Imbricated plates','Axial husk','Pelagic cowl','Umbilicus','Facial keel','Soft palate','Hood cartilage','Maxilla','Pearled keel')):continue
        mat=inv@o.matrix_world
        n=len(verts)
        verts.extend([mat@v.co for v in o.data.vertices])
        faces.extend([tuple(a+n for a in face.vertices) for face in o.data.polygons])
    return BVHTree.FromPolygons(verts,faces)
def contact(surface,x,y):
    pos=surface.ray_cast(V((x,y,3.83)),V((0.,0.,-1.)))[0]
    return pos.z if pos!=None else None
def curl(point,L,pressure):
    # Distal interphalangeal, then proximal. Preserve the entire cross section
    # through the turn. The lattice smooths the knuckle between rigid segments.
    p=point.copy()
    for knot,z,deg in [(.727,.035,18.36),(.393,.079,24.87)]:
        origin=V((L*knot,0,z))
        t=ease((point.x-L*knot+.028)/.056)
        if t:p=(Matrix.Rotation(R(deg*t*pressure),3,'Y')@(p-origin))+origin
    return p
def bend(ob,L,index,timing):
    pieces=[piece for piece in ob.children if piece.type in ('MESH','CURVE')]
    la=bpy.data.lattices.new('Tendon · %02d'%index)
    la.points_u=33;la.points_v=2;la.points_w=2
    la.interpolation_type_u='KEY_BSPLINE';la.interpolation_type_v='KEY_LINEAR';la.interpolation_type_w='KEY_LINEAR'
    c=obj('Gesture · %02d'%index,la,ob,((1.26*L-.386)*.5,0.,0.))
    c.hide_render=True;c.display_type='WIRE';c.hide_select=True
    c.scale=((1.26*L+.481)/32.,.491,.537)
    co=V(c.location);sx,sy,sz=c.scale
    c.shape_key_add(name='Open',from_mix=False)
    for name,weight,source in [('Hook',1.,[(f,max(0.,v)) for f,v in timing]),('Release',-.47,[(f,max(0.,-v)/.47) for f,v in timing])]:
        k=c.shape_key_add(name=name,from_mix=False)
        for pt,dst in zip(la.points,k.data):
            x,y,z=pt.co
            result=curl(V((x*sx,y*sy,z*sz))+co,L,weight)-co
            dst.co=(result.x/sx,result.y/sy,result.z/sz)
        keys(k,'value',source)
    for piece in pieces:
        modifier=piece.modifiers.new('Tension · two joints','LATTICE')
        modifier.object=c
    return c
def bellt(t,origin,span):return math.exp(-((t-origin)/span)**2)
def performance(S,root,info):
    active('31   VESPERS    |    Poses and deformation')
    palms=[get('Hand '+str(i),root.children_recursive) for i in range(1,9)]
    # The thumb side lifts first. One wrist makes contact, its neighbour
    # yields. Near the centre, the opposing fingertips fold around the cheeks.
    shoulders=[(-2.539,.064),(-1.074,.0),(-.837,.0),(-3.741,-.32),(6.196,5.96),(7.41,-7.186),(-.94,.21),(-.16,-.21)]
    wrists=[(2.618,5.143,1.4),(-2.95,6.38,-1.1),(-3.303,4.1,.31),(2.642,8.394,-2.57),(-11.6,4.1,4.7),(9.3,2.4,-5.681),(1.54,-7.841,1.5),(-3.13,-9.337,-.37)]
    spreads=[[-1.,.13,.94,-2.43],[.84,-.915,-.4,1.15],[-4.338,-1.034,1.572,4.289],[1.985,.971,.593,2.172],[2.884,1.177,-1.88,-3.371],[1.9,1.891,-.673,-1.87],[-.13,-1.61,-1.16,2.34],[2.12,-1.08,-1.6,1.09]]
    pressure=[[.61,.79,.801,.57],[.65,.78,.658,.54],[-.21,.193,.323,.179],[.204,.317,.241,.266],[.492,.631,.625,.416],[.61,.742,.741,.453],[-.047,-.036,.037,.246],[.227,.166,.285,.273]]
    poses=[537,564,589,600,606,618,629,642,653,666,677,687,695,702,708,715,722,729,738,745,760,774,789,804,818,834,850,856]
    for i,palm in enumerate(palms):
        arm=palm.parent
        rx,rz=shoulders[i]
        sx,sy,sz=wrists[i]
        lag=[.0,11.43,5.167,16.42,4.29,21.14,9.043,18.73][i]
        motion=[];hands=[]
        for f in poses:
            settle=ease((f-578.-lag)/78.)
            press=ease((f-600.-lag)/79.)
            air=bellt(f,685.+lag,19.67)-.38*bellt(f,780.+lag,31.)
            take=.74*bellt(f,723.+lag*.43,12.041)
            if i in (4,5):settle=ease((f-519.)/21.)
            flare=(1.-ease((f-604.)/79.))*(4.76 if i==4 else -5.122) if i in (4,5) else 0.
            motion.append((f,(R(rx*settle-.28*take+.091*air),R(-.617*air),R(rz*settle+.258*air+flare))))
            hands.append((f,(R(sx*settle-1.2*air),R(sy*settle-1.67*air+.33*take),R(sz*press+.87*air-.88*take))))
        keys(arm,'delta_rotation_euler',motion)
        azimuth=palm.rotation_euler.z
        keys(palm,'rotation_euler',[(f,(x,y,azimuth+z)) for f,(x,y,z) in hands])
        for j in range(4):
            ob=get('Finger '+str(j+1),palm.children)
            L=(.67,.90,.937,.809)[j]
            l=(lag*.813+3.63*(j if i%2 else 3-j))
            timing=[];move=[]
            for f in poses:
                t=f-l
                a=ease((t-602.)/83.)
                lift=bellt(t,665.,16.9)
                splay=bellt(t,689.,10.8)
                recede=bellt(t,750.,29.)
                tighten=bellt(t,702.,12.85)+.519*bellt(t,813.,16.)
                tension=pressure[i][j]*a+.087*lift-.113*splay+.151*tighten-.084*recede
                if i>=6:tension=pressure[i][j]*a+.037*tighten-.033*recede
                timing.append((f,clamp(tension,-.452,.993)))
                y=spreads[i][j]*a
                amp=.23 if i>=6 else 1.
                y+=amp*(-5.24*splay+2.774*lift-1.94*recede)
                z=(j-1.5)*(-1 if i%2==0 else 1)*(1.02*a+4.13*splay-1.13*tighten)
                move.append((f,(R((1.5-j)*1.05*a),R(y),R(z))))
            keys(ob,'delta_rotation_euler',move)
            bend(ob,L,4*i+j+1,timing)
    info('motions','two articulations on 32 fingers plus 8 moving wrists')
def settle(S,root,skin,info):
    # Solve short local rotations. A glove cups the face while the outer
    # pair flexes in the air. Test the actual evaluated pad and nail through
    # their lattices against a BVH of the rearmost plates and paired mask.
    active('31   VESPERS    |    Poses and deformation')
    curves1=[];frames=list(range(579,856))
    for i in (1,2,3,4,7,8):
        hand=get('Hand '+str(i),root.children_recursive)
        for j in range(1,5):
            q=get('Finger '+str(j),hand.children)
            pad=get('Finger  /  bending skin',q.children)
            nail=get('Finger  /  curved ungual plate',q.children)
            curves1.append((i,j,q,pad,nail,[],[]))
    dg=bpy.context.evaluated_depsgraph_get()
    for f in frames:
        S.frame_set(f)
        inv=root.matrix_world.inverted()
        for i,j,ob,pad,nail,base,result in curves1:
            m=inv@ob.matrix_world
            base.append(tuple(ob.rotation_euler))
            verts=pad.evaluated_get(dg).data.vertices
            nails=nail.evaluated_get(dg).data.vertices
            pts=[verts[k*24+18].co.copy() for k in [30,35,36,43,45,52,55,61,64,70,71,76,79,85,91,96,101,103]]
            pts.extend([nails[-1].co.copy(),nails[24*37+18].co.copy()])
            onset=ease((f-582.)/22.) if i>=7 else ease((f-591.-i*.497)/45.)
            desired=(.019 if i in (1,3) else .012)+.024*bellt(f,661.+2.52*j+i*5.6,27.)+.051*bellt(f,687.+3.2*j+i*4.,10.)+.006*sin(.14*f+i+j)
            def clearance(deg):
                mv=m@Matrix.Rotation(R(deg),4,'Y')
                gap=9.
                for ix,v in enumerate(pts):
                    x,y,z=mv@v
                    zz=contact(skin,x,y)
                    if zz!=None:gap=min(gap,z-zz)
                    if i==1 and ix==len(pts)-2:
                        for dx,dy in ((.012,.0),(-.012,.0),(.0,-.013),(.0,.013)):
                            zz=contact(skin,x+dx,y+dy)
                            if zz!=None:gap=min(gap,z-zz)
                return gap
            probe=clearance(.0)
            if onset<.0001 or probe>2.:
                result.append(0.)
                continue
            lower=-34. if probe<desired else 0.
            upper=.0 if probe<desired else (13.25 if i in (2,4) else 7.3)
            for it in range(9):
                md=.5*(lower+upper)
                if clearance(md)>desired:lower=md
                else:upper=md
            result.append(lower*onset)
    amplitudes=[]
    for i,j,finger,pad,nail,base,result in curves1:
        # One-sided filtering keeps the side that avoids penetrating the mask.
        # Keep a slight variance in how the nails trail the pads.
        lows=[min(result[z]+.243*abs(k-z)**1.45 for z in range(max(0,k-15),min(len(result),k+16))) for k in range(len(result))]
        kernel=np.exp(-np.arange(-7,8)**2/11.3)
        smooth=np.convolve(np.pad(lows,(7,7),'edge'),kernel/kernel.sum(),mode='valid')
        delta=[min(r+.023,s-.025) for r,s in zip(result,smooth)]
        amplitudes.append((min(delta),max(delta)))
        erase_keys(finger,{'rotation_euler'})
        keys(finger,'rotation_euler',[(f,(x,y+R(angle),z)) for f,(x,y,z),angle in zip(frames,base,delta)])
    info('palmar envelope',len(amplitudes),'curves',len(frames),'knots',round(min(v[0] for v in amplitudes),2),round(max(v[1] for v in amplitudes),2))
def patina():
    cover=surface('Vespers   /   Dark carmine','160f15',.194,.36,.226,pattern=(10.7,'48363b',1.61),bump=(223,.234,.00174),sss=.084)
    horn=surface('Vespers   /   Smoky plum','120f19',.327,.36,.274,pattern=(8.7,'514147',2.6),bump=(326,.154,.0012),sss=.051)
    tint=surface('Vespers   /   Vessel tint','4f1911',.0,.372,.071,pattern=(34.7,'873617',1.8),bump=(124,.15,.00165),sss=.115,emit=('c0461b',.123))
    sinew=surface('Vespers   /   Moist fold','190c14',.104,.252,.31,pattern=(11.1,'613032',2.02),bump=(237,.277,.00163),sss=.14)
    pale=surface('Vespers   /   Delaminated skin','544036',.262,.424,.139,pattern=(36.,'86624d',.695),bump=(345,.196,.0013))
    dark=mat('Bone   /   split')
    for ob in [cover,horn]:
        bs=ob.node_tree.nodes.get('Principled BSDF')
        setin(bs,'Thin Film Thickness',239.35 if ob==cover else 412.68);setin(bs,'Thin Film IOR',1.41)
        setin(bs,'Coat Roughness',.201)
    bs=tint.node_tree.nodes.get('Principled BSDF')
    keys(bs.inputs['Emission Strength'],'default_value',[(f,v) for f,v in [(600,.011),(625,.083),(643,.184),(655,.287),(669,.217),(691,.169),(704,.321),(715,.367),(723,.194),(745,.294),(792,.322),(812,.601),(827,.13),(845,.021)]])
    return cover,horn,tint,sinew,pale,dark
def wrists(palms,mats):
    skin,horn,blood,wet,pearl,dark=mats
    for i,palm in enumerate(palms):
        h=1 if i%2 else -1
        rng=random.Random(711+i*529)
        cuff(palm,h,mats)
        # A fold that continues from the forearm towards the rooting saddles.
        # Woven membranes obscure the joints and keep the knuckles articulated.
        def back(t,u):
            x=-.13+.621*t-.076*u*u*t
            w=.115+.091*ease(t)*sin(pi*(t+.22)*.711)-.019*sin(1.652*t*pi)
            y=u*w*h+.01*h*t+.014*h*sin(4.3*t)
            z=.108-.012*sin(1.43*t*pi)+.052*t+.009*sin(1.45*t*pi)*sin(u*11.+t*1.7)
            z+=.00365*sin(22.*u+7*t)*sin(pi*t)-.113*(u*u)*(.681+.14*t)
            return V((x,y,z))
        m=grid('Carpal  /  webs',[[back(t,u) for u in np.linspace(-1,1,42)] for t in np.linspace(.008,1,51)],skin,palm,rev=h>0)
        v=m.modifiers.new('Tegument','SOLIDIFY');v.thickness=.0082
        folds=[];streaks=[];fibres=[]
        for k in range(17):
            u0=rng.uniform(-.991,.991)
            off=rng.uniform(.06,.31);end=rng.uniform(.653,1.)
            layer=[]
            for t in np.linspace(.0,1.,29):
                u=u0*(.63+.53*t)+.031*sin(t*4.3+u0*8.)
                p=back(mix(off,end,t),u)+V((0.,0.,.001))
                layer.append((*p,.035+sin(t*pi)**.72))
            (streaks if k%5 else fibres).append(layer)
        for k in range(8):
            at=.017+.032*k
            folds.append([(*(back(at+.083*u*u+.008*sin(11.*u),u)+V((0.,0.,.0025))),.032+(1-u**2)**.47) for u in np.linspace(-1,1,27)])
        chain('Carpal  /  relaxed creases',folds,.00234,dark,palm,1)
        chain('Carpal  /  ligament',streaks,.0031,wet,palm,1)
        chain('Carpal  /  underneath the shell',fibres,.00191,blood,palm,1)
        # Keratin wrapping the thumb, leaving the dark lower pad intact.
        pp=[(.172,-.083,.025,.1),(.323,-.208,.033,.098),(.534,-.329,.023,.073),(.741,-.327,-.041,.053),(.825,-.314,-.065,.036),(.886,-.277,-.099,.012)]
        ctrl=np.array(smooth(pp,13))
        def thumb(t,u):
            x,y,z,r=(float(np.interp(t,np.linspace(0.,1.,len(ctrl)),a)) for a in ctrl.T)
            return V((x-.004*cos(t*18.2+3.1*u),h*(y+r*u),z+r*(1.054-.61*u*u)))
        for a,b in [(.01,.437),(.402,.657),(.642,.965)]:
            rows=[[thumb(mix(a,b,t)-.019*v*v,v) for v in np.linspace(-1,1,21)] for t in np.linspace(0.,1.,22)]
            ob=grid('Thumb  /  dorsal scale',rows,horn,palm,rev=h>0)
            mode=ob.modifiers.new('Plate','SOLIDIFY');mode.thickness=.0057
            for j in [2,5,16,18]:
                line('Thumb  /  crescent',[(*row[j],.027+sin(pi*i1/21.)**.46) for i1,row in enumerate(rows)],.00196,pearl if j==5 and a>.47 else dark,palm,1)
            line('Thumb  /  capsular fold',rows[0],.00446,wet,palm,1)
        tube('Thumb  /  horn',[(x,y*h,z,g,q) for x,y,z,g,q in [(.738,-.324,.019,.016,.006),(.779,-.308,.014,.041,.023),(.852,-.291,-.032,.033,.014),(.918,-.267,-.092,.021,.009),(.959,-.248,-.132,.012,.006),(.994,-.233,-.181,.00068,.0007)]],mat('Ungual   /   pearl'),palm,24,6,axis=(0,1,0))
        silk('Thumb  /  pale leading edge',[(.779,-.343*h,.019,.078),(.858,-.318*h,-.031,.78),(.916,-.286*h,-.09,.92),(.959,-.259*h,-.131,.56),(.994,-.233*h,-.18,.045)],.00262,pearl,palm,1)
def cuticle(root,mats):
    skin,horn,blood,wet,pearl,dark=mats
    rng=random.Random(371)
    for i in range(1,9):
        arm=get('Votive arm '+str(i),root.children)
        # Follow the centres of the two existing limb meshes. No world-space
        # strip can drift through the shell when the shoulder moves.
        for route in ['Brachial carapace','Long radius']:
            mesh=get(route,arm.children).data
            sites=np.array([v.co[:] for v in mesh.vertices]).reshape(-1,22,3)
            n=len(sites)-1
            def section(t,v,depth=0.):
                v=v*22/tau
                a=clamp(t,.0001,.9999)*n;j=int(a)
                mid=sites[j]*(1-a+j)+sites[j+1]*(a-j)
                u=math.floor(v);pos=mid[u%22]*(1-v+u)+mid[(u+1)%22]*(v-u)
                return V(pos+(pos-mid.mean(0))*depth)
            flutes=[];rifts=[]
            for index in range(4):
                t0=.139+index*.115+rng.uniform(-.024,.012)
                t1=t0+.214-index*.017
                for h in (-1,1):
                    def line0(t,u):
                        a=t0+(t1-t0)*t+.027*u*u+.013*h*u+.027*sin(t*pi)*u
                        angle=h*(.064+.91*u+.292*t+.09*sin(3.*t+u))+.111*sin(t0*19.)
                        thick=.015+.088*sin(pi*t)**.77+.13*(1.-t)**2+.027*cos(3.*u*pi)
                        return section(a,angle,thick*(.37+.583*sin(pi*u)))
                    rows=[[line0(t,u) for u in np.linspace(0.,1.,13)] for t in np.linspace(0.,1.,17)]
                    ob=grid('Humerus  /  sutured lamella',rows,horn if index%2==0 else skin,arm,rev=h>0)
                    m=ob.modifiers.new('Cuticle','SOLIDIFY');m.thickness=.0049
                    flutes.append([(*p,.032+sin(pi*j/12.)**.61) for j,p in enumerate(rows[0])])
                    for a in [1,10]:
                        rifts.append([(*row[a],.041+sin(k*pi/16.)**.59) for k,row in enumerate(rows)])
            chain('Humerus  /  translucent lip',flutes,.0041,wet,arm,1)
            chain('Humerus  /  occluded seam',rifts,.0029,dark,arm,1)
            quarters=[]
            for h in [-1.,1.]:
                pts=[(*section(t,h*(.23+.265*sin(2.*t*pi)),.07),.063+sin(pi*t)**.46) for t in np.linspace(.071,.896,33)]
                quarters.append(pts)
                pts=[(*section(t,h*(.032+.308*sin(2.*t*pi)),.085),.019+sin(pi*t)**.61) for t in np.linspace(.12,.867,35)]
                if i<=4 and route=='Long radius':line('Humerus  /  lit border',pts,.00283,blood,arm,1)
            chain('Humerus  /  vein',quarters,.00532,wet,arm,1)
def features(root,surface,mats):
    # A tactile growth pattern recalling the profile of a cocoon, with narrow
    # pairs of pores and interrupted dark fibres below the articulated hands.
    skin,horn,blood,wet,pearl,dark=mats
    rng=random.Random(115651)
    for h in [-1.,1.]:
        shields=[];cables=[];vessels=[];scars=[];thinning=[]
        for i in range(15):
            y=3.121+.156*i+rng.uniform(-.056,.043)
            xc=.333+.117*sin(13.*y)+rng.uniform(-.1,.1)
            xl=.824+.116*sin(2.*y)
            yy=y+.074+.061*sin(i*1.531)
            for k in range(4):
                pts=[]
                for u in np.linspace(.0,1.,23):
                    x=mix(xc,xl,u)+.022*sin(i*2.36+u*8.)+.074*k*u
                    v=yy+.0191*k+.094*sin(x*7.3+i*.481)+.143*u+.011*cos(9.47*u+k*.843)
                    z=contact(surface,h*x,v)
                    if z is None or z<1.32 or (pts and abs(pts[-1][2]-z)>.056):break
                    pts.append((h*x,v,z+.001,.031+sin(u*pi)**.61))
                if len(pts)>5:(vessels if k==0 and i%3 else scars if k!=3 else thinning).append(pts)
        # Pores interrupt the vein. Their elliptical rims are aligned with
        # the local slope, and the darkest tone sits below a polished edge.
        for i in range(68):
            y=3.433+2.2*rng.random()
            x=.315+.305*sin(.91*(y-3.4))+.192*rng.uniform(-1.,1.)
            z=contact(surface,x*h,y)
            if z is None or z<1.546:continue
            cen=V((h*x,y,z))
            _,normal,_,_=surface.ray_cast(V((h*x,y,3.83)),V((0,0,-1)))
            if normal.z<0:normal=-normal
            r=.0047+rng.random()**2*.0131
            a=normal.cross(V((0.,1.,0.))).normalized()
            b=normal.cross(a).normalized()
            shields.append([(*(cen+a*r*cos(angle)+b*1.431*r*sin(angle)+.0013*normal),.672+.261*cos(angle*2.+i)) for angle in np.linspace(0.,tau,12,endpoint=False)])
            if i%4==1:
                ball('Mask  /  sensory freckle',cen+normal*.001,(r,r*1.387,r*.34),dark,root,normal.to_track_quat('Z','Y').to_euler(),14)
        chain('Mask  /  rim cells',shields,.0023,wet,root,1,True)
        chain('Mask  /  subcutaneous filaments',vessels,.00396,blood,root,1)
        chain('Mask  /  faint growth',scars,.00214,skin,root,1)
        chain('Mask  /  epidermal sheen',thinning,.00171,pearl,root,1)
        # Drooping tendrils follow two larger structural bows. Vary the
        # trajectory along the contour and thread them across the negative space.
        for i in range(7):
            w=i/6
            pts=[(h*1.648,2.367,.882,1.),(h*(1.96+.51*w),3.531+.147*w,.948+.173*w,.944),
                 (h*(2.022+.221*w),4.534+.519*w,1.087+.581*w,.731),(h*(1.13+.341*w),5.841+.19*w,1.087+.433*w,.456),
                 (h*(.441+.321*w),6.239+.468*w,.974+.214*w,.142),(h*.352,6.23+.551*w,.707,.031)]
            for j in range(4):
                q=rng.uniform(.012,.072)
                cables.append([(x+.044*j*sin(pi*k/5.),y+q*rng.random(),z+.012*j+.032*sin(k*6.+w*4.),r) for k,(x,y,z,r) in enumerate(pts)])
            silk('Cowl  /  pliant root',pts,.019 if i%2 else .031,skin if i%3 else wet,root,2)
        chain('Cowl  /  fine hair', [smooth(v,8) for v in cables],.0046,wet,root,1)
def radiance(root,p):
    # Oblique silver from the storm runs across the joints and reveals dark
    # surfaces against the amber sky. Light linking spares the cockpit.
    targets=lightset('dorsal membrane',root.children_recursive)
    front=lightset('votive wrists',[o for i in range(1,9) for o in get('Votive arm '+str(i),root.children).children_recursive])
    shift=[(604,(-.923,.772,.08)),(639,(-.763,1.254,-.122)),(680,(-.582,.969,-.328)),(711,(.084,.407,.361)),(742,(.597,.037,.473)),(819,(1.68,-1.343,.515)),(851,(1.883,-1.421,.311))]
    k=bank('ivory crack',p,targets,(-5.39,3.01,5.063),(0.,2.89,.94),'becdfa',5.73,1.371,shift,[(604,.0),(605,245.),(621,572.),(624,1247.),(630,408.),(663,316.),(689,599.),(704,749.),(733,691.),(755,803.),(792,988.),(826,666.),(835,472.),(848,116.),(853,.0)],-49)
    f=bank('folds of the hands',p,front,(4.779,4.291,5.645),(.1,3.68,1.464),'c5dcff',4.221,3.851,shift,[(604,.0),(605,176.),(645,676.),(679,562.),(701,943.),(719,1193.),(741,952.),(779,724.),(820,693.),(850,293.),(853,.0)],15)
    f.visible_glossy=False
    for fc in curves(k.data):
        if fc.data_path=='energy':
            for kp in fc.keyframe_points:
                kp.co[1]*=.64;kp.handle_left[1]*=.64;kp.handle_right[1]*=.64
            fc.update()
    s=bank('extensor edge',p,front,(1.441,7.59,4.24),(.1,3.49,1.48),'f7b574',3.231,.267,shift,[(604,.0),(605,109.),(634,228.),(669,176.),(689,293.),(719,194.),(736,216.),(755,103.),(819,183.),(850,192.),(853,.0)],-62)
    for l in (k,f,s):l.data.specular_factor=.486
def diverge(S,b):
    # Same shoulder camera and line of sight. G leans into the gesture. I
    # re-establishes the enormous span and sinks back behind the canopy arch.
    observations=[]
    for f,mm,roll,dx,dy in [
        (544,1.,0.,.0,.0),(604,1.0,.0,.0,.0),(628,1.03,.45,-.009,.004),
        (656,1.107,1.343,-.021,.008),(675,1.211,2.776,-.036,.022),
        (686,1.263,3.695,-.046,.036),(714,1.121,.0,-.014,.014),
        (741,.974,-1.83,.01,-.021),(759,.933,-4.476,.012,-.036),
        (781,.867,-7.981,.016,-.051),(807,.821,-10.326,.019,-.065),
        (827,.799,-11.746,.024,-.073),(842,.818,-12.842,.018,-.051),
        (853,.872,-13.145,.012,-.046)]:
        S.frame_set(f)
        q=b.rotation_quaternion.copy()@Euler((0.,0.,R(roll))).to_quaternion()
        observations.append((f,q,b.data.lens*mm,b.data.shift_x+dx,b.data.shift_y+dy))
    for target,paths in [(b,{'rotation_quaternion'}),(b.data,{'shift_x','shift_y','lens'})]:
        for fc in curves(target):
            if fc.data_path not in paths:continue
            for j in reversed(range(len(fc.keyframe_points))):
                if fc.keyframe_points[j].co[0]>=544:fc.keyframe_points.remove(fc.keyframe_points[j],fast=True)
            fc.update()
    for f,q,mm,x,y in observations:
        key(b,'rotation_quaternion',f,q);key(b.data,'lens',f,mm)
        key(b.data,'shift_x',f,x);key(b.data,'shift_y',f,y)
def temper():
    # The scutes are darkest in the middle. Break up the broad reflection
    # using low-contrast roughness islands and tiny discontinuities.
    from finish import op,calc,layer,connect,mapped
    for code,prefix in enumerate(('Ecdyse   ·   basalt nacre','Ecdyse   ·   weathered scutes','Ecdyse   ·   jet / obsidian','Ecdyse   ·   fossil ivory','Bone   /   blood-black chitin','Vespers   /   Smoky plum','Ungual   /   pearl')):
        m=mat(prefix)
        nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
        xy=node(nt,'ShaderNodeTexCoord',-2590,-2471)
        sc=(2.326,1.167,3.883) if code in (0,1,3) else (1.17,3.27,2.33)
        src=mapped(nt,xy.outputs['Object'],sc,(1.07,.87,.338),-2244,-2584)
        k=node(nt,'ShaderNodeTexNoise',-1911,-2584,Scale=14.8 if code<=3 else 31.37,Detail=6.66,Roughness=.67,Distortion=1.61)
        connect(nt,src,k,'Vector')
        gr=node(nt,'ShaderNodeMapRange',-1653,-2618,From_Min=.241,From_Max=.806,To_Min=-.093,To_Max=.189)
        plug(nt,k,'Fac',gr,'Value')
        rough=bs.inputs['Roughness'].links[0].from_socket
        diff=op(nt,rough,gr.outputs[0],'ADD',-1391,-2435);connect(nt,diff,bs,'Roughness')
        amount=.00241 if code<=3 else .000654
        n=layer(nt,k.outputs[0],amount,.363,-1183,-2846,bs.inputs['Normal'].links[0].from_socket)
        connect(nt,n,bs,'Normal')
        setin(bs,'Coat Weight',.083 if code in [3,4,5] else .156)
        setin(bs,'Coat Roughness',.298 if code!=6 else .18)
        setin(bs,'Specular IOR Level',.366 if code!=3 else .31)
        if code in (0,1,3):
            mul=node(nt,'ShaderNodeMixRGB',66,-2227);mul.blend_type='MULTIPLY'
            setin(mul,0,1.)
            setin(mul,2,(.542,.629,.831,1.) if code==3 else (.914,.849,.914,1.))
            connect(nt,bs.inputs['Base Color'].links[0].from_socket,mul,1)
            plug(nt,mul,'Color',bs,'Base Color')
def cuff(palm,h,mats):
    shell,horn,blood,sinew,pearl,dark=mats
    for i in range(3 if palm.name[-1] in "1247" else 4):
        # Irregular rounded lips where the tendon packet meets the wrist.
        u0=i/3.
        def ridge(t):
            return V((-.192+.039*i+.057*t*t+.027*t*h,
                      (.11-.014*cos(3.047*t)) * t,
                      .111+.029*u0-.039*t*t+.00642*sin(9.21*t+u0)))
        path=[]
        for t in np.linspace(-1.,1.,21):
            r=.012+.0021*cos(pi*t*5.-2.*u0)
            x,y,z=ridge(t)
            path.append((x,y,z,r*(1.-.72*t*t),r*(1.44-t*t)))
        tube('Carpal  /  thickened connection',path,horn if i<3 else sinew,palm,n=11,d=1,axis=(0.,0.,1.))
        if i<3:
            line('Carpal  /  capillary',[(*(ridge(t)+V((.007,.0,.014))),.013+.821*(1.-t*t)) for t in np.linspace(-1.,1.,24)],.00246,dark if i!=2 else blood,palm,1)
def setup(S,p,info):
    root=get('MIRAGE ',p.children)
    S.frame_set(707)
    skin=body_bvh(root)
    performance(S,root,info)
    settle(S,root,skin,info)
    coll=active('32   VESPERS    |    Tissues')
    mats=patina()
    wrists([get('Hand '+str(i),root.children_recursive) for i in range(1,9)],mats)
    cuticle(root,mats)
    features(root,skin,mats)
    import alar
    alar.setup(root,mats)
    import vigil
    vigil.setup(root,mats)
    temper()
    radiance(root,p)
    diverge(S,get('02   The witness'))
    for o in list(coll.objects):
        if o.type in ('MESH','CURVE'):vis2(o,541,852)
    S.frame_set(1)
