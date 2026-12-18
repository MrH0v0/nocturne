"""A reflected pupil becomes a little circle of living amber on the mask.
The macro rig is parented to the existing shell and withdraws into it as the camera leaves.
"""
from edit import *

def glassworks():
    iris=surface('Ocelli   /   striate amber','3d1006',.14,.291,.24)
    nt=iris.node_tree
    bs=nt.nodes.get('Principled BSDF')
    a=node(nt,'ShaderNodeAttribute',-410,140)
    a.attribute_name='Pigment'
    plug(nt,a,'Color',bs,'Base Color')
    plug(nt,a,'Color',bs,'Emission Color')
    setin(bs,'Emission Strength',1.16)
    for f,e in ((605,.94),(609,1.18),(614,2.02),(620,1.29),(630,1.4),(643,1.84),(654,1.8),(664,2.08),(670,1.96)):
        key(bs.inputs['Emission Strength'],'default_value',f,e)
    jet=surface('Ocelli   /   hyaline pupil','020203',.28,.188,.38)
    tear=glass('Ocelli   /   tear film','fffaff',.41,.019,.135)
    crest=surface('Ocelli   /   dark limbus','0e0a0f',.34,.207,.61,pattern=(104.,'3a2629',.47),bump=(781,.214,.00011))
    mucosa=surface('Ocelli   /   inner lid','321410',.071,.318,.43,pattern=(133.,'a54f30',.33),bump=(673,.17,.00022),sss=.06)
    vein=surface('Ocelli   /   trefoil','221719',.36,.293,.31,pattern=(64.,'7b5131',1.),bump=(760,.194,.00034))
    bone=surface('Ocelli   /   laminated ivory','443437',.1,.363,.24,pattern=(46.,'ad937b',1.08),bump=(413,.23,.00044),sss=.03)
    amber=surface('Ocelli   /   coat of amber','553212',.17,.212,.49,pattern=(37.,'ac802e',1.1),emit=('e54e18',.198))
    return dict(iris=iris,jet=jet,tear=tear,crest=crest,mucosa=mucosa,vein=vein,bone=bone,amber=amber)

