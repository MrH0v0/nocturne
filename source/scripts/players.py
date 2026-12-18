"""All parts local to a head. Two jointed eyes with independent corneas, lid and brow performance.
Photographic UVs, captured normals, shaped mask, custom visor and textile contact line.
The source/cast files contain adapted face and equipment panels only. See the credits.
"""
from edit import *
import microacting
from finish import connect,layer,calc,op
CAST=ROOT/'cast'
def image(t,file,x,y,linear=False):
    im=bpy.data.images.load(str(CAST/file),check_existing=True)
    if linear:im.colorspace_settings.name='Non-Color'
    nd=node(t,'ShaderNodeTexImage',x,y);nd.image=im;nd.interpolation='Cubic'
    return nd
def stitch(pack,tag,label,mt,p,xyz=None,part=None):
    xyz=pack[tag+'_xyz'] if xyz is None else xyz
    nums=pack[tag+'_num']
    loops=pack[tag+'_v'];tex=pack[tag+'_tex']
    fs=np.split(loops,np.cumsum(nums)[:-1])
    if part is not None:
        tex=tex[np.repeat(part,nums)]
        fs=[f for f,k in zip(fs,part) if k]
    o=geo(label,xyz.tolist(),[f.tolist() for f in fs],mt,p)
    uv=o.data.uv_layers.new(name='Hand fitted');uv.data.foreach_set('uv',np.ascontiguousarray(tex,dtype='f').ravel())
    o.data.update()
    return o
def retired(o):
    o.animation_data_clear();o.hide_render=True;o.hide_viewport=True
def grade_img(t,img,tint,x=-326,y=274,f=1):
    m=node(t,'ShaderNodeMixRGB',x,y);m.blend_type='MULTIPLY';setin(m,0,f);setin(m,2,col(tint));plug(t,img,0,m,1)
    return m
def make_mask_mat(tag):
    name='Fittings   /   '+tag
    if bpy.data.materials.get(name):return bpy.data.materials.get(name)
    m=surface(name,'283946',0.,.366,.041);t=m.node_tree;b=t.nodes.get('Principled BSDF')
    prefix='FlightHelmet_Materials_'+tag+'_'
    color=image(t,prefix+'BaseColor.png',-1410,532)
    tint={'RubberWoodMat':'a2b1bb','MetalPartsMat':'c8cdd2','LeatherPartsMat':'9badc8'}[tag]
    dyed=grade_img(t,color,tint,-898,583)
    orm=image(t,prefix+'OcclusionRoughMetal.png',-1410,126,True)
    channels0=node(t,'ShaderNodeSeparateColor',-965,124)
    plug(t,orm,0,channels0,0)
    m0=node(t,'ShaderNodeMixRGB',-471,488);m0.blend_type='MULTIPLY';setin(m0,0,.7)
    plug(t,dyed,0,m0,1);plug(t,channels0,0,m0,2);plug(t,m0,0,b,0)
    rough=node(t,'ShaderNodeMapRange',-413,184,From_Min=.05,From_Max=.94,To_Min=.193,To_Max=.716)
    plug(t,channels0,1,rough,0);plug(t,rough,0,b,'Roughness');plug(t,channels0,2,b,'Metallic')
    n=image(t,prefix+'Normal.png',-1382,-269,True)
    n0=node(t,'ShaderNodeNormalMap',-889,-247,Strength=1.04)
    plug(t,n,0,n0,1)
    grain=node(t,'ShaderNodeTexNoise',-859,-671,Scale=951.,Detail=3.4,Roughness=.62)
    tx=node(t,'ShaderNodeTexCoord',-1287,-725);plug(t,tx,'Object',grain,0)
    norm=layer(t,grain.outputs[0],.000171,.21,-425,-222,n0.outputs[0])
    connect(t,norm,b,'Normal')
    return m
