"""Three physical camera positions on the hunter. New photography, shot at full speed."""
from edit import *
def microtexture(S,hunter):
    from finish import calc,mapped,op,connect,layer
    # The camera now passes within a few centimetres of the paint. The flecks are
    # tied to the cheek panel, not a graphic superimposed on the camera plane.
    paint=mat('19  Kill marks')
    # Flatten the old mock-up relief into a thin stencil. In a macro shot even
    # the shadow of a fraction of a centimetre looks like a sticker.
    def plate_x(y,z):return .722+.012*cos(.6*y)-.06*(z-.42)
    for strip in list(hunter.children):
        if 'Wyvern  /  struck die' in strip.name:
            strip.visible_shadow=False
            for v in strip.data.vertices:
                v.co.x=plate_x(v.co.y,v.co.z)+(.000179 if strip.active_material==paint else .000272)
            strip.data.update()
        if strip.name.startswith('Hooked tail'):
            points=strip.data.splines[0].points
            a=[V((pt.co.y,pt.co.z)) for pt in points]
            rows=[]
            for j,pt in enumerate(points):
                d=(a[min(j+1,len(a)-1)]-a[max(0,j-1)]).normalized()
                row=[]
                for side in (-1,1):
                    y,z=a[j]+V((-d.y,d.x))*strip.data.bevel_depth*pt.radius*side
                    row.append((plate_x(y,z)+.000218,y,z))
                rows.append(row)
            edge=grid('Stencilled tail',rows,paint,hunter)
            edge.visible_shadow=False;vis2(edge,1,216)
            strip.animation_data_clear();strip.hide_render=True;strip.hide_viewport=True
    nt=paint.node_tree;p=nt.nodes.get('Principled BSDF');out=nt.nodes.get('Material Output')
    tx=node(nt,'ShaderNodeTexCoord',-2320,-846)
    mapv=mapped(nt,tx.outputs['Object'],(1,3.,6.2),(1.,.12,.17),-2087,-827)
    noise=node(nt,'ShaderNodeTexNoise',-1768,-870,Scale=34.,Detail=6.,Roughness=.663,Distortion=.48)
    connect(nt,mapv,noise,'Vector')
    pore=node(nt,'ShaderNodeTexNoise',-1789,-1290,Scale=881.,Detail=3.,Roughness=.681)
    connect(nt,tx.outputs['Object'],pore,'Vector')
    field=op(nt,calc(nt,noise.outputs[0],.68,.0,-1488,-743),calc(nt,pore.outputs[0],.32,.0,-1488,-1281),'ADD',-1230,-989)
    mask=node(nt,'ShaderNodeMapRange',-937,-1077,From_Min=.562,From_Max=.589,To_Min=0.,To_Max=1.)
    connect(nt,field,mask,'Value')
    n=layer(nt,field,.000245,.26,18,-508,p.inputs['Normal'].links[0].from_socket)
    connect(nt,n,p,'Normal')
    frac=ramp(nt,-777,-668,[(.257,'653938'),(.42,'ac574a'),(.52,'dc8d76'),(.551,'cc8371'),(.58,'5e4840')])
    connect(nt,field,frac,0);connect(nt,frac.outputs[0],p,'Base Color')
    setin(p,'Emission Strength',.021);setin(p,'Metallic',.211)
    keys(p.inputs['Emission Strength'],'default_value',[(1,.009),(44,.013),(84,.07),(89,.125),(205,.131),(217,.017)])
    setin(p,'Coat Weight',.237);setin(p,'Coat Roughness',.223)
    clear=node(nt,'ShaderNodeBsdfTransparent',412,-387)
    sw=node(nt,'ShaderNodeMixShader',711,120);plug(nt,p,0,sw,1);plug(nt,clear,0,sw,2)
    plug(nt,mask,0,sw,0);plug(nt,sw,0,out,0);out.location=(962,158)
    h=mat('18  Blue-grey')
    nt=h.node_tree;p=nt.nodes.get('Principled BSDF')
    tx=node(nt,'ShaderNodeTexCoord',-2146,-2241)
    vec=mapped(nt,tx.outputs['Object'],(9,1.,21.),(.13,.12,.17),-1883,-2237)
    rn=node(nt,'ShaderNodeTexNoise',-1505,-2140,Scale=19.,Detail=4.,Roughness=.597,Distortion=.196)
    connect(nt,vec,rn,'Vector')
    film=node(nt,'ShaderNodeMapRange',-1162,-2160,From_Min=.354,From_Max=.69,To_Min=.084,To_Max=.612)
    plug(nt,rn,0,film,0);plug(nt,film,0,p,'Coat Weight')
    setin(p,'Coat Roughness',.183)
    n=layer(nt,rn.outputs[0],.00012,.238,-91,-1193,p.inputs['Normal'].links[0].from_socket)
    connect(nt,n,p,'Normal')
    def pt(y,z,d=0.):return V((.722+.012*cos(y*.6)-.06*(z-.42)+d,y,z))
    rng=random.Random(8321)
    # Screenprint abrasions and seal lines on the airframe.
    metal=mat('04  Cold');silver=mat('03  Hand')
    graphite=mat('01  Carbon')
    lit=[];dark=[];glow=[]
    for q in range(426):
        y=rng.uniform(-1.946,.692);z=rng.uniform(.17,.628)
        d=rng.uniform(.00022,.00056)
        if .28<z<.54 and -1.44<y<.27 and rng.random()<.27:d=.00032
        length=rng.uniform(.0009,.045);radius=rng.uniform(.19,.94)
        dd=rng.uniform(-.0024,.00142)
        pos=[(*pt(y+length*t,z+dd*t+.000183*sin(13*t+q),d),rr*radius) for t,rr in [(0,.043),(.24,1),(.63,.743),(1,.015)]]
        rng.choice([lit,dark,dark,glow]).append(pos)
    for ls,v,m in [(lit,.000214,metal),(dark,.000278,graphite),(glow,.000098,silver)]:
        scratch=chain('Enamel / hairline scuffs',ls,v,m,hunter,1)
        vis2(scratch,1,216)
    for i in range(27):
        y=-1.825+.095*i
        z=.585
        center=pt(y,z,.001)
        ring('Beaded fastener',center,.0067,.0067,0,.00047,graphite,hunter,17)
        disc('Rivet head',pt(y,z,.0037),(1,0,.054),.0047,.0018,metal,hunter,13,.00033)
        u,v=cos(i*2.341),sin(i*2.341)
        line('Nick',[pt(y+.0034*u*t,z+.0034*v*t,.00493) for t in [-1,1]],.00041,graphite,hunter,0)
    fluid=surface('Slipped rain   /   water film','425462',.08,.101,.81)
    p=fluid.node_tree.nodes.get('Principled BSDF')
    setin(p,'Transmission Weight',.92);setin(p,'IOR',1.332);setin(p,'Coat Roughness',.049)
    # Streaks have a leading bead and a pinching end. Water rides the aircraft,
    # with fast translucent spray and slowly shearing adhered beads.
    for band in range(4):
        segments=[]
        for j in range([1200,422,192,92][band]):
            cy=rng.uniform(-2.25,1.46);cz=rng.uniform(.196,.596)
            speed=(.19,.84,1.35,1.76)[band]
            length=rng.uniform(.00095,.012)*(.52+band*.87)
            thickness=rng.uniform(.000101,.00078)*(.95+.22*band)
            tilt=rng.uniform(-.13,.09)
            pts=[]
            onpaint=.28<cz<.55 and -1.481<cy<.31
            for t,w in [(-.078,.095),(.0,.74),(.053,1.344),(.171,.741),(.471,.312),(.772,.17),(1.,.007)]:
                z=cz+length*tilt*t
                d=.00028 if onpaint else .00012
                pts.append([*pt(cy-length*t,z,d+.23*thickness*w),thickness*w])
            segments.append(pts)
        be=chain('Wind-driven water on the ledger',segments,1.,fluid,hunter,1)
        be.visible_shadow=False;be.visible_diffuse=False;vis2(be,1,216)
        # Only the short spans translate. Larger scale flow is in the anisotropic coat.
        keys(be,'location',[(f,(0,-speed*v,-v*.016)) for f,v in [(1,0.),(85,.017),(160,.047),(216,.058)]])
    # Warm displaced light moving across cool metal.
    for nm,loc,target,tint,size,wd,cues in [
            ('Amber afterimage',(1.67,-1.62,.511),(.73,-1.055,.434),'ffb484',1.07,.069,[(1,8),(19,7),(44,2.1),(62,0),(215,0)]),
            ('Rain reflected in blue paint',(1.329,-.414,.768),(.729,-1.01,.406),'b7deff',1.36,.15,[(1,1.6),(15,10),(39,8),(67,2.1),(84,0.)]),
            ('Wake on the brow',(.938,.86,.211),(.737,-.272,.422),'86b9ff',1.51,.221,[(1,3),(9,4.7),(48,7.1),(68,3.),(82,0.)])]:
        l=light(nm,loc,target,0.,tint,size,hunter,width=wd)
        l.data.shape='ELLIPSE';keys(l.data,'energy',cues)
        keys(l,'location',[(1,loc),(41,V(loc)+V((.01,.563,.013))),(84,V(loc)+V((.113,1.263,.097)))])
    for s in group('Beaded fastener')+group('Rivet head')+group('Nick'):
        if s.parent==hunter and not s.animation_data:vis2(s,1,216)

