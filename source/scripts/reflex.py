"""The observer, after the first eye contact. Physical extensions of the set
outside camera view, sampled as curved reflections with their own grazing light.
Only specular rays see these two articulated reflection doubles.
"""
from edit import *
def film_point(a,u):
    w=1.-.36*sin(a)**2
    return V((.196*sin(a),(.24-.045*u*u)*cos(a)+.002,.018+.099*u*w+.04*abs(sin(a))**3-.015*cos(1.9*a)))
def projected(camera,mount,a,u):
    p=film_point(a,u)
    dx=film_point(a+.0007,u)-film_point(a-.0007,u)
    dy=film_point(a,u+.0007)-film_point(a,u-.0007)
    normal=dy.cross(dx).normalized()
    view=mount.matrix_world.inverted()@camera.matrix_world.translation
    return p,(p-view).normalized().reflect(normal)
def specular_cutout(m,focus):
    # Reconstruct the previous specular vertex in world space. The outside
    # canopy sees the real sky. Only the visor sees the reflected gesture.
    nt=m.node_tree
    out=nt.nodes.get('Material Output')
    shader=out.inputs[0].links[0].from_socket
    g=node(nt,'ShaderNodeNewGeometry',-464,-853)
    rays=node(nt,'ShaderNodeLightPath',-491,-1373)
    scale=node(nt,'ShaderNodeVectorMath',-207,-875);scale.operation='SCALE'
    plug(nt,g,'Incoming',scale,0);plug(nt,rays,'Ray Length',scale,'Scale')
    prev=node(nt,'ShaderNodeVectorMath',11,-815);prev.operation='ADD'
    plug(nt,g,'Position',prev,0);plug(nt,scale,0,prev,1)
    dist=node(nt,'ShaderNodeVectorMath',231,-810);dist.operation='DISTANCE'
    plug(nt,prev,0,dist,0);keys(dist.inputs[1],'default_value',focus)
    da=node(nt,'ShaderNodeMapRange',455,-717,From_Min=.216,From_Max=.284,To_Min=1.,To_Max=.0)
    da.interpolation_type='SMOOTHERSTEP'
    plug(nt,dist,'Value',da,0)
    fade=node(nt,'ShaderNodeMath',671,-544);fade.operation='MULTIPLY';plug(nt,da,0,fade,0)
    keys(fade.inputs[1],'default_value',[(540,.0),(546,.065),(557,.139),(564,.334),(578,.826),(590,.932),(601,.974),(605,.943)])
    mix=node(nt,'ShaderNodeMixShader',881,91)
    tex=node(nt,'ShaderNodeBsdfTransparent',631,290)
    plug(nt,fade,0,mix,0);plug(nt,tex,0,mix,1);nt.links.new(shader,mix.inputs[2])
    plug(nt,mix,0,out,0);out.location=(1124,129)