def airgear(mount):
    original=list(mount.children)
    for o in original:
        if o.name.startswith(('Oxygen mask','Mask armour','Louvre','Breath coupling','Bayonet','Mask strap','Clamp','Cam buckle eyelet','Visor rail')):
            retired(o)
    pack=np.load(CAST/'costume.npz')
    for tag,title in [('RubberWoodMat','Breath  /  folded rubber'),('MetalPartsMat','Breath  /  tension clips'),('LeatherPartsMat','Breath  /  suede harness')]:
        m=make_mask_mat(tag)
        fitted=pack[tag+'_xyz'].copy()
        if tag=='RubberWoodMat':
            delta=np.clip((abs(fitted[:,0])-.122)/.056,0.,1.)
            fitted[:,2]+=.032*delta
            fitted[:,1]-=.024*delta
        suit=stitch(pack,tag,title,m,mount,fitted)
        normal=pack[tag+'_norm']
        normal/=np.linalg.norm(normal,axis=1)[:,None]
        suit.data.normals_split_custom_set_from_vertices(normal.tolist())
    black=mat('Cuff   /   oil resistant') if bpy.data.materials.get('Cuff   /   oil resistant') else surface('Cuff   /   oil resistant','0b0f11',.081,.541,.016,pattern=(116,'2b3131'),bump=(1017,.328,.00029))
    steel=mat('Cuff   /   machined') if bpy.data.materials.get('Cuff   /   machined') else surface('Cuff   /   machined','3b4445',.746,.337,.03,pattern=(348,'888986'),bump=(927,.184,.00011))
    # An articulated union, filleted band, groove, and flexible annulus.
    axis=V((.113,.381,-.918)).normalized();cu=V((.003,.275,-.166))
    for s,r,w,mt in [(-.016,.035,.024,black),(-.0035,.0382,.011,steel),(.008,.0367,.013,black),(.015,.0364,.003,steel),(.021,.0348,.012,black)]:
        disc('Return  /  hose collar',cu+s*axis,axis,r,w,mt,mount,68,.00081)
    for k in range(3):
        tangent=axis.orthogonal().normalized();normal=axis.cross(tangent)
        line('Return  /  elastomer',[cu+axis*(.026+.0056*k)+.035*(tangent*cos(t)+normal*sin(t)) for t in np.linspace(0,tau,61,endpoint=False)],.00138,black,mount,2,True)
    for o in original:
        if o.name.startswith(('Composite shell','Hood','Raked ear shell')):subdiv(o,1)
    fittings(mount,black,steel)
    pack.close()
    return black,steel
def shield(mount,outer,black,steel):
    # Two distinct optical interfaces. Keep the interior nearly clear to avoid double imaging.
    coat=glass('Optical   /   film behind laminate','f5fafb',.092,.043,.016)
    dark=surface('Optical   /   paint on edge','141e24',.205,.271,.073,pattern=(222,'33383b'),bump=(962,.151,.00016))
    subdiv(outer,2)
    outer.data.materials.append(coat);outer.data.materials.append(dark)
    mod=outer.modifiers.new('Sandwiched lens   /   cross section','SOLIDIFY');mod.thickness=.0026
    mod.offset=-1.;mod.material_offset=1;mod.material_offset_rim=2
    def face(t,a,l=.006):
        x=sin(a)*(.190+l);w=1-.36*abs(sin(a))**2
        z=.018+.099*t*w+.04*abs(sin(a))**3-.015*cos(a*1.9)
        return V((x,cos(a)*(.234+l-.045*t*t)+.002,z))
    for h in (-1,1):
        angles=np.linspace(-1.32,1.32,174)
        edges=[]
        for level,r,mi,lift in [(.989,.0024,dark,.007),(1.014,.0042,black,.007),(1.054,.0013,steel,.012),(1.076,.0037,black,.013)]:
            line('Return  /  bevel and lamination',[face(h*level,t,lift) for t in angles],r,mi,mount,2)
        rows=[[face(h*q,t,.0075+(.009*ease((q-1.)/.168))) for t in angles] for q in np.linspace(.984,1.169,8)]
        grid('Return  /  weather strip',rows,black,mount,rev=h>0)
        for i in range(7,165,4):
            a=angles[i]
            if .31<abs(a)<1.02 and i%8==3:
                edges.append([face(h*1.11,a+.012*t,.016) for t in [.0,.45,1.]])
        chain('Return  /  edge ticks',edges,.00042,steel,mount,1)
        rows=[[face(q,h*t,.006+.003*ease((t-1.28)/.136)) for t in np.linspace(1.278,1.425,15)] for q in np.linspace(-1.064,1.066,72)]
        grid('Return  /  rim',rows,black,mount,rev=h>0)
        for i in [2,10,14]:
            line('Return  /  cam track',[row[i] for row in rows],.0024 if i!=10 else .0011,dark if i!=10 else steel,mount)
    for o in list(mount.children):
        if o.name.startswith('Rubber lip'):retired(o)
