"""3D weather, optical response, water on the glass and art-directed condensate."""
from studio import *
def world_pt(cam,u,v,d):
    f=18/cam.data.lens
    return cam.matrix_world@V((u*d*f,v*d*f,-d))
def streak_material(tint,energy,alpha,name):
    m,t,out=newmat(name);m.diffuse_color=col(tint)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    n=node(t,'ShaderNodeEmission',-80,11,Color=col(tint),Strength=energy)
    h=node(t,'ShaderNodeBsdfTransparent',-80,188)
    mixn=node(t,'ShaderNodeMixShader',220,166)
    plug(t,h,0,mixn,1);plug(t,n,0,mixn,2);setin(mixn,0,alpha);plug(t,mixn,0,out,0)
    return m,n
def no_reflect(o):
    o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;o.visible_transmission=False
def flash(S,cam,ref,points,power,age,seed):
    S.frame_set(ref)
    rng=random.Random(seed)
    a=streak_material('c1dcff',power,.85,'Lightning · '+str(ref))
    b=streak_material('b6d8ff',power*.21,.54,'Branches · '+str(ref))
    vs=[world_pt(cam,*pt) for pt in points]
    def div(v0,v1,r,n,decay):
        if n==0:return [v0,v1]
        mid=(v0+v1)*.5+(v0-v1).length*r*V((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1)))
        return div(v0,mid,r*decay,n-1,decay)[:-1]+div(mid,v1,r*decay,n-1,decay)
    core=[];lateral=[]
    for i in range(len(vs)-1):
        v=div(vs[i],vs[i+1],.134,6,.94)
        pts=[]
        for j,co in enumerate(v):
            u=(i+j/(len(v)-1))/(len(vs)-1)
            pts.append((*co,rng.uniform(.6,1.05)*(.14+.93*sin(pi*u)**.61)))
        core.append(pts)
        for j in [9,27,36,54]:
            if rng.random()<.27:continue
            start=v[j]
            direction=(v[j+8]-start).normalized()
            length=(v[0]-v[-1]).length*rng.uniform(.26,.78)
            strand=div(start,start+length*(direction*.82+V((rng.uniform(-.73,.72),rng.uniform(-.81,.73),rng.uniform(-.63,.61)))),.17,5,.94)
            lateral.append([(*co,rng.uniform(.75,1.31)*(1-jj/33)**.72) for jj,co in enumerate(strand)])
            for jj in [5,11,23]:
                branch=div(strand[jj],strand[jj]+V((rng.uniform(-.24,.24),rng.uniform(-.25,.25),rng.uniform(-.24,.24)))*length,.163,4,.87)
                lateral.append([(*co,.48*(1-z/17)**1.47) for z,co in enumerate(branch)])
    fw=points[0][-1]*18/cam.data.lens
    for groups,r,(mat,n) in [(core,.00189*fw,a),(lateral,.00068*fw,b)]:
        o=chain('Leader   ·   %03d'%ref,groups,r,mat,None,1);no_reflect(o)
        vis(o,age[0][0],age[-1][0]);setin(n,'Strength',power*(1 if mat==a[0] else .22))
        factor=next(x for x in mat.node_tree.nodes if x.type=='MIX_SHADER').inputs[0]
        keys(factor,'default_value',[(f,(.85 if mat==a[0] else .54)*min(1.,w)) for f,w in age])
