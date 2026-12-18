"""Layered coatings. World-scale wear, continuous planar projection and independent relief."""
from studio import *
def tex(nt,name,x,y,vec,box=False):
    n=node(nt,'ShaderNodeTexImage',x,y)
    n.image=bpy.data.images.load(str(A/name),check_existing=True)
    n.image.colorspace_settings.name='Non-Color'
    n.interpolation='Linear'
    if box:n.projection='BOX';n.projection_blend=.21
    nt.links.new(vec,n.inputs[0]);return n.outputs[0]
def mapped(nt,inpt,scale,offset,x,y):
    v=node(nt,'ShaderNodeMapping',x,y)
    nt.links.new(inpt,v.inputs['Vector'])
    setin(v,'Scale',scale);setin(v,'Location',offset)
    return v.outputs[0]
def calc(nt,inpt,gain,delta,x,y):
    b=node(nt,'ShaderNodeMath',x,y);b.operation='MULTIPLY_ADD'
    nt.links.new(inpt,b.inputs[0]);setin(b,1,gain);setin(b,2,delta)
    return b.outputs[0]
def op(nt,aa,bb,q,x,y):
    b=node(nt,'ShaderNodeMath',x,y);b.operation=q
    nt.links.new(aa,b.inputs[0]);nt.links.new(bb,b.inputs[1])
    return b.outputs[0]
def connect(nt,a,b,k):
    nt.links.new(a,b.inputs[k])
def layer(nt,height,dist,st,x,y,initial=None):
    v=node(nt,'ShaderNodeBump',x,y,Distance=dist,Strength=st)
    connect(nt,height,v,'Height')
    if initial:connect(nt,initial,v,'Normal')
    return v.outputs[0]
def weather(m,primary=False,extra=.28,speed=1.):
    nt=m.node_tree
    p=nt.nodes.get('Principled BSDF')
    if not p:return
    coords=node(nt,'ShaderNodeTexCoord',-2590,-900)
    m0=mapped(nt,coords.outputs['Object'],(.207*speed,.214*speed,.229*speed),(.13,.62,.08),-2300,-660)
    m1=mapped(nt,coords.outputs['Object'],(.422*speed,.389*speed,.391*speed),(.821,.217,.671),-2300,-1027)
    wx=tex(nt,'blue_metal_plate_rough_4k.jpg',-2014,-481,m0,not primary)
    mark=tex(nt,'blue_metal_plate_diff_4k.jpg',-2014,-924,m1,not primary)
    foo=node(nt,'ShaderNodeRGBToBW',-1580,-935)
    connect(nt,mark,foo,'Color')
    f0=foo.outputs[0]
    scuff=calc(nt,wx,.53,-.147,-1582,-476)
    wear=calc(nt,f0,.61,-.139,-1500,-1023)
    # streaks follow the painted surface at three independent frequencies
    vec=mapped(nt,coords.outputs['Object'],(3.4*speed,.53*speed,2.3*speed),(.21,.417,.44),-2121,-1461)
    nq=node(nt,'ShaderNodeTexNoise',-1777,-1479,Scale=6.94,Detail=6.,Roughness=.68,Distortion=.424)
    connect(nt,vec,nq,'Vector')
    strip=calc(nt,nq.outputs['Fac'],.25,-.125,-1485,-1483)
    scratch=op(nt,wear,strip,'ADD',-1210,-1299)
    alb=op(nt,scuff,scratch,'ADD',-958,-1020)
    if primary:
        coord=node(nt,'ShaderNodeVectorMath',-2316,452);coord.operation='ABSOLUTE'
        connect(nt,coords.outputs['Object'],coord,0)
        yaw=node(nt,'ShaderNodeSeparateXYZ',-2352,131);connect(nt,coords.outputs['Object'],yaw,0)
        xyz=node(nt,'ShaderNodeSeparateXYZ',-2042,453);connect(nt,coord.outputs[0],xyz,0)
        c=node(nt,'ShaderNodeCombineXYZ',-1844,349);connect(nt,xyz.outputs[0],c,0);connect(nt,yaw.outputs[1],c,1)
        center=mapped(nt,c.outputs[0],(1/8.2,1/16,0),(.07/8.2,.5,0),-1568,422)
        chips=tex(nt,'airframe_fields.png',-1298,422,center)
        s=node(nt,'ShaderNodeSeparateColor',-992,422);connect(nt,chips,s,0)
        base=calc(nt,s.outputs[0],1.07,-.033,-715,531)
        rough=calc(nt,s.outputs[1],.357,.184,-728,145)
        lum=op(nt,base,calc(nt,alb,.77,0,-691,-728),'ADD',-483,547)
        refl=ramp(nt,-286,592,[(.06,'141b23'),(.44,'293340'),(.515,'343e4b'),(.603,'4a535d'),(.83,'69717a')])
        connect(nt,lum,refl,0);connect(nt,refl.outputs[0],p,'Base Color')
        gloss=op(nt,rough,alb,'ADD',-360,-75)
        connect(nt,gloss,p,'Roughness')
        setin(p,'Metallic',.406);setin(p,'Specular IOR Level',.35)
        setin(p,'Coat Weight',.091);setin(p,'Coat Roughness',.36)
        setin(p,'Anisotropic',.152)
        bump=layer(nt,s.outputs[2],.0069,.57,-572,-344)
    else:
        refl=p.inputs['Base Color']
        tint=node(nt,'ShaderNodeMixRGB',-126,-862);tint.blend_type='MULTIPLY'
        if refl.is_linked:connect(nt,refl.links[0].from_socket,tint,1)
        else:setin(tint,1,tuple(refl.default_value))
        setin(tint,0,extra)
        connect(nt,calc(nt,alb,2.44,.962,-548,-983),tint,2)
        connect(nt,tint.outputs[0],p,'Base Color')
        orig=p.inputs['Roughness']
        if orig.is_linked:
            gloss=op(nt,orig.links[0].from_socket,calc(nt,alb,extra+.21,0,-560,-821),'ADD',-303,-704)
        else:gloss=calc(nt,alb,extra+.21,orig.default_value,-403,-726)
        connect(nt,gloss,p,'Roughness')
        bump=p.inputs['Normal'].links[0].from_socket if p.inputs['Normal'].is_linked else None
    bump=layer(nt,scratch,.00126,.39,-287,-428,bump)
    bump=layer(nt,wx,.00065,.19,4,-521,bump)
    connect(nt,bump,p,'Normal')
    p.location=(406,130)
    nt.nodes.get('Material Output').location=(761,128)