def epidermis(above):
    skin=surface('Complexion   /   warm', 'a86955',0,.454,.012,sss=.224)
    t=skin.node_tree;b=t.nodes.get('Principled BSDF')
    setin(b,'Subsurface Radius',(1.,.43,.237));setin(b,'Subsurface Scale',.0049)
    setin(b,'Specular IOR Level',.342)
    img=image(t,'young_lightskinned_male_diffuse3.png' if above else 'middleage_lightskinned_male_diffuse.png',-1610,756)
    grade=grade_img(t,img,'ffebdb' if above else 'ffeadc',-1149,742)
    tx=node(t,'ShaderNodeTexCoord',-1574,-152)
    dirt=node(t,'ShaderNodeTexNoise',-1125,261,Scale=136.,Detail=4.2,Roughness=.712,Distortion=.253)
    plug(t,tx,'Object',dirt,0)
    rr=ramp(t,-797,460,[(.21,'945a52'),(.68,'fff4ed')]);plug(t,dirt,0,rr,0)
    mottled=node(t,'ShaderNodeMixRGB',-427,552);mottled.blend_type='MULTIPLY';setin(mottled,0,.315)
    plug(t,grade,0,mottled,1);plug(t,rr,0,mottled,2);plug(t,mottled,0,b,'Base Color')
    rough=node(t,'ShaderNodeMapRange',-399,172,From_Min=.238,From_Max=.734,To_Min=.327,To_Max=.61)
    plug(t,dirt,0,rough,0);plug(t,rough,0,b,'Roughness')
    pore=node(t,'ShaderNodeTexVoronoi',-1129,-254,Scale=882.,Randomness=.93);plug(t,tx,'Object',pore,'Vector')
    micro=node(t,'ShaderNodeTexNoise',-1107,-776,Scale=1992.,Detail=3.9,Roughness=.623);plug(t,tx,'Object',micro,0)
    microacting.paint_skin(skin,pore,micro,dirt,mottled)
    microacting.creases(skin,above)
    return skin
def browmat():
    m=surface('Brows   /   sable','231917',0.,.56,.01)
    t=m.node_tree;b=t.nodes.get('Principled BSDF')
    tr=image(t,'eyebrow001.png',-831,399)
    connect(t,calc(t,tr.outputs[1],.673,.0,-441,0),b,'Alpha')
    return m
def eyeball(above):
    m=surface('Eye   /   iris and sclera','a06749',0.,.396,.031,sss=.033)
    t=m.node_tree;b=t.nodes.get('Principled BSDF')
    tr=image(t,'brown_eye.png' if above else 'bluegreen_eye.png',-1214,417)
    # Retain the dark limbal ring. The clipped white of the eye must stay warm in blue light.
    s=node(t,'ShaderNodeHueSaturation',-843,439,Saturation=.812 if above else .743,Value=.76 if above else .562)
    plug(t,tr,0,s,'Color')
    dye=grade_img(t,s,'fff7f1' if above else 'ffd3b3')
    # Occlusion from the upper lid tracks the eye, including the roll towards the figure.
    tc=node(t,'ShaderNodeTexCoord',-1257,-397)
    sep=node(t,'ShaderNodeSeparateXYZ',-955,-370);plug(t,tc,'Object',sep,0)
    fall=node(t,'ShaderNodeMapRange',-704,-349,From_Min=-.0087,From_Max=.0095,To_Min=1.045,To_Max=.351)
    plug(t,sep,'Z',fall,0)
    mul=node(t,'ShaderNodeMixRGB',-21,-147);mul.blend_type='MULTIPLY';setin(mul,0,.964)
    plug(t,dye,0,mul,1);plug(t,fall,0,mul,2);plug(t,mul,0,b,0)
    setin(b,'Specular IOR Level',.127)
    return m
def has_lid(v):
    x,y,z=v
    u=abs(x);q=(u-.052)/.0248
    margin=.0033-.0041*q*q+.00148*q
    width=max(0.,1.-q*q)
    t=ease((y-.014)/.009)
    gate=ease((z-margin+.0056)/.0034)*ease((.023-z)/.016)
    return width**.693*gate*t
