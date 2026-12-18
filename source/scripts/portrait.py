"""Tight optical push into the inverted cockpit. Portrait finishing and light cards."""
from edit import *
from finish import layer,op,calc,connect,mapped,tex

def eyeline(S,d):
    face=get('Pilot   ·   periorbital study',get('Witness').children_recursive)
    data=[]
    flow=sorted(set(range(424,542,4))|{421,438,457,465,482,489,502,514,530,540,543})
    for f in flow:
        S.frame_set(f)
        contact=face.matrix_world@V((0.,.011,.004))
        distance=(contact-d.location).length
        old=d.rotation_quaternion.copy()
        roll=48.7+4.1*ease((f-446)/96)
        orient(d,contact,0,up=(-sin(R(roll)),cos(R(roll)),0))
        new=d.rotation_euler.to_quaternion()
        if new.dot(old)<0:new.negate()
        weight=.958*ease((f-436.)/44.)
        data.append((f,old.slerp(new,weight),distance))
    erase_keys(d.data,{'lens','dof.focus_distance'})
    erase_keys(d,{'rotation_quaternion'})
    for f,attitude,depth in data:
        key(d,'rotation_quaternion',f,attitude)
        key(d.data.dof,'focus_distance',f,depth-.127*(1.-ease((f-450.)/45.)))
    # Roll is preserved right up to the close eye contact, with no picture flip.
    keys(d.data,'lens',[(421,59.),(440,66.),(454,82.),(470,133.),(482,171.),(490,189.),(504,219.),(514,247.),(524,275.),(539,287.)])
    d.data.dof.aperture_fstop=6.2
    d.data.shift_y=-.0096

def patina(m,bright=1.,sharp=.31):
    if m.get('portrait_atlas'):return
    m['portrait_atlas']=True
    t=m.node_tree;b=t.nodes.get('Principled BSDF')
    if not b:return
    # Each minute fracture changes gloss and height as the head moves. The
    # reflected light is not painted into the base colour of the model.
    tx=node(t,'ShaderNodeTexCoord',-3362,-2192)
    raw=tx.outputs['Object']
    coords=mapped(t,raw,(3.414,2.886,3.19),(.156,.247,.62),-3024,-2124)
    sample=tex(t,'blue_metal_plate_rough_4k.jpg',-2614,-1973,coords,True)
    scattered=node(t,'ShaderNodeTexNoise',-2563,-2458,Scale=316.,Detail=5.6,Roughness=.645,Distortion=.686)
    connect(t,raw,scattered,0)
    texture=op(t,calc(t,sample,.839,.013,-2133,-2054),calc(t,scattered.outputs[0],.47,-.17,-2130,-2433),'ADD',-1785,-2114)
    fiber=mapped(t,raw,(3.5,1.272,7.31),(.34,.041,.8),-3091,-2889)
    n=node(t,'ShaderNodeTexNoise',-2564,-2994,Scale=116.,Detail=3.5,Roughness=.599)
    connect(t,fiber,n,0)
    split=node(t,'ShaderNodeMapRange',-2163,-2841,From_Min=.634,From_Max=.793,To_Min=.0,To_Max=.82)
    plug(t,n,0,split,0)
    # Edge wear evaluated on the fillets, with tiny cold-metal spots on the enamel.
    edge=node(t,'ShaderNodeNewGeometry',-3375,-3367)
    mask=node(t,'ShaderNodeMapRange',-2825,-3333,From_Min=.51,From_Max=.66,To_Min=.01,To_Max=.76)
    plug(t,edge,'Pointiness',mask,0)
    chip=op(t,mask.outputs[0],calc(t,split.outputs[0],.6,.033,-1936,-3083),'MULTIPLY',-1554,-2969)
    weight=op(t,texture,chip,'ADD',-1341,-2378)
    grade=node(t,'ShaderNodeMapRange',-893,-2201,From_Min=.207,From_Max=.801,To_Min=bright*.447,To_Max=bright*1.73)
    connect(t,weight,grade,0);grade.clamp=True
    base=b.inputs['Base Color'];mul=node(t,'ShaderNodeMixRGB',-469,-2182)
    mul.blend_type='MULTIPLY';setin(mul,0,1.)
    if base.is_linked:connect(t,base.links[0].from_socket,mul,1)
    else:setin(mul,1,tuple(base.default_value))
    plug(t,grade,0,mul,2)
    worn=node(t,'ShaderNodeMixRGB',-53,-2171)
    connect(t,chip,worn,0);plug(t,mul,0,worn,1);setin(worn,2,col('858a82'));plug(t,worn,0,b,'Base Color')
    sh=b.inputs['Roughness'];combine=node(t,'ShaderNodeMath',-267,-2631);combine.operation='ADD'
    if sh.is_linked:connect(t,sh.links[0].from_socket,combine,0)
    else:setin(combine,0,sh.default_value)
    delta=calc(t,weight,sharp,-.48*sharp,-836,-2712)
    connect(t,delta,combine,1);connect(t,combine.outputs[0],b,'Roughness')
    old=b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
    norm=layer(t,split.outputs[0],.000217,.37,-1124,-3284,old)
    norm=layer(t,weight,.000437,.443,-578,-3259,norm);connect(t,norm,b,'Normal')
