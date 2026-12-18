"""Performance and surface detail for the two reverse angles.
Emitter coordinates are bound to the actual lid loops, so the roots travel with
the blink and the tear meniscus remains on the cheek side of the cornea.
"""
from edit import *
from finish import layer,calc,op,connect,mapped
def paint_skin(m,pores,micro,dirt,dye):
    t=m.node_tree;b=t.nodes.get('Principled BSDF')
    # A wider low-contrast cell, subcell breakup and a separate oily zone.
    large=node(t,'ShaderNodeMapRange',-711,-922,From_Min=.041,From_Max=.433,To_Min=.028,To_Max=.951)
    plug(t,pores,0,large,0)
    tex=node(t,'ShaderNodeTexCoord',-2193,-1833)
    vec=mapped(t,tex.outputs['Object'],(1.,.621,1.69),(0,0,0),-1940,-1802)
    a=node(t,'ShaderNodeTexNoise',-1647,-1630,Scale=419.,Detail=5.4,Roughness=.647,Distortion=.363)
    connect(t,vec,a,0)
    loose=node(t,'ShaderNodeTexNoise',-1633,-1996,Scale=82.4,Detail=6.4,Roughness=.626)
    connect(t,vec,loose,0)
    tint=ramp(t,-1251,-1277,[(.17,'874f4a'),(.33,'af6954'),(.57,'edbb96'),(.81,'ffddcc')])
    ctrl=op(t,calc(t,large.outputs[0],.243,.012,-678,-1183),calc(t,a.outputs[0],.793,-.029,-955,-1552),'ADD',-414,-1249)
    connect(t,ctrl,tint,0)
    p=node(t,'ShaderNodeMixRGB',-73,-1116);p.blend_type='MULTIPLY';setin(p,0,.539);plug(t,dye,0,p,1);plug(t,tint,0,p,2)
    second=ramp(t,-1090,-1876,[(.16,'723d39'),(.329,'bd7162'),(.493,'e4a77f'),(.729,'ffdccd')])
    plug(t,loose,0,second,0)
    pigment=node(t,'ShaderNodeMixRGB',248,-1103);pigment.blend_type='OVERLAY';setin(pigment,0,.239)
    plug(t,p,0,pigment,1);plug(t,second,0,pigment,2);plug(t,pigment,0,b,'Base Color')
    # Angled pores remain visible within the gloss of a damp face under the double visor.
    n=layer(t,large.outputs[0],.000216,.493,127,-1463)
    n=layer(t,micro.outputs[0],.000239,.351,423,-1489,n)
    n=layer(t,a.outputs[0],.000559,.507,663,-1488,n)
    n=layer(t,dirt.outputs[0],.000697,.294,873,-1509,n)
    connect(t,n,b,'Normal')
    rs=node(t,'ShaderNodeMapRange',568,-921,From_Min=.269,From_Max=.801,To_Min=.273,To_Max=.591)
    connect(t,ctrl,rs,0);plug(t,rs,0,b,'Roughness')
    setin(b,'Specular IOR Level',.451);setin(b,'Subsurface Weight',.132);setin(b,'Subsurface Scale',.00275)
    setin(b,'Coat Weight',.046);setin(b,'Coat Roughness',.346)
    b.location=(1376,201);t.nodes.get('Material Output').location=(1770,231)