def finish_kit(m):
    for name,c0,c1,sh,gl in [('enamel','0b1834','183263',.336,.165),('gold','92611f','cc9f4a',.411,.19),('patina','581922','932326',.376,.175),('ivory','74828a','abb7bf',.40,.20)]:
        mat=m[name];t=mat.node_tree
        main=t.nodes.get('Principled BSDF');setin(main,'Coat Weight',gl);setin(main,'Coat Roughness',sh);setin(main,'Metallic',.23)
        rr=next((r for r in t.nodes if r.type=='VALTORGB'),None)
        if rr:rr.color_ramp.elements[0].color=col(c0);rr.color_ramp.elements[1].color=col(c1)
        else:setin(main,'Base Color',col(c0))
        r=next((r for r in t.nodes if r.type=='MAP_RANGE'),None)
        if r:setin(r,'To Min',sh+.102);setin(r,'To Max',sh-.054)
        weather(mat,False,.77,.73)
    for k in ('coal','nickel','alloy','hull','gasket'):
        weather(m[k],False,.64,1.24)
    main=m['marker'].node_tree.nodes.get('Principled BSDF')
    setin(main,'Emission Strength',.103)
    weather(m['marker'],False,1.,3.12)
def code_marks(root,m):
    # Small purely graphic inspection marks along the spine anchor the perceived scale.
    from lead import on
    ink=surface('Dry enamel  ·  screenprint','8f9997',.13,.585)
    fine=surface('Stencil  ·  shadow','181d24',.12,.56)
    red=surface('Screenprint  ·  muted vermilion','992f26',.16,.536)
    marks=[];specs=[];dashes=[];war=[]
    rng=random.Random(1138)
    for h in [-1,1]:
        for x,y,fac in [(.727,4.164,.43),(.74,3.369,.78),(.829,2.83,.809),(1.153,2.37,.77),
            (1.308,1.232,1.14),(1.86,.284,.77),(2.499,-2.65,.797),(1.897,-3.126,.61),(3.239,-1.183,.57),
            (2.113,-4.61,.57),(5.1,-2.562,.91),(4.732,-3.961,.47),(.863,-2.776,.7)]:
            def pt(a,b):return on(h*(x+a*fac),y+b*fac,.005)
            dashes.append([pt(.002,.0),pt(.002,.133),pt(.077,.133)])
            war.append([pt(.046,.07),pt(.092,.118),pt(.096,.02),pt(.046,.07)])
            for q in range(7):
                for z in range(rng.randint(1,3)):
                    uv=.117+.056*z;w=.132-.0184*q
                    (marks if q==0 else specs).append([pt(uv,w),pt(uv+rng.uniform(.013,.049),w)])
        for a,b in [(1.31,2.18),(2.864,3.61),(3.935,4.261),(4.5,5.179)]:
            from lead import front
            for xx in np.linspace(a,b,27):
                dashes.append([on(h*xx,front(xx)-.342,.005),on(h*(xx+.012),front(xx+.012)-.342,.005)])
    chain('Hairline stencils',specs,.002,ink,root,1)
    chain('Register marks',dashes,.003,fine,root,1)
    chain('Label caps',marks,.004,ink,root,1)
    chain('Triangle print',war,.005,red,root,1)