def shower(S,cam,start,end,focus,angle,seed):
    S.frame_set(focus)
    rng=random.Random(seed)
    for j,(mx,dep,wx,lo,tint,energy,alpha) in enumerate([
        (184,5.83,.00045,.107,'c0e0ff',1.64,.242),
        (86,2.67,.00059,.118,'bfd9fb',2.61,.245),
        (34,1.362,.00087,.147,'ceeaff',3.13,.211)]):
        if start==1:dep*=.328
        mat,n=streak_material(tint,energy,alpha,'Shutter streaks')
        if start!=1:
            keys(n.inputs['Color'],'default_value',[(38,col(tint)),(68,col(tint)),(79,col('ffb373')),(97,col('ffdb9d')),(101,col(tint))])
        dist=dep*18/cam.data.lens
        for layer in range(3):
            groups=[]
            slide=.019*(j+1)*rng.uniform(.72,1.12)
            vec=V((cos(angle),sin(angle),.08))
            for k in range(mx):
                x=rng.uniform(-2.,2.);y=rng.uniform(-1.9,1.9)
                z=rng.uniform(.781,1.29)
                origin=V((x*dist,y*dist,-z*dep))
                delta=V((vec.x+(.036*x),vec.y+.043*y,vec.z))*dist*rng.uniform(.14,1.26)*lo
                rad=rng.uniform(.141,.84)
                groups.append([(*origin,rad*.078),(*(origin+delta*.071),rad*.713),(*(origin+delta*.51),rad),(*(origin+delta),rad*.023)])
            o=chain('Rain   ·   depth %d band %d'%(j,layer),groups,wx*dist,mat,cam,0)
            no_reflect(o);vis(o,start,end)
            for f in range(start,end+3,2):
                key(o,'location',f,tuple((vec*slide*dist*(f-focus)+V((.0,rng.uniform(-.005,.005),.0)))))