def setup(S,hunter,a,p,info):
    active('21   LEDGER    |    Paint and rain')
    microtexture(S,hunter)
    import anima
    anima.performance(S,hunter)
    active('20   CAMERA    |    Long cut')
    macro=cam([
       (1,(1.207,-2.452,.626),(.731,-1.509,.513),85.,1.86,1.019),
       (17,(1.421,-2.092,.595),(.731,-1.325,.450),64.,4.36,1.064),
       (33,(1.723,-1.587,.508),(.73,-1.087,.423),66.,6.19,1.114),
       (54,(2.027,-.756,.576),(.738,-.775,.417),57.23,8.4,1.301),
       (72,(2.527,-.49,.631),(.738,-.603,.442),45.45,9.1,1.806),
       (85,(3.021,-.333,.803),(.738,-.524,.541),43.4,9.52,2.31)],
       'A   /   The ledger',hunter,7.3)
    keys(macro.data.dof,'aperture_fstop',[(1,3.6),(12,4.9),(35,6.1),(61,8.6),(84,10.8)])
    # Rear-quarter pivot across the pilot, the gold-white reflection leaves
    # the visor, the hunter flinches and looks up into empty space.
    silence=cam([
       (216,(1.428,1.64,1.146),(.026,.734,1.209),76.,7.,1.459),
       (241,(1.261,1.749,1.191),(.026,.766,1.242),83.,4.5,1.371),
       (262,(1.101,1.827,1.285),(.009,.831,1.257),83.,2.,1.336),
       (284,(.832,1.881,1.439),(.004,.816,1.305),79.,-.96,1.194),
       (301,(.773,1.857,1.52),(-.008,.782,1.357),74.,-3.85,1.189)],
       'C   /   Under glass',hunter,5.3)
    return macro,silence