def dress_lids(v,weights,h,p,above,expression,blinkact,lookact,brow,eyebrow_points):
    sep=random.Random(1733+h+int(above)*25212)
    brown=surface('Cilia  /  tapered','100d0c',.019,.628,.034,pattern=(232,'34221a'),sheen=.065)
    thin=surface('Cilia  /  honey','38261b',.017,.696,.014,pattern=(191,'7a4b2e'),sheen=.091)
    lower=surface('Lid  /  tear film','af715e',.003,.169,.598,sss=.048)
    lashbase=surface('Lid  /  roots','724635',.0,.489,.051,sss=.044)
    def bind(obj,wt,fac):
        obj.shape_key_add(name='Rest')
        blink=obj.shape_key_add(name='Closing')
        raised=obj.shape_key_add(name='Catch')
        assert len(wt)==len(blink.data)
        for a,b,w in zip(blink.data,raised.data,wt):
            a.co.xyz+=V((0,.00212*w,-(.01362 if above else .02297)*w*fac))
            b.co.xyz+=V((0,-.00027*w,.0037*w))
        keys(blink,'value',[(f+.207*(1-h),val) for f,val in blinkact])
        keys(raised,'value',lookact)
    def sample(ctrl):
        return np.asarray(smooth([(*v[i],float(weights[i])) for i in ctrl],11))
    top=sample([64,61,58,55,3,2,7,10,13,16])
    base=sample([72,53,50,47,44,41,36,33,30,27])
    def point(arr,t):
        j=clamp(t)*float(len(arr)-1)
        i=min(int(j),len(arr)-2)
        x,y,z,w=arr[i]+(j-i)*(arr[i+1]-arr[i])
        return V((h*x,y,z)),w
    # Root occlusion, lower tear margin and a fine upper line of moisture.
    for k,(data,mt,r,dy,dz) in enumerate([(base,lower,.000235,.00008,.00027),(top,lashbase,.000213,-.00001,-.000212),(top,lower,.000138,.00006,-.00031)]):
        line1=[];ws=[]
        for u in np.linspace(.043,.949,97):
            pt,w=point(data,u)
            line1.append((*(pt+V((0,dy,dz))),.087+.96*sin(pi*u)**.61))
            ws.append(w)
        o=line('Acting  /  wet margin',line1,r,mt,p,2)
        if k!=0:bind(o,ws,1.)
    for k,(data,count,rad,mt) in enumerate([(top,101,.000109,brown),(top,49,.000078,thin),(base,67,.000067,brown)]):
        gs=[];ws=[]
        upper=k<2
        for j in range(count):
            u=.126+.786*(j+sep.uniform(-.167,.524))/count
            pt,w=point(data,u)
            root=pt+V((0,.000174+sep.uniform(-.00052,.00051),sep.uniform(-.0004,.00033)))
            length=sep.uniform(.00273,.0074)*(.445+.635*sin(u*pi)**.81)*([1.,.805,.621][k])
            slope=sep.uniform(-.314,.24)+.843*(u-.231)+.229*sin(93*u)
            arc=sep.uniform(.31,.67);degree=sep.uniform(-.421,.037)
            row=[]
            for s in [0,.19,.43,.67,.84,1.]:
                lateral=h*(s*s*slope+.114*s*u)
                depth=.714*s-.106*s**3
                vert=(degree*s+arc*s**2.4) if upper else (-.44*s-.187*s*s)
                q=root+length*V((lateral,depth,vert))
                row.append((*q,.003+(1-s*s)*sep.uniform(.713,1.25)))
                ws.append(w*(1.+s*.21))
            gs.append(row)
        o=chain('Acting  /  tapered lashes',gs,rad,mt,p,1)
        if upper:bind(o,ws,1.)
    # Individual brow filaments seeded on the opacity-island UVs, not in screen space.
    mt=brow.active_material
    im=next(n.image for n in mt.node_tree.nodes if n.type=='TEX_IMAGE')
    data=np.empty(len(im.pixels),dtype='f');im.pixels.foreach_get(data)
    a=data.reshape(im.size[1],im.size[0],4)[:,:,3]
    tex=brow.data.uv_layers[0].data
    def pick(pt):
        u0=clamp(pt.x);v0=clamp(pt.y)
        return a[min(int(v0*im.size[1]),im.size[1]-1),min(int(u0*im.size[0]),im.size[0]-1)]
    polys=list(brow.data.polygons)
    sparse=[[],[]]
    for i in range(2327):
        poly=sep.choice(polys);loops=list(poly.loop_indices)
        if len(loops)<4:continue
        x=sep.random();y=sep.random()
        wt=((1-x)*(1-y),x*(1-y),x*y,(1-x)*y)
        q=sum((w*V(tex[j].uv) for j,w in zip(loops,wt)),V((0.,0.)))
        if pick(q)<sep.uniform(.067,1.16):continue
        start=sum((w*brow.data.vertices[j].co for w,j in zip(wt,poly.vertices)),V())
        u=clamp((abs(start.x)-.019)/.073)
        q=sep.uniform(.0048,.011)
        fall=sep.uniform(-.279,.271)
        pts=[]
        for s in (.0,.21,.44,.69,.871,1.):
            pos=start+q*V((h*(.342*s+.697*s*u+.23*s*s),.213*sin(s*2.84)-.309*u*s,(.795-u*1.53+fall)*s-.134*s*s))
            pts.append((*pos,.021+(1-s**1.61)))
        sparse[int(sep.random()<.21)].append(pts)
        if sum(map(len,sparse))>=333:break
    for i,gs in enumerate(sparse):
        if gs:chain('Acting  /  brow filaments',gs,.000126 if not i else .000087,thin if i else brown,brow,1)
