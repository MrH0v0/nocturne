"""Individual costume for the inverted actor. The luminous horizon is reflected
by the curved eye as the catchlight disappears behind the approaching hand."""
from edit import *
from passage import bank,lightset
from seat import visible
def suit(S,actor):
    active('37   WARDROBE    |    Contoured twill')
    initial=set(actor.children_recursive)
    graphite=mat('Seal   /   black fluoropolymer')
    edge=mat('Cuff   /   oil resistant')
    buckle=mat('Cuff   /   machined')
    leather=mat('Suit   |   welting')
    pad=mat('Suit   |   khaki')
    trim=mat('Suit   |   trim')
    bark=surface('Twill  /  petrol blue canvas','10191a',.039,.643,.039,pattern=(68.,'30373a',1.2),bump=(941,.351,.000613),sheen=.047)
    cord=surface('Twill  /  matte thread','242b2e',.041,.593,.036,pattern=(219.,'535a54'),bump=(1788,.28,.000311))
    worn=surface('Twill  /  muted rust thread','3b2118',.071,.58,.027,pattern=(155.,'914428'),bump=(1339,.187,.00048))
    for x in actor.children:
        if x.name.startswith(('Webbing','Piped edge')):
            x.animation_data_clear();x.hide_render=True;x.hide_viewport=True
        if x.name.startswith('Jacket'):
            x.data=x.data.copy()
            x.data.materials[0]=pad
    for h in (-1,1):
        # The top of each strap follows the shoulder, with a flexible,
        # wider foundation that disappears into the collar and the seat.
        course=np.asarray(smooth([
            (.216,-.369,-.291,.051,.18),(.236,-.246,-.208,.058,.12),(.227,-.146,-.154,.049,.109),
            (.236,-.084,-.144,.044,.122),(.237,-.024,-.147,.047,.182),(.227,.041,-.158,.045,.203),
            (.215,.105,-.189,.041,.183),(.197,.156,-.244,.043,.173),(.179,.195,-.327,.042,.08),
            (.171,.214,-.406,.04,.016),(.164,.196,-.467,.038,.012)],11))
        def web(t,u,layer=0.,flange=False):
            i=int(t*(len(course)-1))
            x,y,z,w,roll=np.array([np.interp(t*(len(course)-1),np.arange(len(course)),a) for a in course.T])
            v=V((0.,*(course[min(i+1,len(course)-1),1:3]-course[max(0,i-1),1:3]))).normalized()
            outward=V((0.,-v.z,v.y))
            lateral=V((h,0,0))
            av=roll*(1.+.37*sin(t*13.))
            off=layer+.0041*(1.-u*u)+.00143*cos(7.93*u+t*9.27)+.0011*sin(t*72.+5.15*u)
            off+=.00211*cos(t*37.1-u*4.612)*sin(pi*t)
            if flange:off=layer+.00263*cos(5.071*u+4.49*t)+.00391*sin(36.*t+u*3.81)-.0027*u*u
            return V((h*x,y,z))+outward*(off-av*u*w)+lateral*(u*w+.004*sin(t*7.19))
        times=np.linspace(0.,1.,113)
        for lo,hi,lift,flange,ma in [(-1.41,1.667,-.0114,True,pad),(-1.,1.,.0,False,bark)]:
            mesh=grid('Twill  /  quilted foundation' if flange else 'Twill  /  load tape',
                        [[web(t,u,lift,flange) for u in np.linspace(lo,hi,35)] for t in times],ma,actor,rev=h<0)
            thick=mesh.modifiers.new('Layered fabric','SOLIDIFY');thick.thickness=.0068 if flange else .0046
            for i,u in enumerate((lo,hi)):
                line('Twill  /  welt',[web(t,u,lift+.0006,flange) for t in times],.0027 if flange else .00141,leather,actor,1)
                chain('Twill  /  needle trail',[[web(t,u+(.141 if i==0 else -.141),lift+.00104,flange),
                     web(t+.0072,u+(.137 if i==0 else -.137),lift+.00104,flange)] for t in np.linspace(.051,.946,77)],.000556,trim if flange else cord,actor,1)
        # Thread geometry is resolved in grazing light at the tightest point.
        warp=[]
        for j in range(41):
            u=(j-20)*.039
            warp.append([web(t,u,.00038+.00035*sin(375*t+(j%2)*pi)) for t in times[9:94]])
        chain('Twill  /  long warp',warp,.000272,cord,actor,0)
        bars=[]
        for j in range(104):
            t=.118+j*.00612
            bars.append([web(t+.001*sin(u*9.),u,.00043+.00037*sin(u*83.+(j%2)*pi)) for u in np.linspace(-.796,.796,23)])
        chain('Twill  /  cross stitch',bars,.00016,leather,actor,0)
        for t in (.381,.544):
            strokes=[]
            for i in range(19):
                u=-.838+.089*i
                strokes.append([web(t,u,.00174),web(t+.011,u+.046,.00184),web(t,u+.096,.00152)])
            chain('Twill  /  locked seam',strokes,.000673,worn if t>.5 else trim,actor,1)
        # A rounded metal keeper and fabric retaining loop. Its shape follows
        # the strap tangent rather than being aligned to the camera.
        center=.46 if h>0 else .413
        def at(z,u,s=0.):
            return web(center+.037*z,u,.002+s)
        for v in [-1.,1.]:
            line('Twill  /  turned roller',[at(v,u,.0028) for u in np.linspace(-1.12,1.12,37)],.00455,buckle,actor,3)
            line('Twill  /  roller shadow',[at(v,u,.00751) for u in np.linspace(-.92,.92,37)],.00067,graphite,actor,1)
            path=[at(j,1.116*v,.0037) for j in np.linspace(-1.,1.,21)]
            line('Twill  /  buckle bridge',path,.00472,buckle,actor,3)
            for u in [-1.,1.]:
                x=at(u,v*1.12,.00332)
                ball('Twill  /  buckle return',x,(.00521,.00519,.00522),buckle,actor,n=18)
                disc('Twill  /  dimple',x+V((0.,.0013,.0041)),(0.,.323,.95),.00237,.00093,edge,actor,21,.00029)
        rows=[[at(v,u,.003+.005*sin((v+.521)*pi/.99)) for u in np.linspace(-1.067,1.067,23)] for v in np.linspace(-.491,.469,17)]
        m=grid('Twill  /  gathered loop',rows,graphite,actor,rev=h<0)
        m.modifiers.new('Fold','SOLIDIFY').thickness=.00256
        for i in [0,-1]:line('Twill  /  return hem',rows[i],.00164,mat('Suit   |   web'),actor,2)
        for j in (0,1):
            x=.115+j*.023
            pathway=[(h*x,-.289,-.154),(h*(x+.076),-.185,-.113),(h*(x+.14),-.094,-.134),
                     (h*(x+.148),.029,-.154),(h*(x+.158),.111,-.186),(h*(x+.176),.153,-.283)]
            silk('Twill  /  bound lead',pathway,.0071 if j==0 else .00461,graphite,actor)
    targets=[]
    for ob in set(actor.children_recursive)-initial:
        if ob.type in ('MESH','CURVE'):
            targets.append(ob)
            visible(ob,actor.get('costume')=='CN')
    link=lightset('the edge of the suit',targets)
    light1=bank('thread in the collar',actor,link,(-.291,.819,.56),(.013,.0,-.213),'b2d1ff',.508,.091,
        [(420,(.27,-.16,.0)),(484,(.014,-.024,.041)),(541,(-.051,.123,-.012))],
        [(420,0.),(435,.685),(456,1.29),(477,1.91),(491,1.663),(505,1.337),(521,1.811),(539,.839),(541,.0)],-43.)
    light1.visible_volume_scatter=False;light1.data.volume_factor=0.
