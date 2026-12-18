"""Breath, attention and light across a transparent wraparound faceplate."""
from edit import *
from players import install
from finish import connect,op,calc,mapped,layer

def glint_texture(mat,lead=False):
    nt=mat.node_tree
    out=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL')
    under=out.inputs[0].links[0].from_socket
    tx=node(nt,'ShaderNodeTexCoord',-1290,-1368)
    vec=mapped(nt,tx.outputs['Reflection'],(1.,1.,1.),(0,0,0),-988,-1368)
    va=vec.node
    keys(va.inputs['Rotation'],'default_value',[(1,(.3,-.13,.2)),(215,(.3,-.13,.27)),(267,(.18,-.29,.56)),(299,(.12,-.517,.78)),(542,(.09,-.65,.853)),(599,(.21,-.55,1.087))])
    en=node(nt,'ShaderNodeTexEnvironment',-689,-1131)
    en.image=bpy.data.images.get('wasteland_clouds_puresky_2k.hdr')
    assert en.image
    connect(nt,vec,en,'Vector')
    l=node(nt,'ShaderNodeMixRGB',-365,-1128);l.blend_type='MULTIPLY';setin(l,0,1.)
    # Gentle roll-off on the solar core on the mirrored lens, while keeping
    # detail in the storm deck at the edge of the glass.
    energy=node(nt,'ShaderNodeRGBToBW',-611,-1804);plug(nt,en,0,energy,0)
    response=calc(nt,energy.outputs[0],.226,1.045,-444,-1941)
    atten=node(nt,'ShaderNodeVectorMath',-184,-1732);atten.operation='DIVIDE'
    plug(nt,en,0,atten,0);connect(nt,response,atten,1);plug(nt,atten,0,l,1)
    tint='91bfee' if not lead else 'afc7df'
    keys(l.inputs[2],'default_value',[(1,col(tint)),(534,col(tint)),(564,col('db927f')),(605,col('ffb96e')),(742,col('b7defb'))])
    spec=node(nt,'ShaderNodeEmission',78,-1114)
    plug(nt,l,0,spec,0)
    if lead:
        vals=[(1,.004),(411,.018),(436,.106),(471,.029),(503,.009),(525,.024),(536,.13),(540,.28),(569,.028),(682,.004)]
    else:
        vals=[(1,.013),(139,.031),(158,.068),(210,.021),(217,.075),(241,.068),(253,.047),(261,.026),(282,.064),(298,.132),
              (301,.016),(536,.016),(541,.152),(551,.197),(579,.118),(592,.172),(607,.315),(641,.007)]
    keys(spec.inputs['Strength'],'default_value',vals)
    comb=node(nt,'ShaderNodeAddShader',1126,112)
    connect(nt,under,comb,0);plug(nt,spec,0,comb,1)
    plug(nt,comb,0,out,0);out.location=(1390,103)
    if hasattr(mat.cycles,'emission_sampling'):mat.cycles.emission_sampling='NONE'
    noise=node(nt,'ShaderNodeTexNoise',-843,-1601,Scale=1073.,Detail=3.,Roughness=.618)
    plug(nt,tx,'Object',noise,0)
    bs=nt.nodes.get('Principled BSDF')
    if bs:
        prev=bs.inputs['Normal'].links[0].from_socket if bs.inputs['Normal'].links else None
        bump=layer(nt,noise.outputs[0],.000037,.18,-164,-659,prev)
        connect(nt,bump,bs,'Normal')
        import microacting
        microacting.iridescence(mat,lead)