def iridescence(lens,upper):
    t=lens.node_tree;b=t.nodes.get('Principled BSDF')
    coord=node(t,'ShaderNodeTexCoord',-2365,-2264)
    feat=mapped(t,coord.outputs['Object'],(2.74,1.3,13.6),(0,0,0),-2053,-2086)
    smear=node(t,'ShaderNodeTexNoise',-1711,-2055,Scale=39.4,Detail=5.1,Roughness=.593,Distortion=.32)
    connect(t,feat,smear,0)
    f=mapped(t,coord.outputs['Object'],(.863,1.7,20.),(0,0,0),-2044,-2492)
    flake=node(t,'ShaderNodeTexNoise',-1673,-2494,Scale=145.,Detail=2.7,Roughness=.612)
    connect(t,f,flake,0)
    wisp=node(t,'ShaderNodeMapRange',-1293,-2226,From_Min=.647,From_Max=.821,To_Min=.0,To_Max=.969)
    plug(t,flake,0,wisp,0)
    base=calc(t,smear.outputs[0],.126,.027,-932,-2138)
    rw=op(t,base,calc(t,wisp.outputs[0],.192,.0,-891,-2337),'ADD',-611,-2218)
    connect(t,rw,b,'Roughness');setin(b,'Coat Roughness',.081)
    normal=b.inputs['Normal'].links[0].from_socket
    n=layer(t,wisp.outputs[0],.000058,.18,-404,-2081,normal)
    connect(t,n,b,'Normal')
    setin(b,'Thin Film Thickness',291. if upper else 315.)
    setin(b,'Thin Film IOR',1.45)
def lighting(face,above):
    lamp=get('Pilot   ·   reflected lightning',face.children)
    lamp.visible_glossy=False
    lamp.visible_shadow=True
    lamp.location=V((-.119,.105,.069)) if above else V((-.111,.104,.082))
    lamp.data.size=.082 if above else .066
    lamp.data.size_y=.021
    lamp.rotation_euler=(V((0,.007,.003))-lamp.location).to_track_quat('-Z','Y').to_euler()
    # Cold and warm sources cross each other without following the camera.
    for i,(src,tgt,colr,sz,w) in enumerate([
         ((.111,.068,.061),(.042,.012,.008),'b0d3ff',.051,.016),
         ((-.049,.101,-.063),(-.012,.023,.012),'ffb385',.098,.014),
         ((-.083,.132,.123),(-.018,.012,.009),'d4edff',.014,.005)]):
        l=light('Portrait   /   reflected strip',src,tgt,0.,colr,sz,face,width=w)
        l.visible_shadow=False
        l.visible_glossy=i==2
        if above:course=[(421,0.),(450,.014),(475,.045),(496,.077),(501,.116),(514,.097),(519,.067),(532,.017),(539,0.)]
        elif i!=1:course=[(216,0.),(217,.014),(238,.035),(249,.031),(258,.064),(260,.118),(266,.057),(285,.043),(299,.046),(301,0.),(540,0.),(546,.06),(561,.038),(576,.055),(589,.027),(603,.018),(605,0.)]
        else:course=[(216,0.),(239,.009),(247,.004),(279,.011),(301,0.),(540,.0),(551,.016),(559,.026),(574,.031),(582,.046),(601,.019),(605,.0)]
        factor=(.88 if i==0 else .227 if i==1 and above else 1. if i==1 else .086)
        keys(l.data,'energy',[(f,power*factor) for f,power in course])