def eyeact(face,mount,above=False):
    for ob in list(face.children_recursive):
        if ob.type in ('MESH','CURVE'):retired(ob)
    if above:
        rem=next((o for o in list(mount.children) if o.name.startswith('Face seal')),None)
        if rem:retired(rem)
    pack=np.load(CAST/('face_asian.npz' if above else 'face_caucasian.npz'))
    p=anchor('Inner   /   cheek and tear line',face,(0,-.0175,.005))
    skin=epidermis(above)
    # Recess the nose inside the mask without distorting the orbital rims or cheeks.
    v=pack['head_xyz'].copy()
    v[:,1]-=np.logaddexp(0.,(v[:,1]-.051)*343.)/343.
    weights=np.array([has_lid(pt) for pt in v])
    v[:,2]+=weights*(.0016 if above else .00312)
    v[:,1]-=.056*np.clip((-v[:,2]-.016)/.043,0.,1.)**2
    first=np.clip((v[:,2]-.023)/.041,0.,1.)
    v[:,1]-=.049*first*first*(3.-2.*first)
    v[:,1]-=.037*np.clip((np.abs(v[:,0])-.082)/.033,0.,1.)**1.62
    facegeo=stitch(pack,'head','Performance  /  epidermis',skin,p,v)
    subdiv(facegeo,2)
    facegeo.shape_key_add(name='Rest')
    blink=facegeo.shape_key_add(name='Lids · compression')
    tension=facegeo.shape_key_add(name='Tension · levator')
    brow_raise=facegeo.shape_key_add(name='Surprise · brow')
    for j,((x,y,z),w) in enumerate(zip(v,weights)):
        blink.data[j].co+=V((0,.00213*w,-(.01362 if above else .02297)*w))
        tension.data[j].co+=V((0,-.00027*w,.0037*w))
        brow_raise.data[j].co.z+=.0048*ease((z-.006)/.011)*ease((.067-z)/.036)*ease((y+.004)/.019)
    blinkact=[(450,.085),(476,.0),(506,.023),(516,.124),(535,.277)] if above else [
         (215,.073),(234,.033),(247,0.),(249,.752),(250,.99),(251,.83),(254,.0),(292,.099),(304,.13),(539,.115),(550,.06),(553,.839),(554,.7),(556,.031),(562,.0),(594,.0),(604,.13)]
    lookact=[(445,.53),(461,.83),(502,.68),(535,.26)] if above else [(217,.02),(239,.067),(253,.02),(273,.473),(299,.287),(540,.197),(555,.073),(561,.791),(568,.789),(576,.861),(594,.908),(605,.546)]
    keys(blink,'value',blinkact);keys(tension,'value',lookact)
    expression=[(440,.118),(463,.36),(529,.0)] if above else [(217,.067),(253,0.),(263,.36),(297,.31),(540,.42),(553,.024),(568,.865),(583,.94),(602,.562)]
    keys(brow_raise,'value',expression)
    bm=browmat()
    iris=eyeball(above)
    horn=glass('Eye  /  clear corneal cap','fffcf8',.243,.079,.036)
    for h in (-1,1):
        bp=pack['brow'+str(h)+'_xyz'].copy()
        bp[:,1]-=.037*np.clip((np.abs(bp[:,0])-.082)/.033,0.,1.)**1.62
        brow=stitch(pack,'brow'+str(h),'Performance  /  eyebrow',bm,p,bp);subdiv(brow,2)
        keys(brow,'location',[(f,(0,.00069,.0046*w)) for f,w in expression])
        microacting.dress_lids(v,weights,h,p,above,expression,blinkact,lookact,brow,bp)
        orb='eye'+str(h);pts=pack[orb+'_xyz']
        start=np.array((h*.0515,.002,.0))
        pivot=anchor('Performance  /  visual axis',p,start)
        fuv=pack[orb+'_tex'];ix=pack[orb+'_v']
        # Each eye has a second UV island for the transparent, curved cap.
        # Both sides share the same UV swatch in the lower right corner.
        first=np.r_[0,np.cumsum(pack[orb+'_num'])[:-1]]
        clear=(fuv[first,0]>.861)&(fuv[first,1]<.144)
        assert clear.sum()>132,(orb,clear.sum())
        for nm,ma,k in [('Iris',iris,~clear),('Cornea',horn,clear)]:
            ob=stitch(pack,orb,'Performance  /  '+nm,ma,pivot,pts-start,k)
            if nm=='Cornea':ob.visible_shadow=False
            subdiv(ob,2)
        if above:
            looks=[(434,6.,-11.),(453,7.,-8.),(459,4.,-4.),(476,4.,-3.),(479,6.3,2.),(498,6.1,2.5),(501,10.7,-.14),(516,11.6,.34),(524,12.9,.6),(536,9.6,-1.1)]
        else:
            looks=[(1,2.,0.),(216,2.,0.),(225,2.5,1.3),(229,1.,-14.),(247,.9,-12.),(254,3.,-8.),(257,7.,3.),(274,7.,2.),(277,11.,-1.6),(298,7.,-1.7),(540,3.2,-3.9),(553,4.,-3.2),(557,8.,4.),(566,7.4,3.),(572,6.7,2.),(586,6.9,2.6),(593,8.,2.),(601,9.,3.1)]
        keys(pivot,'rotation_euler',[(f,(R(el),0.,R(az+h*1.36))) for f,el,az in looks])
    pack.close()
    # A pressed cloth hood folds around the facial opening, leaving the lids free to move.
    microacting.lighting(face,above)
    fabric=surface('Inner  /  flame coloured cloth','0b1015',.016,.683,.024,pattern=(116,'222527'),bump=(839,.304,.00041),sheen=.132)
    edging=surface('Inner  /  seam tape','101116',.015,.517,.073,pattern=(236,'353339'),bump=(739,.305,.000184))
    def lip(t,u,d=0.):
        a=math.copysign(abs(cos(t))**.717,cos(t));b=math.copysign(abs(sin(t))**.77,sin(t))
        x=(.099+.073*u)*a
        z=(.038 if b>0 else .037)*b+.005+(.098 if b>0 else .094)*b*u
        y=.055-.033*(abs(a)**2.42)-.006*b*b-.063*u**1.24+d
        y-=.011*max(0.,-b)
        y-=.016*max(0.,abs(a)-.4)*max(0.,-b)
        y-=.064*(abs(a)**3)*u
        y-=.023*max(0.,-b)*u
        return V((x,y,z))
    aa=np.linspace(0,tau,189,endpoint=False)
    rows=[[lip(t,u) for t in aa] for u in np.linspace(0.,1.,24)]
    grid('Inner  /  cowl',rows,fabric,p,True)
    for a,r in [(.0,.00438),(.064,.00147),(.125,.00063)]:
        line('Inner  /  folded seam',[lip(t,a,.00071) for t in aa],r,edging,p,2,True)
    chain('Inner  /  needle thread',[[lip(t,.098,.0007),lip(t+.033,.098,.0007)] for t in aa[::2]],.000284,edging,p,1)