def performance(S,hunter):
    active('22   PERFORMANCE    |    Under the visor')
    lead=get('Hunter · lead')
    mount=get('Helmet',lead.children_recursive)
    far=get('Witness',S.objects)
    # The old opaque backing was never visible in a medium shot. It is replaced
    # by a rounded facial seal and an articulated face for both reverse angles.
    layers=group('Visor wrap',mount.children)
    opaque=next(x for x in layers if x.active_material.name.startswith('01  Carbon'))
    outer=next(x for x in layers if x!=opaque)
    opaque.animation_data_clear();opaque.hide_render=True;opaque.hide_viewport=True
    lens=outer.active_material.copy();lens.name='Noctilucent   /   green to amber'
    outer.data.materials[0]=lens;outer.visible_shadow=False
    t=lens.node_tree;p=t.nodes.get('Principled BSDF')
    setin(p,'Metallic',.569);setin(p,'Coat Weight',.41)
    t.nodes.get('Material Output').location=(1052,2)
    lightpass=node(t,'ShaderNodeBsdfTransparent',363,-344,Color=(.96,.943,.914,1.))
    mixn=node(t,'ShaderNodeMixShader',711,62)
    plug(t,p,0,mixn,1);plug(t,lightpass,0,mixn,2);plug(t,mixn,0,t.nodes.get('Material Output'),0)
    keys(mixn.inputs[0],'default_value',[(1,.047),(214,.06),(217,.269),(234,.477),(247,.559),(260,.643),(275,.716),(293,.589),
            (304,.077),(540,.223),(548,.446),(564,.679),(584,.668),(599,.447),(610,.086),(651,.02)])
    glint_texture(lens)
    import gaze
    gaze.gaze(mount)
    face=get('Pilot   ·   periorbital study',mount.children)
    face.rotation_euler.x=R(9.)
    above=get('Pilot   ·   periorbital study',far.children_recursive)
    nn=get('Pilot   ·   reflected lightning',face.children)
    nn.data.animation_data_clear()
    keys(nn.data,'energy',[(1,.0),(214,.0),(217,.078),(233,.114),(247,.128),(252,.112),(260,.199),(264,.222),(282,.149),(300,.093),(301,0.),
            (538,0.),(541,.071),(556,.098),(571,.164),(575,.205),(578,.158),(587,.202),(594,.155),(601,.101),(605,.07),(606,0.)])
    keys(nn.data,'color',[(1,col('abcada')[:3]),(536,col('c9e0ff')[:3]),(557,col('f2d1bb')[:3]),(575,col('ffb184')[:3]),(598,col('ff9356')[:3])])
    for fa in [face,above]:
        for o in fa.children_recursive:
            if o.type not in ('MESH','CURVE','LIGHT'):continue
            if fa==face:vis2(o,1,852)
        skin=get('Pilot   ·   brow and nasal',fa.children).active_material
        sh=skin.node_tree.nodes.get('Principled BSDF')
        setin(sh,'Subsurface Weight',.088)
        setin(sh,'Specular IOR Level',.348)
    outerfar=next(o for o in far.children_recursive if o.name.startswith('Visor wrap') and o.active_material.name.startswith('Witness'))
    install(S,mount,far,face,above,outer,outerfar)
    glint_texture(outerfar.active_material,True)
    vf=outerfar.active_material.node_tree
    shade=next(n for n in vf.nodes if n.type=='MIX_SHADER')
    keys(shade.inputs[0],'default_value',[(438,.121),(454,.317),(461,.499),(481,.71),(494,.755),(497,.734),(501,.766),(513,.781),(519,.743),(526,.477),(531,.156),(534,.069),(540,.027)])
    flash=get('Pilot   ·   reflected lightning',above.children)
    keys(flash.data,'energy',[(430,.162),(453,.195),(462,.286),(477,.516),(482,.923),(489,.589),(495,.584),(497,.625),(503,.692),(509,.776),(514,.696),(520,.513),(523,.324),(532,.082),(540,0.)])
    info={'Hunter · lead':[(1,-3,-2),(84,2,-2),(142,3,-6),(166,-2,4),(207,5,10),(218,2,8),(243,3,2),(252,4,1),(258,11,-2),(277,18,3),(293,26,8),(305,31,12),(373,37,7),(429,43,11),(502,51,8),(540,51,6),(554,57,1),(566,56,1),(589,52,1),(608,49,-3),(682,56,7),(765,52,6),(850,50,1)],
          'Hunter · second':[(1,-5,4),(84,-3,7),(101,1,9),(141,6,5),(192,14,-3),(217,22,2),(298,31,11),(410,51,14),(612,49,-6),(819,36,5)]}
    for title,values in info.items():
        pivot=get(title+' | cervical')
        pivot.animation_data_clear()
        keys(pivot,'rotation_euler',[(f,(R(ax),R(z*.17),R(z))) for f,ax,z in values])
        origin=pivot.location.copy()
        keys(pivot,'location',[(f,origin+V((.0012*sin(f*.191),.0012*sin(f*.231),.005*sin(f*.0873)+.0023*sin(f*.163)))) for f in range(1,856,7)])
    dome=mat('13  Coated')
    tint=dome.node_tree
    top=next(x for x in tint.nodes if x.type=='MAP_RANGE' and abs(x.location.x+516)<1.)
    keys(top.inputs['To Max'],'default_value',[(216,.34),(217,.197),(249,.182),(300,.152),(301,.187),(540,.187),(541,.145),(605,.11),(610,.187)])
    for nm,loc,tgt,tint,sz,width,curve in [
       ('Copper on the mask',(-.529,1.033,1.31),(0,.723,1.241),'ffaf7e',.49,.134,[(216,0),(217,1.5),(245,1.21),(263,.842),(300,.217),(301,0),(540,0),(541,2.),(579,6.6),(603,6.2),(605,0)]),
       ('Canopy cut',(.47,.576,1.64),(0,.7,1.263),'a8d5ff',.723,.142,[(216,0),(217,.846),(232,2.53),(248,1.46),(259,2.05),(282,.612),(300,.279),(301,0),(540,0),(541,1.3),(561,.606),(583,.311),(604,.711),(605,0)]),
       ('Soft sleeve',(.26,1.51,1.051),(0,.72,1.205),'7eb5ff',.38,.184,[(216,0),(217,1.12),(256,1.205),(285,2.1),(300,1.86),(301,0),(540,0),(541,1.4),(580,1.3),(604,.9),(605,0)])]:
        l=light(nm,loc,tgt,0,tint,sz,hunter,width=width)
        l.visible_glossy=False
        keys(l.data,'energy',curve)

def track(S,hunter,silence,turn):
    face=get('Pilot   ·   periorbital study',get('Hunter · lead').children_recursive)
    for cam,span in [(silence,(217,301)),(turn,(541,605))]:
        corrections=[]
        for f in list(range(*span,4))+[span[-1]]:
            S.frame_set(f)
            eye=hunter.matrix_world.inverted()@face.matrix_world@V((0,.013,.006))
            target=eye.copy()
            if cam==silence:
                target.y-=.043+.059*(1.-ease((f-243)/49));target.z-=.008
            else:
                target.z+=.004
            roll=6.-9*ease((f-218)/84) if cam==silence else 1.2+11*ease((f-548)/54)
            aim=cam.location.copy()
            corrections.append((f,target,roll,(eye-aim).length))
        erase_keys(cam,{'rotation_quaternion'})
        erase_keys(cam.data,{'dof.focus_distance'})
        prev=None
        for f,pt,ang,dist in corrections:
            S.frame_set(f)
            orient(cam,pt,R(ang))
            q=cam.rotation_euler.to_quaternion()
            if prev and q.dot(prev)<0:q.negate()
            prev=q.copy()
            key(cam,'rotation_quaternion',f,q)
            key(cam.data.dof,'focus_distance',f,dist)
        cam.data.dof.aperture_fstop=10.6 if cam==silence else 11.8