def lens(s,shell,dot,nth,mats):
    # An infinitesimal offset along the first camera ray keeps the pupil
    # exactly on the same projected point when the lens sits above the pit.
    s.frame_set(605)
    v=(shell.matrix_world.inverted()@s.camera.matrix_world.translation-dot.location).normalized()
    r=dot.scale.x*1.945
    foreground=nth%3==0
    pole=dot.location.copy()+v*r*.34
    rig=anchor('Prism   /   axis',shell,pole)
    rig.rotation_mode='QUATERNION'
    rig.rotation_quaternion=v.to_track_quat('Z','Y')
    # Keep a near-vertical aperture, even for the eyes turned away from the center.
    if abs((rig.rotation_quaternion@V((0,1,0))).x)>.6:
        rig.rotation_quaternion=v.to_track_quat('Z','X')
    g=random.Random(18945+nth*47)
    count,radial=(288,23) if foreground else (144,15)
    ang=tau/count
    pigment=[];fs=[];relaxed=[(0.,0.,.0)];startled=[(0.,0.,.0)]
    pigment.append((.001,.0006,.0004,1))
    # Correlated longitudinal fibres, broken into a dark limbal ring,
    # radiating crypts, copper collarette and a transparent domed front.
    phase=g.uniform(0,tau)
    for j in range(radial+1):
        for i in range(count):
            a=ang*i
            w=max(0,j-1)/(radial-1)
            p=a+.036*sin(12*a+phase+1.9*w)*w+.083*sin(3.7*w)*w
            u=.012*math.sin(5*p+phase)+.009*sin(3*p-1.06)+.006*sin(17*p+w*4.)
            dense=.63+.24*sin(a*33+phase+1.142*w)+.18*cos(61*a+3.1*w+.46)+.11*sin(97*a+1.11*w)+g.uniform(-.09,.09)
            for size,vertices in ((.365,relaxed),(.102,startled)):
                border=1.0/math.sqrt((cos(a)/size)**2+(sin(a)/(.436 if size>.3 else .53))**2)
                bias=ease((w-.15)/.85)
                t=mix(border,1.,w)*(1.+u*w)
                if j==0:t=border*.956
                z=-.033*t*t+.022*cos(t*4.45)*sin(pi*w)+.028*dense*math.sin(pi*w)
                z+=.018*exp(-((w-.134)/.092)**2)
                vertices.append((r*t*cos(p),r*t*sin(p)*1.046,r*z))
            if j==0:
                pigment.append((.001,.0006,.0004,1))
            else:
                cloud=.57+.43*sin(2*p+.8+phase)
                halo=.48+.59*exp(-((w-.156)/.174)**2)+.41*exp(-((w-.562)/.127)**2)*cloud
                band=1.-.93*ease((w-.602-.065*sin(7*p))/.315)
                grain=clamp((dense-.31)*1.28,.035,1.)
                arc=.69+.31*sin(a+.31)
                val=(.119+grain*1.21)*halo*band*(1. if foreground else .48)*arc
                ring=ease((w-.331)/.542)
                pigment.append((val*(.981-.68*ring),val*(.105+.273*grain+.211*cloud+.08*ring),val*(.038+.085*grain+.717*ring),1.))
    for i in range(count):fs.append((0,1+i,1+(i+1)%count))
    for j in range(radial):
        for i in range(count):
            a=1+j*count+i;b=1+j*count+(i+1)%count
            fs.append((a,a+count,b+count,b))
    eye=geo('Prism   /   radial crypts',relaxed,fs,mats['iris'],rig)
    eye.data.materials.append(mats['jet'])
    for f in eye.data.polygons[:2*count]:f.material_index=1
    pigment_map=eye.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
    pigment_map.data.foreach_set('color',np.array(pigment,dtype='f').ravel())
    eye.shape_key_add(name='Listening')
    close=eye.shape_key_add(name='Pinpoint')
    close.data.foreach_set('co',np.asarray(startled,dtype='f').ravel())
    delay=[0,5,3,0,6,2][nth]
    keys(close,'value',[(605+delay,0.),(609+delay,.06),(614+delay,1.),(620+delay,.923),
                        (628+delay,.773),(634+delay,.892),(645+delay,.084),(661+delay,.04)])
    def surface_point(a,t,h=.0):
        return (cos(a)*t*r,sin(a)*t*r*1.046,r*(.258-.274*t*t+h))
    rows=[[surface_point(i*tau/96,t) for i in range(96)] for t in np.linspace(.0001,1.048,19)]
    dome=grid('Prism   /   anterior chamber',rows,mats['tear'],rig,loop=True,rev=True)
    dome.visible_shadow=False
    # Seat the iris in an irregular deep, rolled lip. The rim curls beneath
    # the dark shell, so there is no floating disc on the raking view.
    rings=[]
    for j,(rr,h) in enumerate(((.965,-.055),(1.01,.043),(1.046,.076),(1.12,.038),(1.173,-.061),(1.185,-.224),(1.10,-.50),(.873,-.87))):
        row=[]
        for i in range(96):
            a=i*tau/96
            q=.016*cos(5*a+phase)+.012*sin(7*a-.121*j)+.013*sin(11*a+.141*j)
            row.append((cos(a)*(rr+q)*r,sin(a)*(rr+q)*1.046*r,r*(h+q*.87)))
        rings.append(row)
    grid('Prism   /   folded limbus',rings,mats['crest'],rig,loop=True,rev=True)
    for k in range(5):
        start=(k+.06)*tau/5+g.uniform(-.19,.23)
        pts=[]
        for t in np.linspace(0.,1.,29):
            a=start+t*g.uniform(.793,.807)
            z=1.021+.015*sin(7*a-.1)+.016*cos(5*a+phase)
            pts.append((r*z*cos(a),r*z*1.046*sin(a),r*(.064+.011*sin(3*a)),sin(pi*t)**.56))
        line('Prism   /   capillaries',pts,r*.016,mats['mucosa'],rig,1)
    for f,h in ((604,.001),(604.65,1.),(654,1.),(663,.71),(670,.001)):
        key(rig,'scale',f,(h,)*3)
        key(rig,'location',f,pole-v*(1.-h)*r*.43)
    keys(dot,'delta_scale',[(604,(1.,)*3),(604.64,(.001,)*3),(656,(.001,)*3),(664,(.56,)*3),(671,(1.,)*3)])

