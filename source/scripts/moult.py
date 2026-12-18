"""NOCTURNE — last wyvern. A flexible continuous sail with healed seams,
torn margins, translucent vessels and a new articulated, scaled brow.
Run from Blender in the background. The handheld camera and the principal
poses on the shoulder, body and tail are inherited without retiming.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from raccord import *
from passage import lightset
from mathutils.bvhtree import BVHTree
TAG='Strix   /   '
def seen(ob):
    vis2(ob,1,216)
    return ob
def retire(ob):
    key(ob,'hide_render',1,True)
    key(ob,'hide_viewport',1,True)
    for fc in curves(ob):
        if fc.data_path in ('hide_viewport','hide_render'):
            for pt in fc.keyframe_points:pt.co.y=1.
def wear(m):
    # Thin backlighting through the parchment. Let the relief remain
    # visible in silhouette even in front of the leader in the clouds.
    mat=m.copy();mat.name=TAG+'smoke and honey'
    t=mat.node_tree;out=t.nodes['Material Output']
    shader=out.inputs[0].links[0].from_socket
    tx=node(t,'ShaderNodeTexCoord',-1286,-1352)
    noise=node(t,'ShaderNodeTexNoise',-1047,-1380,Scale=4.27,Detail=5.68,Roughness=.628,Distortion=.661)
    plug(t,tx,'Object',noise,0)
    dye=ramp(t,-790,-1331,[(.204,'210c0a'),(.376,'5c1e0e'),(.589,'9c3719'),(.827,'da943a')])
    plug(t,noise,0,dye,0)
    trans=node(t,'ShaderNodeBsdfTranslucent',-344,-1026);plug(t,dye,0,trans,0)
    mix1=node(t,'ShaderNodeMixShader',593,-198)
    t.links.new(shader,mix1.inputs[1]);plug(t,trans,0,mix1,2);setin(mix1,0,.234)
    out.location=(864,210)
    plug(t,mix1,0,out,0)
    return mat
def hot_edge():
    m=lightmat(TAG+'hot fringe','fe803b',3.3)
    t=m.node_tree;bs=t.nodes['Emission']
    tx=node(t,'ShaderNodeTexCoord',-1086,-476)
    n=node(t,'ShaderNodeTexNoise',-841,-421,Scale=13.412,Detail=2.5,Roughness=.59,Distortion=.51)
    n.noise_dimensions='4D'
    plug(t,tx,'Object',n,0)
    keys(n.inputs['W'],'default_value',[(1,-.827),(70,-.404),(150,1.08),(221,2.364)])
    dye=ramp(t,-544,-384,[(.16,'31120d'),(.32,'55150a'),(.441,'ae3811'),(.597,'f38021'),(.691,'ffd482'),(.845,'fff3bc')])
    plug(t,n,0,dye,0);plug(t,dye,0,bs,'Color')
    keys(bs.inputs['Strength'],'default_value',[(53,3.03),(72,5.41),(92,2.77),(104,4.18),(117,5.24),
        (131,2.271),(148,3.417),(156,4.884),(173,2.433),(192,4.01),(214,3.32)])
    return m
def bend(o,h):
    if not o:return
    seen(o)
    o.shape_key_add(name='Spread')
    flex=o.shape_key_add(name='Pressure at the tip',from_mix=False)
    flex.slider_min=-1.
    for pt in flex.data:
        q=clamp((abs(pt.co.x)-.88)/3.)
        pt.co.z+=.491*q*q
        pt.co.y-=.059*q*q+.167*max(0.,-pt.co.y-1.1)*q
    def phase(f):
        return (f-156.)*tau/43.+.37*sin((f-156.)*.072)+pi*.5
    keys(flex,'value',[(f,.905*cos(phase(f)-.33+h*.061)) for f in range(69,231,3)])
def knit(pivot,scar,dermis,tendons,pale):
    h=1 if pivot.location.x>0 else -1
    rng=random.Random(46304+h)
    pieces=sorted(group('Patagium   ·   tattered',pivot.children),key=lambda o:abs(o.data.vertices[0].co.x))
    assert len(pieces)==7
    old=group('Living ember',pivot.children)
    assert len(old)==1
    web=wear(pieces[0].active_material)
    # Sample the original panel in the spread pose. At a joint the
    # original independent borders must become one shared vertex row.
    original=[]
    for o in pieces:
        array=np.array([v.co[:] for v in o.data.shape_keys.key_blocks[0].data])
        original.append(array.reshape(16,37,3))
    for i in range(6):
        u=original[i];v=original[i+1]
        m=.5*(u[:,-1]+v[:,0])
        for side,jump,step in ((u,m-u[:,-1],-1),(v,m-v[:,0],1)):
            for j in range(9):
                side[:,j if step>0 else -j-1]+=jump*ease(1.-j/9.)
    # The leading edge passes through the moving knuckles, including the
    # last two thin phalanges where the outline is against the lightning.
    ctrl=[tuple(r[0,0]) for r in original]+[tuple(original[-1][0,-1])]
    anterior=np.asarray(smooth(ctrl,36))
    for i,p in enumerate(original):
        gap=anterior[36*i:36*i+37]-p[0]
        for j in range(9):
            p[j]+=gap*ease(1.-j/9.)
    coarse=np.concatenate([u[:,:36,:] for u in original]+[original[-1][:,36:,:]],axis=1)
    assert coarse.shape==(16,253,3)
    # Sweep the very last web into a single point. The two coincident
    # edges of the earlier fan could turn inside out in side projection.
    for col in range(217,253):
        q=(col-216.)/36.
        for j in range(1,16):
            v=j/15.
            root=coarse[0,col]
            off=(coarse[j,216]-coarse[0,216])*(1.-q)**1.29
            target=root+off+np.array((h*.074*sin(pi*q)*v,-.141*sin(pi*q)*v,.064*sin(pi*q)*v))
            w=ease(q/.41)
            coarse[j,col]=coarse[j,col]*(1.-w)+target*w
    coarse[1:,-1]=coarse[0,-1]+np.array([(-h*.007,-.008,.0)])*np.linspace(.067,1.,15)[:,None]
    def at(u,v):
        q=clamp(u,0.,7.)*36
        f=clamp(v)*15
        a=min(int(f),14);b=min(int(q),251)
        w=q-b;t=f-a
        lo=coarse[a,b]*(1.-w)+coarse[a,b+1]*w
        hi=coarse[a+1,b]*(1.-w)+coarse[a+1,b+1]*w
        point=V(lo*(1.-t)+hi*t)
        span=min(u,7.-u)
        point.z+=.0094*sin(v*pi)*min(1.,span)*sin(13.18*u+v*5.)*sin(pi*u)**2
        return point
    # Retain a few irregular holes in the last third of the fabric. There
    # are no complete straight gaps separating two animated fingers.
    holes=[(1.743,.882,.079,.049),(1.585,.812,.031,.024),(2.318,.742,.058,.036),
           (2.451,.813,.025,.021),(4.76,.818,.044,.047),(5.45,.776,.058,.034)]
    if h<0:holes=[(x+.033,y+.015,a*.72,b*.64) for x,y,a,b in holes[1:]]
    def void(u,v):
        if v<.671:return False
        return any(((u-x+.024*sin((v-y)*61.))/rx)**2+((v-y)/ry)**2<.92+.254*sin(u*91.) for x,y,rx,ry in holes)
    cols=505;rows=39
    vs=[at(i/72.,j/38.) for j in range(rows) for i in range(cols)]
    fs=[];lost=0
    for j in range(rows-1):
        for i in range(cols-1):
            if void((i+.5)/72.,(j+.5)/38.):
                lost+=1;continue
            a=j*cols+i
            q=(a,a+1,a+cols+1,a+cols)
            fs.append(q if h<0 else q[::-1])
    for o in pieces+group('Digit',pivot.children)+group('Veins',pivot.children)+group('Thumb hook',pivot.children)+old:retire(o)
    sail=geo(TAG+'one continuous sail',vs,fs,web,pivot)
    sail['panels']=7;sail['small tears']=lost
    bend(sail,h)
    sinew=[];vessels=[];scars=[];flakes=[]
    for i in range(7):
        rib=[(*at(i,t),.0053+.0488*(1.-t)**1.842) for t in np.linspace(0.,1.,27)]
        bend(tube(TAG+'phalange '+str(i),rib,dermis,pivot,n=11,d=0),h)
        for s in (-1.,1.):
            if not 0<i+s*.1<7:continue
            q=[(*at(i+s*(.054+.023*sin(2.1*v+i))*v,v),.23+.72*(1.-v**2)) for v in np.linspace(.02,.973,29)]
            sinew.append(q)
        for r in range(11):
            dest=(r+rng.uniform(.01,.97))/11
            start=rng.uniform(.03,.28)
            stop=rng.uniform(.561,.934)
            controls=[]
            for t in np.linspace(0.,1.,31):
                u=dest*(.24+.76*t)+.016*sin(17.*t+3.32*dest)+.006*cos(t*70.)
                v=mix(start,stop,t)
                if void(i+u,v):break
                p=at(i+u,v)
                controls.append((*p,.12+.91*(1.-t)**.627))
            if len(controls)>3:vessels.append(controls)
            for begin in (7,15,20):
                if len(controls)<=begin+7 or rng.random()<.418:continue
                small=[]
                for t in np.linspace(0,1,14):
                    u=dest*(.24+.76*(begin/30.+.115*t))-.072*t
                    p=at(i+u,mix(start,stop,begin/30.+.121*t))
                    small.append((*p,.013+.46*(1.-t)))
                vessels.append(small)
        if not 0<i<6:continue
        for j in range(4):
            x=.056+j*.241+rng.uniform(-.044,.07)
            if rng.random()<.16:continue
            width=rng.uniform(.082,.204)
            edge=[];dark=[]
            for t in np.linspace(0.,1.,17):
                p=at(i+x+t*width,1.)
                b=sin(pi*t)**.412
                edge.append((*p,.021+b*rng.uniform(.354,1.49)))
                dark.append((*at(i+x+t*width,.993),.031+b*1.19))
            scars.append(edge)
            sinew.append(dark)
            for t in (3,8,14):
                if rng.random()<.491:continue
                p=V(edge[t][:3]);dx=rng.uniform(-.057,.061);dz=rng.uniform(-.031,.046)
                flakes.append([(*p,.86),(*(p+V((dx*.5,-.077,dz*.3))),.58),(*(p+V((dx,-.188,dz))),.049)])
    for nm,rows,rad,mat0 in [('sheath',sinew,.0124,dermis),('iron veins',vessels,.0059,tendons),
            ('scorched silk',scars,.0123,scar),('embers',flakes,.0092,scar)]:
        obj=chain(TAG+nm,rows,rad,mat0,pivot,1)
        bend(obj,h)
    bend(tube(TAG+'wrist lining',[(*at(u,0.),.004+.0097*(7.-u))for u in np.linspace(0.,7.,91)],pale,pivot,n=10,d=0),h)
    for o in group('Wing · extensor',pivot.children):o.active_material=dermis
    edge=[(*at(u,0.),mix(.046,.013,ease((u-5.3)/1.7))) for u in np.linspace(5.34,7.,29)]
    tip=at(7.,.0)
    edge+= [(*(tip+V((h*.062,-.119,.004))),.009),(*(tip+V((h*.081,-.213,-.006))),.001)]
    bend(tube(TAG+'arched wingtip',edge,pale,pivot,n=10,d=2),h)
    # The thumb emerges from the leading edge as a continuous soft collar.
    for u in (2.,4.):
        base=at(u,.0)
        bend(tube(TAG+'sheathed thumb',[
             (*(base+V((0,-.053,-.053))),.092),(*base,.086),
             (*(base+V((h*.009,.139,.129))),.058),
             (*(base+V((h*.039,.236,.188))),.032),
             (*(base+V((h*.057,.337,.192))),.0036)],pale,pivot,n=12),h)
    print('Sail',h,len(vs),len(fs),lost,'fenestrae faces',len(vessels),'vessels',flush=True)
def plates(parent,geometry,n,rings,count,a,b,mats,seed,weight=1.):
    """Overlapping individual scutes following the existing curved ring cage."""
    rng=random.Random(seed)
    surface0=np.array([v.co[:] for v in geometry.data.vertices]).reshape(-1,n,3)
    assert len(surface0)>=3
    spine=surface0.mean(1)
    def pt(t,phi):
        q=clamp(t)*(len(spine)-1)
        u=(phi%tau)*n/tau
        i=min(len(spine)-2,int(q));j=min(n-1,int(u))
        p=(1.+i-q)*surface0[i]+(q-i)*surface0[i+1]
        pos=V(p[j]*(j+1-u)+p[(j+1)%n]*(u-j))
        center=V(spine[i]).lerp(V(spine[i+1]),q-i)
        return pos,pos-center
    sections=[([],[]) for m in mats]
    for row,t in enumerate(np.linspace(a,b,rings)):
        for j in range(count):
            offset=.14*sin(row*.723+j*.61)
            phi=tau*(j+.5*(row%2)+offset+rng.uniform(-.137,.137))/count
            t0=t+rng.uniform(-.14,.14)*(b-a)/rings
            point,v=pt(t0,phi);r=v.length
            rise=min(.0141,r*.076)*weight*rng.uniform(.71,1.16)
            band=rng.uniform(.48,.624)*tau/count
            size=(b-a)*rng.uniform(1.22,1.681)/rings
            verts,faces=sections[rng.choices(range(len(mats)),[.51,.38,.11])[0]]
            base=len(verts)
            for i,f in enumerate([.0,.23,.56,.83,1.]):
                for k,x in enumerate([-1.,-.69,-.13,.21,.715,1.]):
                    y=f-(1.-abs(x))*.22*f**4.
                    phi0=phi+x*band*(.1+sin(pi*(f*.81+.1))**.68)
                    tick=t0+size*(y-.43)+size*.39*abs(x)**2*(1.-f)**1.6
                    p,v=pt(tick,phi0)
                    bulge=(.64+.36*(1.-abs(x)))*sin(f*pi)**.712-.14-.42*abs(x)**3
                    p+=v.normalized()*rise*bulge
                    verts.append(tuple(p))
                    if k and i:
                        g=base+6*i+k
                        faces.append((g-7,g-6,g,g-1))
    out=[]
    for i,((v,faces),ma) in enumerate(zip(sections,mats)):
        if not faces:continue
        m=seen(geo(TAG+'mantle scales '+str(i),v,faces,ma,parent))
        if m.data.polygons[0].normal.dot(m.data.polygons[0].center-V(spine[len(spine)//2]))<0:
            m.data.flip_normals()
        out.append(m)
    return out
def skeleton(root,dermis,black,bone,rust):
    rng=random.Random(4471)
    dark=surface(TAG+'eyelid','2f1312',.39,.257,.193,pattern=(108,'5e2523'),bump=(96,.173,.0074))
    amber=lightmat(TAG+'fire within','ffad42',4.08)
    gray=surface(TAG+'inset','0b1015',.31,.289,.33)
    throat=get('Thorax',root.children)
    throat.active_material=dermis
    brow=get('Lintel',root.children)
    brow.active_material=dermis
    parts=[]
    parts+=plates(root,throat,27,68,32,.034,.918,[dermis,black,rust],141,1.21)
    parts+=plates(root,brow,21,16,18,.09,.918,[dermis,black,rust],171,1.2)
    for leg in group('Bent tarsus',root.children):
        parts+=plates(root,leg,15,22,12,.07,.935,[dermis,black,rust],400+len(parts),1.28)
    for old in group('Watchful eye',root.children):retire(old)
    jaw=get('Jaw',root.children)
    jaw.active_material=black
    tongue=seen(tube(TAG+'palate',[(.001,1.513,.192,.106,.052),(-.012,1.681,.203,.079,.041),
                     (-.002,1.806,.172,.054,.022),(.013,1.93,.171,.005,.002)],dark,root,n=14,axis=(1,0,0)))
    hinge=anchor(TAG+'jaw hinge',root,(.0,1.445,.229))
    for o in (jaw,tongue):o.parent=hinge;o.location=-hinge.location
    beats=[(59,-.03),(87,.017),(103,-.093),(120,.034),(137,.127),(144,-.073),(156,-.242),
           (165,-.18),(176,.024),(188,.013),(202,-.092),(218,.054)]
    keys(hinge,'rotation_euler',[(f,(q,0.,0.)) for f,q in beats])
    # Bands along the ventral silhouette catch a moving, cold edge light.
    for j in range(12):
        u=j/11
        y=.342+1.023*u
        center=V((-.03+.076*ease(u),y,.024+.269*ease(u*1.35)))
        r=.289-.166*u
        rows=[]
        for t in np.linspace(0.,1.,5):
            line0=[]
            for phi in np.linspace(-1.02,1.02,15):
                radius=r*(.936+.112*sin(pi*t))+.042*(1.-u)
                p=center+V((radius*sin(phi),(.1*t-.141*abs(sin(phi)))*(1.-.123*u),
                          -radius*cos(phi)+.034*t))
                line0.append(p)
            rows.append(line0)
        seen(grid(TAG+'gular shield',rows,rust if j%5==1 else black,root))
    # Side scales extend into a cheek horn. The lower row moves with the jaw.
    for h in (-1,1):
        def hk(v):return (h*v[0],v[1],v[2],*v[3:])
        for i in range(2):
            seen(tube(TAG+'suborbital sweep',[hk(q) for q in [
             (.116,1.683,.361-.052*i,.044),(.165,1.484,.309-.071*i,.071),
             (.228+.023*i,1.293,.246-.109*i,.046),(.292+.035*i,1.125,.193-.135*i,.006)]],
             dermis,root,n=13,flutes=.081))
        for i in range(8):
            u=i/7
            y=1.633+u*.29
            x=.107-.061*u
            z=.237-.019*u
            rn=.0187-.008*u
            mag=.069-.034*u+.034*float(i==5)
            seen(tube(TAG+'ivory teeth',[hk(q) for q in [(x,y,z+.031,rn),(x,y+.019,z,.89*rn),
              (x+.002,y+.022,z-mag*.52,.613*rn),(x-.004,y+.012,z-mag,.0013)]],bone,root,n=11))
            if i<6:
                low=seen(tube(TAG+'lower teeth',[hk(q) for q in [(x,y,.14,rn),(x,y+.014,.172,rn*.64),
                   (x+.005,y+.007,.184+.014*float(i==4),.0014)]],bone,hinge,n=8))
                low.location=-hinge.location
        seen(ball(TAG+'orbital muscle',hk((.157,1.616,.357)),(.037,.062,.041),black,root,n=24))
        seen(ball(TAG+'amber iris',hk((.184,1.62,.36)),(.018,.043,.021),amber,root,n=24))
        seen(ball(TAG+'vertical iris',hk((.201,1.628,.363)),(.004,.0041,.0181),gray,root,n=18))
        seen(ball(TAG+'catchlight',hk((.201,1.64,.371)),(.0037,.0054,.003),amber,root,n=14))
        seen(ball(TAG+'nostril',hk((.061,1.901,.322)),(.027,.044,.021),gray,root,(.29,0.,-.1*h),n=22))
        for s in (-1,1):
            points=[hk((.191-.016*(t-.5)**2,1.563+.113*t,.357+.028*s*sin(pi*t)**.7-.015*t+.008,
                    .004+.009*(sin(pi*t)**.65))) for t in np.linspace(0.,1.,14)]
            seen(tube(TAG+'almond',points,dark,root,n=9,d=1))
        for j in range(6):
            u=j/5.
            seen(tube(TAG+'layered ruff',[hk(v) for v in [
             (.143,1.242-.177*j,.299-.192*u,.053),(.179+.068*u,1.12-.174*j,.312-.193*u,.059),
             (.254+.094*u,.883-.168*j,.366-.253*u,.026),(.303+.112*u,.798-.18*j,.423-.244*u,.0047)]],
             dermis if j%2 else black,root,n=10,flutes=.091))
        for i in range(5):
            u=i/4
            seen(tube(TAG+'tibial spur',[hk(q) for q in [
                  (.286+.045*u,-.661-.223*u,-.357-.097*u,.047),(.343+.025*u,-.771-.218*u,-.367-.122*u,.028),
                  (.39+.048*u,-.934-.241*u,-.328-.169*u,.0016)]],black,root,n=11,d=3))
        for i in range(9):
            u=i/8
            t=1.114-2.24*u
            arch=.437-.409*u+.055*sin(t*1.9)
            seen(tube(TAG+'dorsal quill',[hk(q) for q in [
                (.04,t,arch-.133,.043),(.066,t-.134,arch+.014,.033),
                (.074+.045*sin(t*8.4),t-.318,arch+.139+.086*rng.random(),.015),(.11,t-.415,arch+.176,.0015)]],
                black,root,n=10,d=3))
    for o in group('Brow horn',root.children):
        o.active_material=black
        plates(root,o,12,11,9,.031,.72,[black,dermis,rust],510+len(parts),.997)
    for j,o in enumerate(group('Caudal joint',root.children_recursive)):
        main=get('Caudal taper',o.children)
        main.active_material=dermis
        if j<3:plates(o,main,12,9,12,.063,.921,[dermis,black,rust],1771+j,1.131)
        r=(.12,.082,.056,.035,.014)[j]
        for i in range(4):
            y=-i*.13
            seen(tube(TAG+'caudal keel',[(0,y,r*.58,r*.29),(0,y-.092,r*1.18,r*.257),
                      (.003,y-.226,r*(2.+.3*sin(i*4.)),.0018)],black,o,n=9,d=3))
        if j==4:
            for h in (-1,1):
                seen(tube(TAG+'tail barb',[(0,-.22,.0,.015),(.066*h,-.397,.03,.027),
                    (.159*h,-.47,.068,.01),(.216*h,-.462,.074,.00047)],black,o,n=9,d=5))
    print('ornament',sum(len(o.data.polygons)for o in parts),'scale facets',flush=True)
def gauze(S,root):
    # The same flash that skims the canopy catches the much farther
    # creature. A warmer, fainter source is motivated by the burning edge.
    receivers=lightset('Strix. The fleeing wyvern',root.children_recursive)
    for i,(loc,area,width,tint,w) in enumerate([
        ((2.29,.426,4.337),2.87,.562,'b4deff',68.),
        ((-1.319,2.382,2.884),3.921,.828,'e1edff',132.),
        ((.911,-2.066,.561),2.683,.356,'ff823c',22.85),
        ((2.982,1.057,-1.281),2.74,1.327,'809fc5',26.98)]):
        l=seen(light(TAG+'wound in the clouds',loc,(0.,0.,.0),0.,tint,area,root,width=width))
        l.light_linking.receiver_collection=receivers
        l.data.volume_factor=0.;l.data.use_custom_distance=True;l.data.cutoff_distance=9.
        l.visible_glossy=True;l.visible_transmission=False
        levels=[(1,0.),(52,.0),(65,.327),(73,.71),(97,.593),(116,.39),(128,.62),(141,.589),(149,.691),
             (152,.815),(154,2.31),(156,3.92),(158,1.067),(162,.773),(164,1.31),(169,.649),(188,.591),(209,.753),(217,.0)]
        if i==2:levels=[(1,0.),(56,.0),(69,.93),(88,.533),(106,.93),(117,1.103),
                        (128,.382),(139,.93),(156,.62),(175,.326),(191,.827),(215,.56),(217,0.)]
        keys(l.data,'energy',[(f,r*w)for f,r in levels])
def stage(s):
    active('43   QUARRY    |    Moulting')
    s.frame_set(156)
    root=get('Last wyvern')
    assert not group(TAG,root.children_recursive)
    dermis=surface(TAG+'lacquered scales','17121a',.326,.341,.297,pattern=(13.,'533530',.861),bump=(113,.35,.0032))
    black=surface(TAG+'ox horn','0d1116',.284,.389,.186,pattern=(27.,'362f2e',.761),bump=(101,.341,.0053))
    bone=surface(TAG+'bone','8c6754',.121,.461,.185,pattern=(46.,'ebc495',.295))
    rust=surface(TAG+'copper','291115',.37,.361,.17,pattern=(16.,'744535',.518),bump=(166,.318,.0041))
    twine=surface(TAG+'thin filament','320f09',.171,.351,.112,pattern=(47.,'6e3733',.619))
    scar=hot_edge()
    for pivot in group('Wyvern   |   shoulder',root.children):
        knit(pivot,scar,dermis,twine,black)
    skeleton(root,dermis,black,bone,rust)
    gauze(s,root)
    s['Last wyvern']='Strix   /   branching veins, two integrated sails and jaw hinge'
    s.frame_set(1002)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',default='Nocturne_Mirror.blend')
    ap.add_argument('--write',required=True)
    ap.add_argument('--dub',action='store_true',help='Attach the picture-synchronized final mix')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    src=(ROOT/args.source).resolve();dst=(ROOT/args.write).resolve()
    if src.parent!=ROOT or dst.parent!=ROOT or dst.suffix!='.blend' or dst.exists():raise FileExistsError(dst)
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    stage(scene)
    if args.dub:
        track=ROOT/'sound'/'Nocturne.wav'
        assert track.is_file()
        seq=scene.sequence_editor
        original=list(seq.strips)
        assert len(original)==1 and original[0].type=='SOUND'
        prior=original[0].sound
        seq.strips.remove(original[0])
        if prior.users==0:bpy.data.sounds.remove(prior)
        clip=seq.strips.new_sound('NOCTURNE   /   Printmaster',str(track),channel=1,frame_start=1)
        clip.sound.pack()
        clip.sound.filepath='//sound/Nocturne.wav'
        assert clip.duration==1056 and clip.sound.packed_file.size==track.stat().st_size
        scene['Print mix']='Nocturne.wav'
        scene.name='NOCTURNE   /   Picture'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
    print('SAVED',dst.name,dst.stat().st_size,flush=True)
