"""The three close angles on the observer. Add a surface-bound groom, a second wet edge
and scleral detail. The three intervals are set in BANDS.
The expression, line of sight, lighting cue, focal plane and shutter timing
are inherited from Nocturne_Reel.blend. Run on an unmodified copy.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from raccord import *
from passage import lightset
from mathutils.bvhtree import BVHTree
BANDS=((217,300),(541,604),(821,852))
PREFIX='Limen   /   '
def only(o):
    for field in ('hide_render','hide_viewport'):
        key(o,field,1,True)
        for start,end in BANDS:
            key(o,field,start,False)
            key(o,field,end+1,True)
    return o
def suspend(o):
    for field in ('hide_render','hide_viewport'):
        for start,end in BANDS:
            before=[]
            for f in (start-1,end+1):
                bpy.context.scene.frame_set(f)
                before.append(getattr(o,field))
            for f,v in ((start-1,before[0]),(start,True),(end,True),(end+1,before[1])):key(o,field,f,v)
    bpy.context.scene.frame_set(835)
def window(o,field,inside):
    initial=getattr(o,field)
    if hasattr(initial,"copy"):initial=initial.copy()
    for start,end in BANDS:
        keys(o,field,[(start-2,initial),(start-1,initial),(start,inside),(end,inside),(end+1,initial),(end+2,initial)])
def softness(o):
    if o is None:return None
    for sp in o.data.splines:sp.use_smooth=True
    o.visible_shadow=False
    return only(o)
def surface_mesh(o):
    dg=bpy.context.evaluated_depsgraph_get()
    ev=o.evaluated_get(dg)
    v=ev.data
    x=np.empty((len(v.vertices),3),'f')
    v.vertices.foreach_get('co',x.ravel())
    return x,ev
def barycentric(origin,tris):
    # Recompute the material-point coordinates using double-precision
    # products. The brow and the tear lines contain very small triangles.
    p1,p2,p3=np.array(tris,dtype='d')
    a=p2-p1;b=p3-p1;c=np.array(origin,dtype='d')-p1
    d=a@a;e=a@b;f=b@b;g=c@a;j=c@b
    det=d*f-e*e
    u=(g*f-e*j)/det;v=(d*j-g*e)/det
    assert -.005<=min(u,v,1.-u-v) and max(u,v,1.-u-v)<1.005,(u,v)
    return (1.-u-v,u,v)
def knit(S,socket,epidermis):
    # The identical Catmull-Clark topology is sampled in local space at
    # each frame. Roots and tips inherit the barycentric coordinates
    # of their own patches. There is no flat strip under the groom.
    S.frame_set(835)
    co,ev=surface_mesh(epidermis)
    mesh=ev.data
    mesh.calc_loop_triangles()
    table=[tuple(t.vertices) for t in mesh.loop_triangles]
    tree=BVHTree.FromPolygons(co,table,all_triangles=True)
    verts=[V(v) for v in co]
    # A relaxed brow skin and an elevating upper lid share a narrow
    # patch on the rig. Project the groom after each expression so a
    # closing eyelid cannot pull the medial eyebrow into the socket.
    expression=epidermis.data.shape_keys.key_blocks
    neutral=expression['Surprise · brow'].value
    # Short downy hairs at the margins and the nose bridge, longer
    # terminal hairs in the broad center. There is a gap over one scar.
    guide=[(.015,.01494,.00117),(.021,.01586,.00295),(.029,.01724,.00313),(.04,.01912,.00246),
           (.051,.02043,.00226),(.066,.02165,.00214),(.077,.02156,.00207),(.088,.01968,.00184),
           (.096,.01772,.00131),(.103,.01409,.00076)]
    u0,z0,width=zip(*guide)
    def attach(x,z):
        pos,n,tri,d=tree.ray_cast((x,.169,z),(0,-1,0),.226)
        if pos is None:return None
        if n.y<0.:n=-n
        ids=table[tri]
        w=barycentric(pos,[verts[i] for i in ids])
        return pos,n,ids,w
    rng=random.Random(417593)
    original=group('Performance  /  eyebrow',socket.children)
    assert len(original)==2
    for guide0 in original:
        suspend(guide0)
        for o in group('Acting  /  brow filaments',guide0.children):suspend(o)
        if (541,604) in BANDS:
            for o in group('Sweat  /  tertiary brow',guide0.children):
                for field in ('hide_render','hide_viewport'):
                    key(o,field,541,True);key(o,field,604,True)
    colors=[('180f0d','422818',.521),('281911','623a20',.509),('3f291d','915938',.471),('57392a','a57145',.579)]
    mats=[surface(PREFIX+'brow '+str(j),k,.019,r,.045,pattern=(418,t),sheen=.153) for j,(k,t,r) in enumerate(colors)]
    groups=[[] for _ in mats];skin_weights=[[] for _ in mats]
    um=np.array(u0)
    zl=np.array(z0)
    wd=np.array(width)
    def strand(h,root_x,z,side,kind,length,arc,quality,wild):
        # Growth at the head points up, then lends itself to the current of
        # the arch. At the temple, the follicles lie almost flat.
        gap=ease((root_x-.016)/.024)
        fall=ease((root_x-.048)/.038)
        slope=.98*(1.-gap)-.34*fall+.244*(1.-side)-.21*side
        slope+=.114*sin(476.*root_x+h*3.6)+.08*sin(1581.*root_x)+rng.gauss(0,.142 if not wild else .381)
        slope=clamp(slope,-1.36,1.63)
        tipturn=rng.uniform(.18,.47)
        dx=cos(slope);dz=sin(slope)
        y1=rng.uniform(.00014,.00071)*(.71 if wild else 1.)
        thinning=1.-.34*fall
        twirl=rng.uniform(-.00041,.00036)
        row=[];indices=[]
        for t in (.0,.105,.251,.416,.604,.759,.904,1.):
            x=root_x+length*t*(dx+.087*t)+twirl*t*t
            if x>.1055:return
            xx=h*x
            zz=z+length*t*(dz-tipturn*t+.052*sin(5.12*t+arc))
            result=attach(xx,zz)
            if result is None:return
            pos,n,ids,w=result
            lift=y1*sin(t*2.51)+(.00014+.00021*quality)*t-.000079*exp(-12*t)
            d=pos+n*lift
            r=quality*thinning*(.033+.99*(1.-t**1.44)**.76)*(.918+.082*sin(3.7*t))
            row.append((*d,r))
            indices.append((ids,tuple(w),lift))
        groups[kind].append(row)
        skin_weights[kind].extend(indices)
    for h in (-1.,1.):
        for i in range(503):
            x=rng.uniform(.0155,.1)
            sid=clamp(rng.gauss(0,.914),-2.29,2.18)
            z=float(np.interp(x,um,zl)+sid*np.interp(x,um,wd)*1.16)+.000265*sin(x*214+h*1.46)
            arc=rng.random()*tau
            rate=.61+.388*sin(pi*(x-.015)/.089)
            tag=.55+.45*ease((x-.015)/.009)
            if rng.random()>rate*tag:continue
            if h>0 and .0638<x+.37*(z-.02)<.0659 and rng.random()<.671:continue
            for j in range(rng.choice([2,3,3,4])):
                q=x+rng.uniform(-.000711,.000703)
                w=z+rng.uniform(-.000587,.000626)
                kind=rng.choices([0,1,2,3],[.374,.415,.172,.039])[0]
                length=rng.uniform(.0047,.01082)*rate*(1.-.178*min(1.,abs(sid)))
                quality=rng.uniform(.621,1.418)*(1.-.166*abs(sid))*tag
                strand(h,q,w,sid*.69,kind,length,arc,quality,False)
        for i in range(281):
            x=rng.uniform(.017,.098)
            sid=rng.choice([-1,1])*rng.uniform(.7,2.35)
            z=float(np.interp(x,um,zl)+sid*np.interp(x,um,wd)*1.16)
            strand(h,x,z,sid*.54,rng.choice([1,2,2,3]),rng.uniform(.0014,.0046),rng.random()*tau,rng.uniform(.26,.727),True)
    prepared=[]
    for i,(rows,reg,ma) in enumerate(zip(groups,skin_weights,mats)):
        o=only(chain(PREFIX+'anchored filaments '+str(i),rows,.000056,ma,socket,1))
        # The roots sit under the epidermis and tips taper below a
        # pixel. The ring topology stays consistent at both ends.
        o.data.use_fill_caps=False
        for sp in o.data.splines:sp.use_smooth=True
        ix=np.array([v[0] for v in reg],'i')
        w=np.array([v[1] for v in reg],'f')
        lifts=np.array([v[2] for v in reg],'f')
        assert np.allclose(w.sum(1),1.,atol=2e-5)
        basis=np.einsum('ijk,ij->ik',co[ix],w)
        o.shape_key_add(name='Brow rest')
        prepared.append((o,basis,lifts))
        o['skin attachment']='Anchor on the subdivided face. Secondary brow constraint followed by a fresh projection on each deformed pose.'
        print('groom',o.name,len(rows),len(reg),flush=True)
    for f in [k for a,b in BANDS for k in range(a-1,b+2)]:
        if f==835:continue
        S.frame_set(f)
        samples,ev=surface_mesh(epidermis)
        assert samples.shape==co.shape
        tree=BVHTree.FromPolygons(samples,table,all_triangles=True)
        wrinkle=expression['Surprise · brow'].value-neutral
        closing=expression['Lids · compression'].value
        if f%24==0:print('project',f,flush=True)
        for o,basis,lifts in prepared:
            sk=o.shape_key_add(name='Fascia %04d'%f,from_mix=False)
            a=basis.copy()
            d=np.abs(a[:,0])
            pinch=np.exp(-((d-.036)/.031)**2)
            a[:,0]-=.000728*closing*pinch*np.sign(a[:,0])
            a[:,2]+=(.00376+.00077*pinch)*wrinkle-.000781*closing*pinch
            for j,((x,_,z),lift) in enumerate(zip(a,lifts)):
                p,n,tri,dist=tree.ray_cast((float(x),.169,float(z)),(0.,-1.,0.),.226)
                if not p:raise ValueError((f,j,x,z))
                if n.y<0.:n=-n
                a[j]=p+n*float(lift)
            assert len(sk.data)==len(a)
            sk.data.foreach_set('co',a.ravel())
            key(sk,'value',f-1,0.)
            key(sk,'value',f,1.)
            key(sk,'value',f+1,0.)
    for o,basis,lifts in prepared:
        for c in curves(o.data.shape_keys):
            for point in c.keyframe_points:point.interpolation='LINEAR'
    S.frame_set(835)
def threads(S,socket):
    S.frame_set(835)
    rng=random.Random(4218432)
    pink=surface(PREFIX+'flush','be7265',0.,.391,.013,sss=.054)
    m=pink.node_tree
    bs=m.nodes.get('Principled BSDF')
    setin(bs,'Subsurface Scale',.00041)
    setin(bs,'Alpha',.419)
    setin(bs,'Specular IOR Level',.073)
    for ob in group('Performance  /  Iris',socket.children_recursive):
        h=1 if ob.parent.location.x>0 else -1
        tree=BVHTree.FromObject(ob,bpy.context.evaluated_depsgraph_get())
        def surface_at(x,z):
            pos,n,_,_=tree.ray_cast((x,.057,z),(0,-1,0),.049)
            if pos is None:return None
            if n.y<0.:n=-n
            return pos+n*.000011
        lines=[]
        def vessel(x,z,a,r,run,order):
            segs=21 if order==0 else 13
            phase=rng.uniform(0,tau);speed=rng.uniform(2.7,4.32)
            row=[];buds=[]
            for j in range(segs+1):
                t=j/segs
                if (x-h*.0014)**2+(z+.00042)**2<.01062**2:break
                p=surface_at(x,z)
                if not p:break
                u=.042+(1-t**1.244)*(.915+.139*sin(phase+5*t))
                row.append((*p,r*u))
                phi=a+.253*sin(phase+t*tau*speed)+.144*sin(t*tau*1.6+phase)+rng.uniform(-.18,.18)
                if j in (6,11,16) and order<2 and rng.random()<(0.871 if order==0 else .346):
                    buds.append((x,z,a+rng.choice([-1,1])*rng.uniform(.46,.97),r*.59,run*rng.uniform(.35,.581),order+1))
                x+=cos(phi)*run/segs
                z+=sin(phi)*run/segs
            if len(row)>3:lines.append(row)
            for b in buds:vessel(*b)
        for ang in [rng.uniform(-.68,.52)+i for i in (0.,pi) for _ in range(14)]+[rng.uniform(3.62,5.99) for i in range(6)]:
            r=rng.uniform(.0182,.023)
            vessel(.0014*h+cos(ang)*r,sin(ang)*r-.00017,ang+pi+rng.uniform(-.32,.36),rng.uniform(.62,1.3),rng.uniform(.0049,.0111),0)
        out=softness(chain(PREFIX+'surface capillaries',lines,.000062,pink,ob,1))
        out.visible_diffuse=False;out.visible_glossy=False
        print('vessels',len(lines),flush=True)
def moisture(S,socket):
    S.frame_set(835)
    rng=random.Random(321755)
    for o in group('Acting  /  tapered lashes',socket.children):
        window(o.data,'bevel_depth',o.data.bevel_depth*(.717 if o.data.shape_keys else .637))
    for o in group('Acting  /  wet margin',socket.children):
        window(o.data,'bevel_depth',o.data.bevel_depth*(.767 if o.data.shape_keys else .341))
    for o in group('Tear   /   pool',socket.children):
        window(o.data,'bevel_depth',o.data.bevel_depth*.701)
    for o in group('Tear   /   caruncle',socket.children):
        # The inner corner of the eye is a low pliant fold.
        base=o.shape_key_add(name='Rest')
        gentle=o.shape_key_add(name='Compression',from_mix=False)
        for j,p in enumerate(gentle.data):
            t=(j%41)/40
            q=(j//41)/8
            w=sin(t*pi)**1.37
            p.co.z-=.00071*w*(.411+.589*q)
            p.co.y-=.000115*w
        for a,b in BANDS[:-1]:
            keys(gentle,'value',[(a-1,0.),(a,.881),(b,.881),(b+1,0.)])
        keys(gentle,'value',[(820,0.),(821,.94),(837,.86),(842,.94),(845,1.),(852,1.),(853,0.)])
    for o in group('Tear   /   corner film',socket.children)+group('Tear   /   interrupted capillary',socket.children):
        initial=o.location.copy()
        window(o,'location',initial+V((0,-.000115,-.000492)))
    layer=glass(PREFIX+'pool over lid','fffaf9',.783,.047,.192)
    glints=[]
    for o in group('Tear   /   pool',socket.children):
        pts=[pt.co.xyz.copy() for pt in o.data.splines[0].points]
        def bottom(v):
            y=clamp(v)*(len(pts)-1);i=min(len(pts)-2,int(y))
            return pts[i].lerp(pts[i+1],y-i)
        lines=[]
        for j in range(59):
            a=rng.uniform(.124,.884)
            d=rng.uniform(.0051,.064)*(.351 if j>24 else 1.)
            b=rng.uniform(-.000141,.00018);height=rng.uniform(.206,.81)
            c=rng.uniform(.00013,.000308)
            row=[]
            for t in np.linspace(0.,1.,13):
                p=bottom(a+d*t)
                p.y+=c*(.54+.46*sin(t*pi))
                p.z+=b+.000091*sin(t*3.51+74.1*a)
                row.append((*p,max(.021,sin(pi*t)**.53*height)))
            lines.append(row)
        glints.append(softness(chain(PREFIX+'liquid rim',lines,.000189,layer,socket,2)))
        u=rng.uniform(.36,.57)
        bead=only(ball(PREFIX+'aqueous crease',bottom(u)+V((0.,.000082,.000115)),(.00265,.00027,.000215),layer,socket,(0.,.123,-.13),n=44))
        bead.visible_shadow=False
        glints.append(bead)
    # The slivers are reflected by wet tissues and eyes. They ride the
    # visor and move with the changing line of reflected sky.
    wet=[o for o in socket.children_recursive if o.name.startswith(('Tear   /','Limen   /   liquid','Limen   /   aqueous','Performance  /  Cornea','Acting  /  wet'))]
    linked=lightset('Limen. Water and cornea',wet)
    allskin=lightset('Limen. Soft grazing light',[o for o in socket.children_recursive if o.name.startswith(('Limen   /   anchored','Performance  /  epidermis','Tear   /','Performance  /  Iris','Acting  /  tapered'))])
    for i,(loc,wide,deep,tint,w,link) in enumerate([
        ((.071,.078,.083),.071,.0047,'a6d5fd',.0194,linked),
        ((.016,.115,-.038),.062,.0069,'ffc494',.0117,linked),
        ((.176,.078,.091),.079,.028,'b7d8f9',.061,allskin),
        ((-.011,.123,-.021),.066,.036,'ffd4ad',.0154,allskin)]):
        target=V((.038,.021,.006))
        l=only(light(PREFIX+'raking veil',loc,target,0.,tint,wide,socket,width=deep))
        l.light_linking.receiver_collection=link
        l.visible_shadow=False;l.visible_glossy=i<2;l.visible_transmission=False
        l.data.volume_factor=0.;l.data.use_custom_distance=True;l.data.cutoff_distance=.357
        l.rotation_mode='QUATERNION'
        for f,k in ((820,0.),(826,.21),(834,.47),(841,.85),(851,1.)):
            pos=V(loc)+V((k*.021,-.002*k,.017*k))
            q=(target-pos).to_track_quat('-Z','Y')@Euler((0.,0.,-.17+.479*k)).to_quaternion()
            key(l,'location',f,pos);key(l,'rotation_quaternion',f,q)
        seq=[(820,0.),(821,.389),(826,.884),(830,.727),(835,.883),(839,1.18),(842,1.1),(845,.662),(847,.124),(850,0.),(853,0.)]
        if i in (1,3):seq=[(820,0.),(821,.976),(827,.936),(835,.674),(839,.32),(843,.0),(853,0.)]
        if len(BANDS)>1:
            seq=[(216,0.),(217,.089),(243,.19),(258,.274),(276,.347),(300,.207),(301,0.),
                 (540,.0),(541,.16),(552,.271),(580,.42),(595,.481),(604,.31),(605,0.)]+seq
        keys(l.data,'energy',[(f,k*w) for f,k in seq])
def reflections(s,face,socket):
    # A broken patch of sky seen between the ribs of the canopy.
    # Shading uses a local reflection vector on each corneal mesh and
    # on the meniscus. The reflection follows head motion and eye rotation.
    s.frame_set(835)
    held=face.matrix_world.to_quaternion()
    view=s.camera.matrix_world.translation.copy()
    near=max(group('Performance  /  Cornea',socket.children_recursive),key=lambda o:o.parent.location.x)
    dg=bpy.context.evaluated_depsgraph_get()
    ob=near.evaluated_get(dg)
    def reflected(pt):
        v=min([v for v in ob.data.vertices if v.co.y>.019],key=lambda v:(v.co.x-pt[0])**2+(v.co.z-pt[1])**2)
        normal=(ob.matrix_world.to_quaternion()@v.normal).normalized()
        eye=(view-ob.matrix_world@v.co).normalized()
        return held.inverted()@(-eye+2.*eye.dot(normal)*normal).normalized()
    hue=reflected((.002,-.0063))
    sun=reflected((-.0047,.0005))
    def layer(m,segments):
        tree=m.node_tree
        out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
        old=out.inputs[0].links[0].from_socket
        cg=node(tree,'ShaderNodeNewGeometry',-2101,-401)
        re=node(tree,'ShaderNodeVectorMath',-1872,-389)
        re.operation='REFLECT';plug(tree,cg,'Incoming',re,0);plug(tree,cg,'Normal',re,1)
        for j,(angle,wid,high,power,tint,shift) in enumerate(segments):
            x=-1554;y=-804-j*951
            right=V((0.,0.,1.)).cross(angle).normalized()
            up=angle.cross(right).normalized()
            beam=node(tree,'ShaderNodeVectorMath',x,y)
            beam.operation='ADD'
            plug(tree,re,0,beam,0)
            uv=[]
            for i,b in enumerate([right,up]):
                project=node(tree,'ShaderNodeVectorMath',x+201,y-200*i)
                project.operation='DOT_PRODUCT';plug(tree,beam,0,project,0)
                scaling=node(tree,'ShaderNodeMath',x+418,y-198*i)
                scaling.operation='MULTIPLY';setin(scaling,1,1./(wid,high)[i])
                plug(tree,project,'Value',scaling,0);uv.append((project,scaling))
            d=node(tree,'ShaderNodeVectorMath',x+214,y-411)
            d.operation='DOT_PRODUCT';plug(tree,beam,0,d,0)
            comb=node(tree,'ShaderNodeCombineXYZ',x+608,y)
            plug(tree,uv[0][1],0,comb,0);plug(tree,uv[1][1],0,comb,1);plug(tree,d,'Value',comb,2)
            stretch=node(tree,'ShaderNodeVectorMath',x+818,y);stretch.operation='LENGTH';plug(tree,comb,0,stretch,0)
            edge=node(tree,'ShaderNodeMapRange',x+1034,y,From_Min=.103,From_Max=1.,To_Min=1.,To_Max=.0)
            edge.interpolation_type='SMOOTHERSTEP'
            plug(tree,stretch,'Value',edge,0)
            weight=node(tree,'ShaderNodeMath',x+1273,y)
            weight.operation='MULTIPLY';plug(tree,edge,0,weight,0)
            passage=[(819,0.),(820,0.),(821,.472),(824,.982),(827,1.18),(832,.782),(836,.988),(839,.86),(841,1.21),(843,.883),(846,.532),(849,.0),(853,.0)]
            angles=[820,821,824,826,827,831,835,839,841,843,846,849,853]
            if len(BANDS)>1:
                passage=[(216,0.),(217,.108),(238,.203),(258,.283),(291,.372),(300,.291),(301,0.),
                         (540,.0),(541,.136),(563,.362),(582,.501),(604,.438),(605,0.)]+passage
                angles=[216,236,254,270,292,301,540,557,574,593,605]+angles
            keys(weight.inputs[1],'default_value',[(f,w*power) for f,w in passage])
            for f in angles:
                s.frame_set(f)
                relative=face.matrix_world.to_quaternion()
                a=f-(260 if f<301 else 573 if f<606 else 835)
                center=(angle+right*a*.0037+up*a*.0011+right*shift).normalized()
                key(beam.inputs[1],'default_value',f,relative@center)
                for axis,(proj,_) in zip([right,up],uv):
                    key(proj.inputs[1],'default_value',f,relative@axis)
                key(d.inputs[1],'default_value',f,relative@angle)
            shine=node(tree,'ShaderNodeEmission',x+1484,y,Color=col(tint))
            plug(tree,weight,0,shine,1)
            add=node(tree,'ShaderNodeAddShader',531+209*j,255-105*j)
            tree.links.new(old,add.inputs[0]);plug(tree,shine,0,add,1)
            old=add.outputs[0]
        out.location=(673+len(segments)*205,291)
        tree.links.new(old,out.inputs[0])
    coat=near.active_material
    assert len({o.active_material.name for o in group('Performance  /  Cornea',socket.children_recursive)})==1
    layer(coat,[(hue,.513,.099,.117,'93c6ff',.094),
                (sun,.071,.014,1.96,'e9f6ff',.048),
                (sun,.014,.014,1.51,'faf4e0',.131)])
    liquid=get(PREFIX+'liquid rim',socket.children).active_material
    layer(liquid,[(V((.28,.79,.54)).normalized(),.936,.47,3.38,'ffdfb2',.0),
                  (V((-.446,.89,-.23)).normalized(),.591,.239,2.1,'aadfff',.0)])
    S=s
    S.frame_set(835)
    eyes=group('Performance  /  Iris',socket.children_recursive)
    src=eyes[0].active_material
    tree=src.node_tree
    bs=tree.nodes.get('Principled BSDF')
    old=bs.inputs[0].links[0].from_socket
    tex=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
    y=node(tree,'ShaderNodeRGBToBW',664,-1422);plug(tree,tex,0,y,0)
    scl=node(tree,'ShaderNodeMapRange',882,-1337,From_Min=.095,From_Max=.416,To_Min=.0,To_Max=.85)
    plug(tree,y,0,scl,0)
    amount=node(tree,'ShaderNodeMath',1102,-1190);amount.operation='MULTIPLY'
    plug(tree,scl,0,amount,0)
    if len(BANDS)>1:
        keys(amount.inputs[1],'default_value',[(216,0.),(217,.301),(289,.438),(300,.397),(301,0.),
           (540,.0),(541,.342),(555,.48),(581,.694),(604,.741),(605,.0)])
    keys(amount.inputs[1],'default_value',[(820,0.),(821,.89),(838,1.),(846,.51),(852,0.)])
    point=node(tree,'ShaderNodeMixRGB',1334,-936);point.blend_type='MULTIPLY'
    plug(tree,amount,0,point,0)
    tree.links.new(old,point.inputs[1]);setin(point,2,(1.13,1.62,1.98,1.))
    plug(tree,point,0,bs,'Base Color')
    s.frame_set(835)

def stage(s):
    active('42   PERFORMANCE    |    Inside the last blink')
    s.frame_set(835)
    face=get('Pilot   ·   periorbital study',get('Hunter · lead').children_recursive)
    socket=get('Inner   /   cheek and tear line',face.children_recursive)
    skin=get('Performance  /  epidermis',socket.children)
    knit(s,socket,skin)
    threads(s,socket)
    moisture(s,socket)
    reflections(s,face,socket)
    s['Groom']='Limen   /   afterimage, frames '+', '.join(str(a)+' to '+str(b) for a,b in BANDS)
    s.frame_set(1002)

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('--write',required=True)
    arg.add_argument('--blink-only',action='store_true')
    args=arg.parse_args(sys.argv[sys.argv.index('--')+1:])
    if args.blink_only:BANDS=BANDS[-1:]
    path=(ROOT/args.write).resolve()
    if path.parent!=ROOT or path.suffix!='.blend' or path.exists():raise FileExistsError(path)
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Nocturne_Reel.blend'),load_ui=False,use_scripts=False)
    stage(bpy.context.scene)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
    print('SAVED',path.name,path.stat().st_size,flush=True)