def install(S,mount,far,face,above,outer,outerfar):
    active('23   PORTRAIT    |    Wardrobe and expression')
    for cap,fa,lens,is_cn in [(mount,face,outer,False),(get('Helmet',far.children_recursive),above,outerfar,True),(get('Helmet',get('Hunter · second').children_recursive),None,None,False)]:
        before=set(S.objects)
        g,s=airgear(cap)
        if fa:
            eyeact(fa,cap,is_cn)
            shield(cap,lens,g,s)
        for ob in set(S.objects)-before:
            if ob.type not in ('MESH','CURVE','LIGHT'):continue
            if is_cn:
                for tag in ['hide_render','hide_viewport']:keys(ob,tag,[(1,True),(301,False),(641,True),(853,False)])
            else:vis2(ob,1,852)

def fittings(mount,black,steel):
    seam=surface('Seal   /   black fluoropolymer','1e2426',.18,.463,.069,pattern=(283,'383e45'),bump=(993,.422,.00033))
    textile=mat('Suit   |   web')
    stain=mat('Suit   |   trim')
    ink=surface('Fittings   /   matte bone','8e9085',.3,.481,.021)
    direct=surface('Fittings   /   aged amber','6e4921',.29,.328,.057,pattern=(169,'c58951'),bump=(412,.233,.00017))
    for h in (-1,1):
        # The webbing wraps a turned friction bar and sinks into a recess of the helmet.
        def edge(t,u,off=0.):
            x=.089+.097*t+.01*sin(pi*t)
            y=.216-.173*t-.009*t*t+.016*sin(t*pi)
            z=-.091+.052*t-.013*sin(t*pi)
            press=.0024*(1.-u*u)+.0013*sin(2*pi*t)*cos(u*5.)+.0024*sin(12*t)-.001*cos(t*44.+2.*u)
            return V((h*(x+press+off),y+press*.63+off*.44+u*.005,z+u*(.018-.005*t)))
        rows=[[edge(t,u) for u in np.linspace(-1,1,15)] for t in np.linspace(0,1,53)]
        band=grid('Mask  /  woven tensioner',rows,textile,mount,rev=h>0)
        band.modifiers.new('Woven backing','SOLIDIFY').thickness=.0038
        for u in (-1.,1.):
            line('Mask  /  selvedge',[edge(t,u,.0005) for t in np.linspace(0,1,53)],.00141,seam,mount,1)
            chain('Mask  /  whipstitch',[[edge(t,u*.76,.001),edge(t+.017,u*.76,.001)] for t in np.linspace(.04,.951,32)],.00041,stain,mount,1)
        for t in [.16,.298,.847]:
            line('Mask  /  friction bar',[edge(t,u,.004) for u in [-1.24,1.24]],.0026,steel,mount,3)
        for u in [-1.231,1.231]:
            line('Mask  /  return loop',[edge(t,u,.004) for t in np.linspace(.16,.298,10)],.00283,steel,mount,3)
        axis=V((h,.32,0.)).normalized();cp=V((h*.179,.057,-.042))
        for high,r,dep,mt in [(0,.023,.025,black),(.014,.0176,.006,seam),(.019,.0091,.005,steel),(.022,.004,.002,black)]:
            disc('Mask  /  cheek anchor',cp+axis*high,axis,r,dep,mt,mount,40,.0007)
        # Tapered nose guards and a dark inset grille conform to the mask casting.
        arr=[(.002,.246,-.014,.003),(.018,.266,-.026,.007),(.031,.278,-.04,.009),(.04,.284,-.053,.008),(.056,.278,-.071,.009),(.067,.272,-.092,.006),(.069,.26,-.109,.003)]
        lip=[(h*x,y,z,r,.0037) for x,y,z,r in arr]
        tube('Mask  /  moulding',lip,seam,mount,n=21,d=6,axis=(1.,0.,0.))
        line('Mask  /  relief cut',[V((h*x,y+.00364,z)) for x,y,z,r in arr],.00081,black,mount,2)
        axis=V((h*.52,.82,.25)).normalized()
        for x,y,z,r in [(.039,.286,-.051,.0049),(.064,.275,-.089,.004)]:
            c=V((x*h,y,z))
            for off,mt,a in [(0.,black,1.23),(.0014,steel,1.),(.0022,seam,.411)]:
                disc('Mask  /  inset fastener',c+axis*off,axis,r*a,.0016,mt,mount,27,.00023)
        # Etched alignment scales around the pivot, broken up by the two knurled rings.
        marks=[]
        for i in range(43):
            a=-.74+i*.087
            r0=.02645 if i%5 else .02477
            marks.append([(h*.2072,.054+cos(a)*r,.047+sin(a)*r) for r in (r0,.0301)])
        chain('Pivot  /  witness ticks',marks,.000376,stain,mount,1)
        knurl=[]
        for i in range(64):
            a=tau*i/64.
            knurl.append([(h*x,.054+.02389*cos(a),.047+.02389*sin(a)) for x in (.195,.207)])
        chain('Pivot  /  knurling',knurl,.00064,steel,mount,1)
        for r in (.024,.0166):
            ring('Pivot  /  gasket',(h*.2073,.054,.047),r,r,0,.000776,black,mount,67)
        for off,r,mi in [(.223,.00532,seam),(.224,.00374,direct),(.225,.0022,black)]:
            disc('Pivot  /  concentric',(.0+h*off,.054,.047),(1,0,0),r,.0019,mi,mount,24,.000267)
    # Blackened metal cup. Several concentric lips and a recessed breather catch different reflections.
    d=V((0.,.941,.34)).normalized();cp=V((0,.300,-.090))
    side=V((1.,0.,0.));up=side.cross(d)
    for z,r,w,mt in [(-.0027,.0334,.021,seam),(.0075,.0307,.0041,black),(.009,.0273,.0035,steel),(.0113,.0257,.0042,seam),(.0137,.0231,.0021,black)]:
        disc('Breath  /  machined cup',cp+d*z,d,r,w,mt,mount,80,.00093)
    vents=[]
    for r,n0 in [(.0194,16),(.011,9)]:
        for i in range(n0):
            t=i*tau/n0+.117
            vents.append([cp+d*.0149+r*(cos(a)*side+sin(a)*up) for a in np.linspace(t,t+tau/n0*.644,8)])
    chain('Breath  /  vanes',vents,.00119,seam,mount,1)
    disc('Breath  /  centre',cp+d*.015,d,.006,.003,seam,mount,43,.00048)
    disc('Breath  /  stud',cp+d*.016,d,.00275,.002,steel,mount,23,.000447)
    microacting.shroud(mount,seam,steel,black,stain)