def intaglio(shell,mats):
    rng=random.Random(7426)
    cover=anchor('Prism   /   epidermal relief',shell)
    for mask in group('Blind, bivalve mask',shell.children_recursive):
        vs=np.array([v.co for v in mask.data.vertices]).reshape(70,46,3)
        def skin(x,y,z=.0):
            xx=clamp(x)*45;yy=clamp(y)*69
            i,j=min(44,int(xx)),min(68,int(yy))
            low=mix(vs[j,i],vs[j,i+1],xx-i)
            high=mix(vs[j+1,i],vs[j+1,i+1],xx-i)
            return V(mix(low,high,yy-j))+V((0.,0.,z))
        lines={k:[] for k in ('bone','vein','crest','mucosa','amber')}
        for n,(x,y,r) in enumerate([(.096,.895,.048),(.29,.875,.06),(.462,.852,.049),(.606,.82,.034),(.205,.834,.031),(.384,.81,.026),(.53,.784,.016)]):
            # Seven slightly unequal orbits per plate. The upper and lower
            # folds follow the surface instead of hanging as perfect rings.
            for upper in (-1,1):
                for j in range(6):
                    pts=[]
                    for t in np.linspace(0.,1.,51):
                        a=(t*.976+.009)*pi+.053*j
                        dx=r*(1.59+.113*j)*cos(a);dy=upper*r*(1.19+.07*j)*sin(a)
                        u=x+dx*1.18
                        v=y+(dy-.34*dx)/4.72
                        z=mix(.012,-.0006,j/5)+sin(pi*t)*.011
                        p=skin(u,v,z+rng.uniform(-.0007,.0007))
                        pts.append((*p,max(.006,sin(t*pi)**.55)*(.57+.32*cos(7*t+j*.64)+.16*math.sin(2*j))*r/.039))
                    lines[['mucosa','vein','bone','crest','bone','vein'][j]].append(pts)
            for j in range(14):
                q=j/13.
                width=rng.uniform(.5,1.06)
                xx=x+r*(q-.5)*2.86
                yy=y-.17*r*(q+.54)
                lean=.046+.047*x+rng.uniform(-.02,.02)
                end=rng.uniform(.09,.152)
                alt=rng.uniform(0,5)
                pts=[]
                for t in np.linspace(0.,1.,40):
                    u=xx-.54*lean*t-lean*sin(pi*t)+.019*sin(9*t+alt)*t
                    v=yy-t*end-.053*abs(xx-x)
                    p=skin(u,v,.002+.003*math.sin(17*t+alt))
                    pts.append((*p,width*(.44+.12*math.sin(16*t+alt))*sin(pi*t)**.67))
                lines[rng.choice(['bone','bone','crest','vein','mucosa','amber'])].append(pts)
        for typ,paths in lines.items():
            chain('Filigree   /   '+typ,paths,.0034 if typ!='amber' else .00124,mats[typ],cover,1)
    keys(cover,'location',[(604,(0,0,-.093)),(604.63,(0,0,0)),(653,(0,0,0)),(671,(0,0,-.098))])