def shroud(mount,seam,steel,black,stain):
    # A broad fillet returns the crown into the visor. The shadow is carried
    # by a flexible welt and three flat-sawn bevels.
    def rail(t,u):
        a=t*1.33
        x=(.197-.014*u)*sin(a)
        y=(.197-.053*u**1.513+.0038*sin(u*pi))*cos(a)
        z=.103+.012*(abs(sin(a))**2)+.041*u*(1.-.813*sin(a)**2)-.002*cos(3*a)
        return V((x,y,z))
    ua=np.linspace(-1.,1.,123)
    o=grid('Crown  /  composite brow',[[rail(t,u) for t in ua] for u in np.linspace(0.,1.,28)],seam,mount,rev=True)
    o.modifiers.new('Return lip','SOLIDIFY').thickness=.0054
    for u,r,ma in [(0.,.0049,black),(.115,.00095,steel),(.72,.00141,black),(.99,.00279,black)]:
        line('Crown  /  mould line',[rail(t,u) for t in ua],r,ma,mount,2)
    for t in (-.735,-.487,-.353,.353,.487,.735):
        x=rail(t,.38)
        ax=V((sin(t*1.33),cos(t*1.33),.82)).normalized()
        disc('Crown  /  captive socket',x+.0009*ax,ax,.00436,.0034,black,mount,32,.000579)
        disc('Crown  /  captive cap',x+.0028*ax,ax,.00286,.00091,steel,mount,24,.000298)
        disc('Crown  /  receiver',x+.0034*ax,ax,.00117,.000462,black,mount,6)
    # Fine mould lines and embedded fine threads on both sides of the hunter's ear panel.
    if not any(o.name.startswith('FR • helmet') for o in mount.children):return
    for h in (-1,1):
        def patch(u,v,offset):
            y=-.024+h*(u-15)*.00418;z=.003+(v-10)*.00418
            return V(((.2035-.0098*(y/.117)**2-.009*(z/.119)**2+offset)*h,y-.027,z-.014))
        for t,r,m in [(-.492,.00141,black),(.05,.000574,seam)]:
            path=[];stitches=[]
            points=[(t,t),(30.-t,t),(30.-t,20.-t),(t,20.-t)]
            for j,origin in enumerate(points):
                dest=points[(j+1)%4]
                def at(k):
                    return patch(mix(origin[0],dest[0],k),mix(origin[1],dest[1],k),.00173)
                path.extend(at(a) for a in np.linspace(0.,1.,51,endpoint=False))
                if t>0.:
                    n=37 if j%2==0 else 25
                    for a in np.linspace(.02,.941,n):stitches.append([at(a),at(a+.634/n)])
            line('Costume  /  bound edge',path,r,m,mount,1,True)
            if stitches:chain('Costume  /  bias stitching',stitches,.000224,stain,mount,1)

def creases(m,above):
    """Shallow folding rides the continuous orbicularis surface under the lid."""
    t=m.node_tree
    b=t.nodes.get('Principled BSDF')
    tx=node(t,'ShaderNodeTexCoord',-3375,2241)
    p=node(t,'ShaderNodeSeparateXYZ',-2913,2492)
    plug(t,tx,'Object',p,0)
    a=node(t,'ShaderNodeTexNoise',-2946,2072,Scale=147.,Detail=4.8,Roughness=.611,Distortion=.9)
    plug(t,tx,'Object',a,0)
    abs0=node(t,'ShaderNodeMath',-2575,2423);abs0.operation='ABSOLUTE'
    plug(t,p,'X',abs0,0)
    q=calc(t,abs0.outputs[0],38.8,-1.982,-2317,2510)
    q2=op(t,q,q,'MULTIPLY',-2072,2592)
    mod=calc(t,a.outputs[0],.00201,-.001035,-2391,2188)
    z=op(t,p.outputs['Z'],mod,'ADD',-1926,2125)
    def bounds(x,lo,hi,gain,level,y):
        n=node(t,'ShaderNodeMapRange',-964,y,From_Min=lo,From_Max=hi,To_Min=gain,To_Max=level)
        connect(t,x,n,0)
        return n.outputs[0]
    eye=bounds(q2,.13,1.37,1.,0.,2784)
    # A gently asymmetric upper fold, a shallow lower pouch, and fragmented
    # tributaries that change direction and thickness across the outer temple.
    upper=calc(t,q2,-.0072,.0118 if above else .0131,-1758,2537)
    lower=calc(t,q2,.0059,-.01651 if above else -.01791,-1741,1879)
    orbit=op(t,z,upper,'SUBTRACT',-1431,2582)
    under=op(t,z,lower,'SUBTRACT',-1433,1898)
    def wrinkle(sock,g,o,a0,x,y):
        j=calc(t,sock,g,o,x,y)
        d=node(t,'ShaderNodeMath',x+223,y);d.operation='ABSOLUTE';connect(t,j,d,0)
        m=node(t,'ShaderNodeMapRange',x+447,y,From_Min=.0,From_Max=1.,To_Min=a0,To_Max=0.)
        connect(t,d.outputs[0],m,0)
        return m.outputs[0]
    x=wrinkle(orbit,706.,0.,.719,-944,2420)
    y=wrinkle(under,864.,0.,.562,-915,2087)
    y0=wrinkle(under,593.,2.271,.303,-914,1700)
    region=op(t,x,op(t,y,y0,'ADD',-113,1792),'ADD',166,2162)
    weight=op(t,region,eye,'MULTIPLY',462,2248)
    # Each lobe alters both pigment and the surface normal.
    v=calc(t,weight,-1.,1.,739,2243)
    nm=layer(t,v,.000683,.619,1123,2242,b.inputs['Normal'].links[0].from_socket)
    connect(t,nm,b,'Normal')
    burn=node(t,'ShaderNodeMixRGB',1254,1713);burn.blend_type='MULTIPLY'
    connect(t,calc(t,weight,.692,.04,921,1931),burn,0)
    connect(t,b.inputs[0].links[0].from_socket,burn,1)
    setin(burn,2,col('935c4c'));plug(t,burn,0,b,'Base Color')