def tailored(S,cap):
    from microacting import lenses_and_webbing
    lenses_and_webbing(cap)
    import fixings
    fixings.make(cap)
    # Pressure-formed nose cup wraps continuously underneath both guard rails.
    molded=mat('Seal   /   black fluoropolymer')
    weave=mat('Suit   |   web')
    steel=mat('Cuff   /   machined')
    dark=mat('Cuff   /   oil resistant')
    capmat=surface('Nose pad   /   brushed slate','182127',.157,.436,.02,pattern=(91,'394344'),bump=(783,.44,.00049))
    patina(capmat,1.146)
    def bridge(t,s):
        profile=[(.246,-.014,.012),(.267,-.023,.024),(.291,-.035,.034),(.298,-.047,.043),(.293,-.058,.046),(.299,-.071,.047)]
        pt=t*(len(profile)-1);j=min(int(pt),len(profile)-2)
        y,z,w=[mix(a,b,pt-j) for a,b in zip(profile[j],profile[j+1])]
        return V((w*s,y-(.007+.014*t)*s*s,z-.0024*s*s))
    cap0=grid('Mask  /  pressed bridge',[[bridge(t,s) for s in np.linspace(-1.,1.,52)] for t in np.linspace(0,1,38)],capmat,cap)
    subdiv(cap0,1)
    cap0.modifiers.new('Wall','SOLIDIFY').thickness=.0029
    for off in [.072,.849]:
        line('Mask  /  bead line',[bridge(off,s)+V((0.,.0009,0.)) for s in np.linspace(-.914,.914,53)],.00079,dark,cap)
    for h in (-1,1):
        marks=[]
        for j in range(6):
            s=h*(.13+j*.081)
            marks.append([bridge(t,s)+V((0.,.00097,0.)) for t in [.494,.537,.585]])
        chain('Mask  /  grip',marks,.00056,molded,cap,1)
        # The main web doubles back under the metal buckle.
        for t in (.16,.298):
            x=.089+.097*t+.01*sin(pi*t)
            y=.216-.173*t-.009*t*t+.016*sin(t*pi)
            z=-.091+.052*t-.013*sin(t*pi)
            c=V((h*(x+.0091),y+.0048,z))
            axis=V((0.,.005,.018-.005*t)).normalized()
            disc('Mask  /  satin roller',c,axis,.00282,.0432 if t<.2 else .0418,steel,cap,27,.000586)
            for side in (-1,1):
                e=c+axis*.02*side
                ball('Mask  /  radiused corner',e,(.00366,.00366,.00366),steel,cap,n=17)
            for j in range(-3,4):
                disc('Mask  /  knurl',c+axis*.0031*j,axis,.00295,.00059,dark,cap,20)
        for k in (-1.,1.):
            silk('Mask  /  bent wire',[(h*.119,.193,-.082+.021*k),(h*.125,.178,-.08+.021*k),(h*.135,.165,-.079+.019*k)],.00236,steel,cap)
        # Curved pressure pad and a secondary load path into the lower harness.
        for j in range(2):
            path=[(h*.174,.049,-.06-.011*j),(h*.154,.093,-.089-.012*j),(h*.115,.16,-.102-.009*j),(h*.076,.211,-.109-.012*j)]
            tube('Mask  /  rolled binding',[(*p,.005,.0035) for p in path],weave,cap,n=17)
    # Only the gasket at the base catches a tiny warm reflection.
    for j in range(3):
        arc=[(h*.0079,.313+(.002 if j==1 else 0),-.117-j*.0037) for h in np.linspace(-1,1,13)]
        line('Mask  /  lower relief',arc,.00094,steel if not j else dark,cap,1)