def nacre(shell,mats):
    # Oblique overlapping shields interrupt the reflections in the eyeless
    # pits. Fine ridges fan away from each exposed black crescent.
    pits=sorted(group('Sense pit',shell.children_recursive),key=lambda o:o.name)
    assert len(pits)==14
    rng=random.Random(8092)
    for i,bowl in enumerate(pits):
        pos=i%7
        if pos in (1,3,4):continue
        h=1. if bowl.location.x>=0 else -1.
        cover=anchor('Prism   /   shield',shell,bowl.location.copy())
        rx,ry,rz=bowl.scale
        phase=rng.uniform(.25,1.3)
        def curve(a,t):
            # A slit whose edges curve relative to the centre of the mask.
            skew=a+h*.36
            edge=(.19 if pos<3 else .29)+.664*abs(cos(skew))**2.78
            edge+=.089*sin(3*skew+phase)+.024*cos(7*a+.62)
            radius=mix(edge,1.58,t)
            ax=cos(a)*radius+(.026+cos(a*2)*.107)*(1.-t)*h
            ay=sin(a)*radius+.07*sin(a*2.3)*sin(a)*(1.-t)
            rad=ax*ax+ay*ay
            p=math.sqrt(max(.09,1.-rad*.842))+.102-.61*ease((rad-.98)*.78)
            p+=.126*exp(-((t-.076)/.063)**2)+.068*cos(33*t+phase)*sin(pi*t)
            p+=.058*sin(8*a+t*4)*sin(pi*t)
            if t==0.:p-=.223
            return (ax*rx,ay*ry,p*rz)
        rows=[[curve(j*tau/114,t) for j in range(114)] for t in np.linspace(0.,1.,29)]
        cap=grid('Lamina   /   blind valve',rows,mats['crest'],cover,loop=True,rev=True)
        cap.data.materials.append(mats['mucosa'])
        for face in cap.data.polygons[:2*114]:face.material_index=1
        for side in [-1,1]:
            for k in range(4):
                v=[]
                for u in np.linspace(.003,.997,45):
                    a=side*(.11+u*2.938)-h*.36
                    x,y,z=curve(a,.084+.064*k+.008*sin(9*a+phase))
                    v.append((x,y,z+.002*rz,(.64+.28*cos(7*a))*sin(pi*u)**.58))
                line('Lamina   /   sill',v,.072*rz,mats[['vein','bone','crest','vein'][k]],cover,1)
        keys(cover,'location',[(604,bowl.location-V((0,0,rz*1.8))),(604.61,bowl.location),
                               (612,bowl.location+V((0,0,-rz*.121))),(623,bowl.location),
                               (646,bowl.location),(666,bowl.location-V((0,0,rz*1.88)))])
def moving_glints(shell):
    origin=V((0,5.59,1.822))
    # The blue strip seen in the observer's canopy drifts over the wet lens.
    # Two interrupted slits and a softer copper return are actual area lights.
    for i,(p,sz,w,c,k) in enumerate([((.428,.24,1.63),.223,.043,'94cbff',1.93),
                                     ((.377,.266,1.618),.046,.037,'cbecff',.58),
                                     ((-1.38,-.39,1.05),1.22,.314,'ffb771',17.4),
                                     ((1.22,.153,.774),.83,.15,'89b8ed',9.26)]):
        l=light('Prism   /   canopy return',origin+V(p),origin,0.,c,sz,shell,width=w)
        l.data.volume_factor=0.
        l.data.use_custom_distance=True
        l.data.cutoff_distance=3.61
        if i<2:
            l.data.diffuse_factor=.017
            l.data.transmission_factor=.1
        l.rotation_mode='QUATERNION'
        for f,x,y in [(605,.102,.036),(612,0.,-.018),(622,-.236,-.085),(640,-.403,-.168),(668,-.507,-.252)]:
            vec=V(p)+V((x,y,0.))*[1.,1.,.5,-.61][i]
            key(l,'location',f,origin+vec)
            key(l,'rotation_quaternion',f,(-vec).to_track_quat('-Z','Y')@Euler((0.,0.,.713 if i<2 else .126)).to_quaternion())
        keys(l.data,'energy',[(604,0.),(604.64,k*.77),(610,k*.952),(614,k*(2.18 if i!=2 else .88)),
                              (621,k*.79),(633,.547*k),(646,.388*k),(662,0.)])
def reveal(s):
    s.frame_set(605)
    shell=get('MIRAGE ')
    active('08    VEIL    |    Ocelli')
    dots=sorted(group('Catchlight',shell.children_recursive),key=lambda o:o.name)
    assert len(dots)==6
    mats=glassworks()
    for n,dot in enumerate(dots):lens(s,shell,dot,n,mats)
    intaglio(shell,mats)
    nacre(shell,mats)
    moving_glints(shell)
    for item in bpy.data.collections['08    VEIL    |    Ocelli'].objects:
        if item.type!='EMPTY':vis2(item,605,671)
    s['Occlusion study']='The pilot and six ocelli, 605 to 671'
    s.frame_set(1002)