def shedding(S):
    # Release each ember on the actual frayed edge of an animated wing. Once
    # airborne it has its own path, independent of the dragon's next upstroke.
    rng=random.Random(8765)
    glow=[streak_material(c,e,a,'Wyvern · coal dust') for c,e,a in
          [('ff450b',4.4,.73),('ffb35e',6.8,.82),('ff6321',2.3,.63)]]
    edges=[o for o in S.objects if o.name.startswith('Living ember')]
    for f in range(-10,38):
        S.frame_set(max(1,f))
        for j in range(rng.choice([1,1,2,3])):
            o=rng.choice(edges)
            spline=rng.choice([s for s in o.data.splines if len(s.points)>4])
            co=rng.choice(list(spline.points)).co.xyz
            eye=o.matrix_world@co
            wind=V((rng.uniform(-.044,.026),rng.uniform(.104,.31),rng.uniform(-.031,.114)))
            life=rng.randint(6,15);r=rng.uniform(.0044,.0141)
            m,n=rng.choice(glow)
            v=wind*rng.uniform(.083,.45)
            obj=line('Shedding · windblown ashes',[(0.,0.,0.,1.),(*(-v*.23),.86),(*(-v),.016)],r,m,None,1)
            no_reflect(obj)
            vis(obj,max(1,f),min(37,f+life))
            for k in [0,life//3,life]:
                key(obj,'location',f+k,eye+wind*k+V((.00086*k*k,0.,-.0043*k*k)))
            sizekeys(obj,[(f,.01),(f+2,1.),(f+life//2,.76),(f+life,.01)])
def downdraft(p):
    # A pair of transient condensation streams, evaluated in world space from the
    # actual animated primary, so the curve laid down in the cloud never rotates with it.
    S=bpy.context.scene
    from lead import vtx
    previous={}
    for f in range(75,146):
        S.frame_set(min(f,144));previous[f]=p.matrix_world.copy()
    for h in [-1,1]:
        for i in range(3):
            mat,n=streak_material('d4ebff' if i else 'd8e7ed',1.4,.111 if i==0 else .051,'Condensation  ·  ribbon')
            keys(n.inputs['Strength'],'default_value',[(109,.11),(118,1.22),(129,.89),(134,.69),(138,.38),(142,.081),(144,.035)])
            curve=[]
            for j in range(34):curve.append((0,0,0,max(.001,(.053+sin(pi*j/33)**.71)*(.12+.95*min(1.,j*.25)) )))
            o=line('Wake',curve,.063 if i==0 else .029,mat,None,2)
            no_reflect(o);vis(o,109,144)
            for f in range(109,145):
                for j,pt in enumerate(o.data.splines[0].points):
                    pos=f-j*.238
                    k=int(pos);t=pos-k
                    a=V(vtx(h*(7.922-.123*i),.793,.99,.01))
                    x=(previous[k]@a).lerp(previous[k+1]@a,t)
                    x.y-=.372*j
                    x.z+=.084*sin(pos*.89+j*.24+i*3.42)*j/33+.0023*j*i
                    x.x+=h*(.137*sin(.23*j+i*.31)*j/33+.0082*j)
                    pt.co=(*x,1.)
                    pt.keyframe_insert(data_path='co',frame=f)
def composite(S):
    t=bpy.data.node_groups.new('Nocturne    •   anamorphic finish','CompositorNodeTree')
    S.compositing_node_group=t
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    r=node(t,'CompositorNodeRLayers',-750,0);r.scene=S
    g=node(t,'CompositorNodeGlare',-453,0)
    setin(g,'Type','Fog Glow')
    setin(g,'Quality','High')
    setin(g,'Threshold',1.22);setin(g,'Strength',.294);setin(g,'Saturation',.896)
    setin(g,'Size',.409)
    plug(t,r,'Image',g,'Image')
    flare=node(t,'CompositorNodeGlare',-151,0)
    setin(flare,'Type','Streaks');setin(flare,'Quality','High')
    setin(flare,'Streaks',2);setin(flare,'Streaks Angle',0.);setin(flare,'Iterations',4)
    setin(flare,'Fade',.865);setin(flare,'Color Modulation',.21)
    setin(flare,'Threshold',2.531);setin(flare,'Strength',.055);setin(flare,'Saturation',.771)
    plug(t,g,'Image',flare,'Image')
    d=node(t,'CompositorNodeLensdist',162,0)
    setin(d,'Distortion',.001)
    setin(d,'Dispersion',.00275)
    setin(d,'Fit',True)
    plug(t,flare,'Image',d,0)
    o=node(t,'NodeGroupOutput',493,15)
    plug(t,d,'Image',o,0)
def storm(S,p,m,cams):
    active('18   WEATHER    |    Stepped leaders')
    flash(S,cams[0],19,[(.583,.601,37),(.395,.379,34),(.465,.296,33),(.345,.159,32),(.41,.097,32),(.238,-.022,31)],39,
          [(16,.021),(18,.11),(19,1.),(20,.31),(21,.07),(22,.69),(23,.193),(24,0.)],64)
    flash(S,cams[1],59,[(-.149,.668,25),(-.217,.303,24),(-.442,.134,24.21),(-.37,-.056,23.69),(-.59,-.291,22.72),(-.641,-.52,20.62)],26.,
          [(46,.0),(48,.38),(50,.0),(57,0.),(59,1.),(60,.68),(61,.079),(62,.721),(63,.097),(65,.0)],421)
    flash(S,cams[1],98,[(.83,.609,17),(.547,.247,21),(.702,.032,22),(.307,-.125,24),(.378,-.317,27),(.112,-.572,29.3)],49.,
          [(95,0.),(97,.192),(98,.69),(99,.133),(101,1.7),(102,.819)],779)
    flash(S,cams[2],104,[(-.82,.583,39.),(-.674,.31,37),(-.61,.153,34),(-.223,.021,35),(.084,-.26,36),(.466,-.603,38.3)],26.,
          [(103,.037),(104,.687),(105,.047),(106,0.)],102)
    flash(S,cams[2],111,[(.384,.592,43.),(.327,.267,44.),(.414,.183,46),(.348,.073,43.2),(.559,-.019,42.7),(.786,-.614,51.2)],46.,
          [(109,.003),(110,.049),(111,1.),(112,.018),(113,0.)],409)
    flash(S,cams[2],114,[(-.934,-.495,52.),(-.851,-.32,51),(-.532,-.193,52),(-.611,-.025,51),(-.286,.042,48.),(-.107,.319,49.2)],16.,
          [(113,0.),(114,.413),(115,.018),(116,0.)],1609)
    active('19   WEATHER    |    Rain and wake')
    shedding(S)
    shower(S,cams[0],1,37,19,R(-169),6682)
    shower(S,cams[1],38,102,71,R(-52),1406)
    downdraft(p)
    composite(S)
    S.frame_set(1)