def illuminants(S,hunter):
    # Diffuse storm light and the dark visor no longer place a white solar disc over the iris.
    sun=get('Blue hour')
    keys(sun,'visible_glossy',[(1,True),(217,False),(301,True),(541,False),(605,True)])
    # The strip lights are bounced from the inside of the hood. Unless linked to
    # the occupant they would also appear, metres wide, on the exterior canopy.
    portrait=bpy.data.collections.new('LINK    /    cockpit bounce')
    wardrobe=bpy.data.collections.new('LINK    /    metal and rubber')
    for ob in get('Hunter · lead').children_recursive:
        if ob.type in ('MESH','CURVE') and not (ob.hide_render and not ob.animation_data):
            portrait.objects.link(ob)
            if ob.name.startswith(('Press  /','Tensioner','Breath  /','Return  /','Mask  /','Pivot  /','Shell gasket','Crown  /','Hose','Clamp','Raked ear','Lock','Root')):
                wardrobe.objects.link(ob)
    for ix,s in enumerate([1.,-1.]):
        point=V((.411*s,1.274,1.129))
        tgt=V((.03,.923,1.233))
        l=light('Wardrobe  /  bounced practical',point,tgt,.0,'84bbeb' if ix==0 else 'ffa974',.432,hunter,width=.067)
        l.data.shape='ELLIPSE';l.light_linking.receiver_collection=wardrobe
        l.visible_shadow=False
        rp=(3.057,1.494) if ix==0 else (1.732,3.395)
        keys(l.data,'energy',[(f,v*rp[int(f>530)]) for f,v in [(216,0.),(217,.842),(235,1.213),(250,1.105),(258,.871),(262,2.74),(267,1.49),(287,1.051),(300,.832),(301,0.),(540,0.),(541,.861),(554,.71),(564,1.083),(573,1.46),(581,1.193),(589,1.63),(594,1.16),(604,1.211),(605,0.)]])
        for frame,k in [(217,.24),(249,.019),(265,.17),(298,.36),(541,.291),(573,.412),(604,.463)]:
            l.location=point+V((-.241*k*s,.174*k,k))
            orient(l,tgt,R(4+52*k))
            key(l,'location',frame,l.location);key(l,'rotation_euler',frame,l.rotation_euler)
    # Three reflected sweeps are shaped by the real curved visor and canopy.
    for name,loc,tgt,offset,shade,rad,w,energy in [
        ('Edge of canopy',(.324,.496,1.546),(.0,.826,1.245),(.246,.291,.14),'aad9ff',.877,.043,[(217,1.35),(249,1.95),(261,5.82),(280,1.98),(300,.56),(541,1.31),(563,1.47),(579,.64),(604,.38)]),
        ('Cold sidelight',(.463,1.197,1.119),(.0,.84,1.197),(.29,-.032,.41),'94bde6',.462,.031,[(217,.72),(237,1.27),(253,1.17),(264,1.96),(291,.926),(300,1.45),(541,1.3),(565,.76),(587,.24),(604,.66)]),
        ('Gold in shadow',(-.481,1.109,1.183),(.03,.786,1.16),(.181,.313,.12),'ffb477',.572,.059,[(217,.145),(247,.446),(270,.212),(300,.237),(541,.316),(551,1.08),(565,1.28),(574,2.341),(586,1.75),(604,3.48)]),
        ('Shoulder silver',(.421,.598,1.08),(.02,.781,1.21),(.19,.11,-.03),'96acc0',.147,.042,[(217,.71),(239,.976),(265,.715),(300,.41),(541,.183),(570,.073),(604,.064)])]:
        src=V(loc);tgt=V(tgt);delta=V(offset)
        o=light('Reflection  /  '+name,src,tgt,0.,shade,rad,hunter,width=w)
        o.light_linking.receiver_collection=portrait
        o.data.shape='ELLIPSE'
        o.data.size_y*=1.39
        keys(o.data,'energy',sorted([(216,0.),(301,0.),(540,0.),(605,0.)]+[(fr,.821*x) for fr,x in energy]))
        for f,k in [(216,-.34),(255,.134),(278,.34),(301,.52),(541,.66),(596,.071),(605,-.079)]:
            o.location=src+delta*k
            orient(o,tgt,R(-13 if 'Gold' in name else 5.))
            key(o,'location',f,o.location);key(o,'rotation_euler',f,o.rotation_euler)