def reflections(S,mount,turn):
    from passage import lightset
    active('30   OPTICS    |    A second, reflected gesture')
    proxies=[]
    amber=surface('Reflex  /  horn at sunset','23090d',.447,.211,.33,emit=('ff5426',.252),pattern=(18.6,'4d200f'))
    ivory=surface('Reflex  /  glowing edge','72412a',.375,.272,.23,emit=('ffe495',13.2),pattern=(19.7,'cdcba4'))
    bone=surface('Reflex  /  antler','402329',.313,.326,.13,emit=('ff9246',5.39),pattern=(11.3,'c95b2e'))
    focus=[]
    for f in range(539,609,3):
        S.frame_set(f)
        focus.append((f,mount.matrix_world@V((0.,.158,.017))))
    for m in (amber,ivory,bone):
        specular_cutout(m,focus)
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    for j,h in enumerate((-1.,1.)):
        # The wrist drifts down one side of the visor while the fingers curl
        # back into the amber just beyond the pupil.
        src=get('Hand '+str(2-j))
        base=anchor('Reflex  /  studio wrist',mount)
        gauntlet=anchor('Reflex  /  extremity',base)
        def double(ob,parent):
            for o in ob.children:
                if o.type=='EMPTY':
                    finger=anchor('Reflex  /  flexor',parent,o.location.copy())
                    i=int(o.name[7]) if 'Finger ' in o.name else 1
                    angle=(i-2.5)*h
                    keys(finger,'rotation_euler',[(f+i*.753+j*4.0,(R(1.2*angle),R(v+.88*i),R(angle*sep))) for f,v,sep in [(533,-11.,25.),(544,-2.,16.),(561,6.,10.),(580,2.,14.),(598,12.,7.),(609,18.,6.)]])
                    double(o,finger)
                elif o.type in ('MESH','CURVE'):
                    if any(sub in o.name for sub in ('pore','capillary fan','compression fold','folded edge','horn striations','membrane fold')):continue
                    q=obj('Reflex  /  '+o.name,o.data,parent)
                    q.matrix_basis=o.matrix_basis.copy()
                    if q.material_slots:
                        mi=ivory if any(s in o.name for s in ['dorsal ridge','free edge','long tendon','calcified lip','ungual','overlaid ligature']) else bone if any(s in o.name for s in ['overlapping scute','Thumb','Metacarpal']) else amber
                        q.material_slots[0].link='OBJECT';q.material_slots[0].material=mi
                    q.visible_shadow=False;q.visible_camera=False
                    q.visible_diffuse=False;q.visible_transmission=False
                    q.visible_glossy=True;q.visible_volume_scatter=False
                    vis2(q,541,604);proxies.append(q)
                    q.display_type='WIRE'
        double(src,gauntlet)
        previous=None
        for f in [539,544,550,557,564,570,576,582,589,596,602,607]:
            S.frame_set(f)
            k=ease((f-542.-j*5.)/60.)
            a=h*(.956-.389*k+.019*j)
            u=(.457-.387*k) if h<0 else (.629-.526*k)
            p,direction=projected(turn,mount,a,u)
            _,other=projected(turn,mount,a+.003,u)
            back=-direction
            up=back.cross(other-direction).normalized()
            right=up.cross(back).normalized()
            q=Matrix((right,up,back)).transposed().to_quaternion()
            if previous and q.dot(previous)<0:q.negate()
            previous=q.copy()
            base.rotation_mode='QUATERNION'
            key(base,'location',f,p+direction*(1.107-.134*k))
            key(base,'rotation_quaternion',f,q)
            ang=15.5+17.381*j-14.711*k
            key(gauntlet,'rotation_euler',f,(R(-4.),R(-5.+7.*k),R(ang+(180. if h>0 else 0.))))
            r=.631+.556*ease((k-.131)/.869)
            key(gauntlet,'scale',f,(r,r*1.111,r))
        # Only the varnish picks up this sliver of light. The beam does not
        # illuminate or cast shadows across the pilot's face or aircraft.
        recv=lightset('the ghost in the lens '+str(j),base.children_recursive)
        for side in (-1,1):
            l=light('Reflex  /  cinder',(-.557*h,1.41*side,.512),(-.56*h,0.,0.),0.,'ff9b55' if side==1 else 'ffd297',1.75,base,width=.48 if side==1 else .091)
            l.light_linking.receiver_collection=recv
            l.visible_shadow=False
            course=[(540,.0),(541,.193),(552,.43),(560,.714),(571,.556),(582,.986),(587,.838),(593,.706),(601,1.193),(604,1.019),(605,.0)]
            keys(l.data,'energy',[(f,v*(124. if side==1 else 129.)) for f,v in course])
    # Only the real visor is visible to the camera; each reflected limb has
    # a different projected size as it moves through the compound curve.