def eyes(face):
    # Two highlights are specular reflections from thin, real rectangular sources
    # on the tear film. Neither is geometry painted on the pupil.
    for globe in group('Performance  /  Cornea',face.children_recursive):
        iris=next(k for k in globe.parent.children if k.name.startswith('Performance  /  Iris'))
        target=lightset('lacrimal glint',[globe,iris])
        for i in [0,1]:
            a=V((.024,.095,.023)) if i==0 else V((-.047,.11,.018))
            lamp=light('Inverted  /  high window',a,(0,.026,.0),0.,'fff9f0' if i==0 else 'ffc58e',.0146 if i==0 else .0097,globe.parent,width=.0066 if i==0 else .0043)
            lamp.light_linking.receiver_collection=target
            lamp.visible_diffuse=False;lamp.visible_shadow=False;lamp.visible_volume_scatter=False
            lamp.data.volume_factor=.0
            keys(lamp.data,'energy',[(f,v*(.338 if i==0 else .177)) for f,v in [(429,.0),(449,.47),(470,.76),(487,.953),(501,1.21),(510,1.073),(517,1.011),(522,.742),(526,.123),(533,.0)]])
            keys(lamp,'location',[(429,a+V((.014,.0,-.009))),(483,a+V((.0,.002,-.001))),(506,a+V((-.004,-.002,.002))),(531,a+V((-.01,-.004,.013)))])
    shader=get('Performance  /  Iris',face.children_recursive).active_material
    t=shader.node_tree
    hsv=next(n for n in t.nodes if n.type=='HUE_SAT')
    # Preserve the separation of a dark brown iris, lid shadow and pupil.
    setin(hsv,'Value',.932)
    setin(hsv,'Saturation',.88)
    fall=next(n for n in t.nodes if n.type=='MAP_RANGE' and abs(n.inputs['To Max'].default_value-.351)<.001)
    setin(fall,'To Max',.479)
    # A tired blue-grey sclera and a scattering brown iris, lit separately
    # from the gold band on the face shield. Preserve the black limbal ring.
    eye_mat=t.nodes.get('Principled BSDF')
    src=eye_mat.inputs['Base Color'].links[0].from_socket
    warm=node(t,'ShaderNodeGamma',322,-491,Gamma=.865)
    t.links.new(src,warm.inputs[0])
    dye=node(t,'ShaderNodeMixRGB',566,-413)
    dye.blend_type='MULTIPLY';setin(dye,0,1.)
    plug(t,warm,0,dye,1);setin(dye,2,(1.,.822,.632,1.))
    plug(t,dye,0,eye_mat,'Base Color')
    for lash in group('Acting  /  tapered lashes',face.children_recursive):
        lash.data.bevel_depth*=1.44
    for lid in group('Acting  /  wet margin',face.children_recursive):
        lid.data.bevel_depth*=1.31
    skin=get('Performance  /  epidermis',face.children_recursive).active_material
    live=skin.node_tree.nodes.get('Principled BSDF')
    setin(live,'Subsurface Weight',.099)
    setin(live,'Coat Weight',.079)
    setin(live,'Coat Roughness',.275)
    tc=get('Performance  /  Cornea',face.children_recursive).active_material.node_tree
    gleam=next(n for n in tc.nodes if n.type in {'BSDF_GLOSSY','BSDF_ANISOTROPIC'})
    setin(gleam,'Roughness',.047)
def setup(S,info):
    actor=next(o for o in S.objects if o.get('costume')=='CN')
    eyes(get('Pilot   ·   periorbital study',actor.children_recursive))
    suit(S,actor)
    info('new fittings',len(group('Twill  /  turned roller')),len(group('Inverted  /  high window')))