def setup(S,hunter,d):
    active('25   PORTRAIT    |    Storm in the lens')
    eyeline(S,d)
    for o in bpy.data.materials:
        if o.name.startswith(('Cuff   /   machined','Fittings   /   Metal','Fittings   /   Leather','Seal   /   black','Optical   /   paint','Fittings   /   Rubber','Silk ink  /','Cuff   /   oil')):
            patina(o,1.13,.437)
    for title in ('Hunter · lead','Witness'):
        p=get('Helmet',get(title).children_recursive)
        patina(get('Raked ear shell',p.children).active_material,1.028,.337)
        before=set(S.objects)
        tailored(S,p)
        for ob in set(S.objects)-before:
            if title=='Witness':
                for tag in ['hide_render','hide_viewport']:keys(ob,tag,[(1,True),(301,False),(641,True),(853,False)])
            else:vis2(ob,217,852)
    illuminants(S,hunter)
    for who in ('Hunter · lead','Witness'):
        who1=get(who)
        face=get('Pilot   ·   periorbital study',who1.children_recursive)
        eye_reflex(face,who=='Witness')

def eye_reflex(face,cn):
    # Two narrow practical reflections are linked only to the curved corneas.
    # The small warm one is extinguished a few frames after the cool key.
    eyes=bpy.data.collections.new('LINK    /    corneal reflection')
    for q in group('Performance  /  Cornea',face.children_recursive):eyes.objects.link(q)
    assert len(eyes.objects)==2
    for s in (-1,1):
        for i in [0,1]:
            X=s*.0515
            v=V((X+(.013 if not i else -.016),.035 if not i else .031,.021 if not i else .009))
            l=light('Cornea  /  tiny moving strip',v,(X,.01,.002),.0,'e1f4ff' if not i else 'ffce95',.0068 if not i else .0031,face,width=.00194 if not i else .0029)
            l.data.shape='ELLIPSE'
            l.visible_shadow=False;l.visible_diffuse=False
            l.light_linking.receiver_collection=eyes
            l.rotation_euler.rotate_axis('Z',R(23))
            vals=[(460,0.),(485,.65),(501,1.2),(512,.935),(516,1.44),(523,.768),(529,.135),(536,0.)] if cn else [
                    (216,0.),(217,.181),(231,.53),(248,.61),(259,.32),(262,1.32),(267,.731),(284,.594),(300,.324),(301,0.),
                    (540,.0),(541,.38),(551,.43),(556,.67),(569,.875),(572,.97),(578,.867),(585,.793),(597,1.23),(605,0.)]
            keys(l.data,'energy',[(f,(.0063 if i==0 else .00223)*amount) for f,amount in vals])
            keys(l,'location',[(212,v+V((-.006,0.,-.004))),(301,v+V((.004,0.,.001))),(489,v),(580,v+V((.002,0.,-.006))),(605,v+V((.008,0.,.002)))])