def brows(S,face):
    # Asymmetry arrives in the second reverse angle while the lid catches.
    for i,b in enumerate(group('Performance  /  eyebrow',face.children_recursive)):
        shear=1. if i==0 else -1.
        vals=[(504,.0),(539,.0),(544,.107),(554,-.153),(560,.49),(568,.962),(578,.846),(591,1.),(604,.923),(606,.673)]
        keys(b,'rotation_euler',[(f,(R(.7*v),R((1.621+shear*1.647)*v),R(-.011+v*.71))) for f,v in vals])
    # Fine hairs omit part of the brow at the inner and outer extrema.
    forms=group('Performance  /  eyebrow',face.children_recursive)
    for i,ob in enumerate(forms):
        q=1 if sum(v.co.x for v in ob.data.vertices)>0 else -1
        for group0 in ob.children:
            if group0.type!='CURVE':continue
            rng=random.Random(506+i*143)
            for sp in group0.data.splines:
                x=abs(sp.points[0].co.x)
                s1=ease((x-.008)/.024)*ease((.104-x)/.027)
                factor=.085+.903*s1
                f=rng.uniform(.6,1.27)
                x0=rng.uniform(-.00091,.000727);z0=rng.uniform(-.000744,.00086)
                for k,v in enumerate(sp.points):
                    w=k/max(1,len(sp.points)-1)
                    v.radius*=factor*f
                    v.co.x+=x0*q*w;v.co.z+=z0*w+.000559*w*sin(x*861.+i)
        # Tiny wayward hairs break the edge closest to the nose.
        rng=random.Random(91121+i*99)
        extra=[]
        verts=sorted(ob.data.vertices,key=lambda v:abs(v.co.x))
        for j in range(138):
            a=rng.choice(verts)
            if abs(a.co.x)>.079:continue
            point=a.co.copy()+V((q*rng.uniform(-.0019,.0024),.00059,rng.uniform(-.00062,.00084)))
            slope=mix(-.422,.84,ease((abs(point.x)-.018)/.041))
            size=rng.uniform(.0024,.006)
            pts=[]
            for w in [0.,.19,.42,.61,.88,1.]:
                pos=point+V((q*(.532+slope)*w,.223*sin(w*pi),(.52-slope)*w-.312*w*w))*size
                pts.append((*pos,.009+(1.-w*w)*rng.uniform(.36,1.074)))
            extra.append(pts)
        q1=chain('Sweat  /  tertiary brow',extra,.000092,mat('Cilia  /  honey'),ob,1);vis2(q1,541,604)
def sweat(S,face):
    # Local sweat catches the warm flash at the temple and on the bridge.
    from mathutils.bvhtree import BVHTree
    epi=get('Performance  /  epidermis',face.children_recursive)
    p=epi.parent
    wet=glass('Sweat   /   on the verge','fff8e9',.363,.124,.041)
    skin=mat('Complexion   /   warm')
    v=epi.data
    bvh=BVHTree.FromPolygons([i.co for i in v.vertices],[tuple(f.vertices) for f in v.polygons])
    rng=random.Random(74916)
    for h in [-1,1]:
        for i in range(21):
            u=rng.uniform(.071,.093) if i>7 else rng.uniform(.003,.019)
            z=rng.uniform(-.012,.026) if i>7 else rng.uniform(-.019,.009)
            pt,normal,_,_=bvh.ray_cast(V((h*u,.119,z)),V((0.,-1.,0.)))
            if pt is None:continue
            if normal.y<0.:normal=-normal
            r=.000149+rng.random()**3*.000867
            center=pt+normal*r*.05
            o=ball('Sweat  /  bead',center,(r,.67*r,1.26*r),wet,p,n=12)
            o.visible_shadow=False
            vis2(o,541,604)
    # The soft cool edge around the cloth does not stay stationary in the cut.
    l=light('Sweat  /  cool oblique source',(.143,.09,.045),(.046,.012,.002),0.,'b8d8ff',.045,face,width=.019)
    l.visible_glossy=True;l.visible_shadow=False
    from passage import lightset
    l.light_linking.receiver_collection=lightset('temple',p.children_recursive)
    keys(l.data,'energy',[(540,0.),(541,.011),(550,.027),(560,.051),(572,.046),(580,.058),(591,.042),(603,.066),(605,.0)])
def setup(S,turn):
    mount=get('Helmet',get('Hunter · lead').children_recursive)
    face=get('Pilot   ·   periorbital study',mount.children)
    reflections(S,mount,turn)
    brows(S,face)
    sweat(S,face)