def lenses_and_webbing(mount):
    # Parametric micro marks sit on the outer surface of the visor. Extremely
    # short curved lines appear only in grazing reflection, especially near the edge.
    rng=random.Random(73)
    glassm=glass('Visor  /  fine surface wear','f7f5f0',.267,.269,.097)
    scratch=[]
    for i in range(530):
        s=rng.choice([-1.,1.])
        a=rng.uniform(.038,1.276)*s
        u=rng.uniform(-.923,.947)
        if abs(a)<.533 and abs(u)<.61 and rng.random()<.927:continue
        scale=rng.uniform(.004,.048)
        if i%17==1:scale*=2.19
        rise=rng.uniform(-.78,.51)
        line0=[]
        for v in np.linspace(0,1,7):
            t=a+scale*v
            r=u+rise*scale*v+.00033*sin(3.63*v)
            w=1-.36*abs(sin(t))**2
            x=sin(t)*.19617
            y=cos(t)*(.24017-.045*r*r)+.002
            z=.018+.099*r*w+.04*abs(sin(t))**3-.015*cos(t*1.9)
            line0.append((x,y,z,.056+sin(pi*v)*rng.uniform(.47,1.4)))
        scratch.append(line0)
    d=chain('Laminate  /  hairline scratches',scratch,.000076,glassm,mount,1)
    d.visible_shadow=False;d.visible_diffuse=False
    st=mat('Suit   |   trim')
    dark=mat('Seal   /   black')
    for h in (-1,1):
        def edge(t,u):
            x=.089+.097*t+.01*sin(pi*t)
            y=.216-.173*t-.009*t*t+.016*sin(t*pi)
            z=-.091+.052*t-.013*sin(t*pi)
            press=.0024*(1.-u*u)+.0013*sin(2*pi*t)*cos(u*5.)+.0024*sin(12*t)-.001*cos(t*44.+2.*u)
            return V((h*(x+press+.00127),y+press*.63+.00096+u*.005,z+u*(.018-.005*t)))
        # Laid weave. Keep the non-uniform wrap through the bend in the webbing.
        warp=[];selvedge=[]
        for t in np.linspace(.035,.894,197):
            row=[(*edge(t,u),rng.uniform(.546,1.13)) for u in np.linspace(-.98,.98,14)]
            warp.append(row)
        for n in range(34):
            u=-.90+1.8*n/33.
            selvedge.append([(*edge(t,u),rng.uniform(.31,1.25)) for t in np.linspace(.053,.87,115)])
        chain('Tensioner  /  tightly laid weft',warp,.000188,dark,mount,0)
        chain('Tensioner  /  tightly laid warp',selvedge,.000137,st,mount,0)
        path=[]
        for j in np.linspace(.373,.767,11):
            path.append([edge(j,-.73)+V((h*.00082,0,0)),edge(j+.021,-.73)+V((h*.00082,0,0))])
            path.append([edge(j,.73)+V((h*.00082,0,0)),edge(j+.021,.73)+V((h*.00082,0,0))])
        chain('Tensioner  /  zig-zag thread',path,.000449,st,mount,1)

