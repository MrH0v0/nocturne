# All dimensions in this film are artist's units, chosen for projected silhouettes.
import bpy,random,math,numpy as np
from math import sin,cos,exp,radians as R,pi,tau,sqrt,acos,atan2
from mathutils import Vector as V, Euler,Matrix
from mathutils.geometry import tessellate_polygon
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
D=ROOT.parent
A=ROOT/'assets'
def volume_path(name):
    return ((ROOT.parent/'weather') if ROOT.name=='source' else A)/name
def master_path():
    if ROOT.name=='source':return ROOT.parent/'Nocturne.blend'
    return D/'outputs'/'Nocturne'/'Nocturne.blend'
def clamp(v,a=0,b=1):return max(a,min(b,v))
def ease(v):
    v=clamp(v)
    return v*v*(3-2*v)
def mix(a,b,x):return a+(b-a)*x
def col(s):
    if isinstance(s,str):
        c=bytes.fromhex(s.strip('#'))
        return tuple(x/(255*12.92) if x<11 else ((x/255+.055)/1.055)**2.4 for x in c[:3])+(1.,)
    return (*s[:3],1.)
def setin(n,k,v): n.inputs[k].default_value=v
def node(nt,typ,x,y,**inputs):
    n=nt.nodes.new(typ);n.location=x,y
    for key,v in inputs.items():n.inputs[key.replace('_',' ')].default_value=v
    return n
def plug(nt,n,k,q,i):
    nt.links.new(n.outputs[k],q.inputs[i])
def ramp(nt,x,y,stops):
    n=node(nt,'ShaderNodeValToRGB',x,y)
    a=n.color_ramp.elements;a.remove(a[1])
    for i,(pos,c) in enumerate(stops):
        e=a.new(pos) if i else a[0];e.position=pos;e.color=col(c)
    return n
def newmat(name):
    m=bpy.data.materials.new(name)
    if m.node_tree==None:m.use_nodes=True
    t=m.node_tree;t.nodes.clear()
    out=node(t,'ShaderNodeOutputMaterial',600,200)
    return m,t,out
def surface(name,c,metal=0,rough=.4,coat=0,emit=None,pattern=None,bump=None,sss=0,sheen=0):
    m,t,out=newmat(name);m.diffuse_color=col(c)
    n=node(t,'ShaderNodeBsdfPrincipled',240,200,Base_Color=col(c),Metallic=metal,Roughness=rough,Coat_Weight=coat,Coat_Roughness=rough*.64,Sheen_Weight=sheen)
    plug(t,n,0,out,'Surface')
    if emit:
        setin(n,'Emission Color',col(emit[0]));setin(n,'Emission Strength',emit[1])
    if sss:
        setin(n,'Subsurface Weight',sss)
        setin(n,'Subsurface Scale',.014)
    if bump or pattern:
        tex=node(t,'ShaderNodeTexCoord',-1120,40)
    if pattern:
        scale,light,*rest=pattern
        noise=node(t,'ShaderNodeTexNoise',-825,320,Scale=scale,Detail=6.,Roughness=.68,Distortion=rest[0] if rest else .22)
        plug(t,tex,'Object',noise,'Vector')
        rr=ramp(t,-495,360,[(.23,c),(.78,light)])
        plug(t,noise,'Fac',rr,0);plug(t,rr,'Color',n,'Base Color')
        r=node(t,'ShaderNodeMapRange',-198,105,From_Min=.22,From_Max=.78,To_Min=clamp(rough+.095),To_Max=clamp(rough-.09))
        plug(t,noise,'Fac',r,'Value');plug(t,r,0,n,'Roughness')
    if bump:
        scale,strength,dist=bump
        noise=node(t,'ShaderNodeTexNoise',-680,-240,Scale=scale,Detail=3.,Roughness=.67)
        plug(t,tex,'Object',noise,'Vector')
        b=node(t,'ShaderNodeBump',-93,-263,Strength=strength,Distance=dist)
        plug(t,noise,'Fac',b,'Height');plug(t,b,'Normal',n,'Normal')
    return m
def lightmat(name,tint,power):
    m,t,o=newmat(name)
    e=node(t,'ShaderNodeEmission',230,120,Color=col(tint),Strength=power)
    plug(t,e,0,o,0)
    m.diffuse_color=col(tint)
    return m
def glass(name,tint,amount=.28,rough=.028,dark=.06):
    m,t,o=newmat(name);m.diffuse_color=(*col(tint)[:3],.2)
    h=node(t,'ShaderNodeBsdfTransparent',-240,410,Color=col(tint))
    r=node(t,'ShaderNodeBsdfAnisotropic',-255,160,Color=col('daf4ff'),Roughness=rough)
    w=node(t,'ShaderNodeLayerWeight',-822,784,Blend=.31)
    p=node(t,'ShaderNodeMapRange',-516,703,From_Min=0.,From_Max=1.,To_Min=dark,To_Max=amount)
    plug(t,w,'Facing',p,'Value')
    q=node(t,'ShaderNodeMixShader',159,260)
    plug(t,p,0,q,0);plug(t,h,0,q,1);plug(t,r,0,q,2);plug(t,q,0,o,0)
    return m
def active(name):
    global C
    C=bpy.data.collections.get(name)
    if C is None:
        C=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(C)
    return C
def obj(name,data=None,par=None,loc=None):
    o=bpy.data.objects.new(name,data)
    C.objects.link(o)
    if par:o.parent=par
    if loc is not None:o.location=loc
    if data==None:o.empty_display_type='PLAIN_AXES';o.empty_display_size=.35
    return o
def attach(o,material):
    if material is not None:o.data.materials.append(material)
    return o
def bevel(o,width=.01,count=3):
    m=o.modifiers.new('Edge catchlight','BEVEL');m.width=width;m.segments=count;m.harden_normals=True
    return o
def subdiv(o,count=1):
    m=o.modifiers.new('Silken curvature','SUBSURF');m.levels=count;m.render_levels=count
    return o
def geo(name,vs,fs,material,par=None,smooth=True):
    m=bpy.data.meshes.new(name)
    m.from_pydata(vs,[],fs);m.update()
    if smooth and len(fs):m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=bool))
    return attach(obj(name,m,par),material)
def grid(name,rows,m,p=None,loop=False,rev=False,close=False):
    n=len(rows);k=len(rows[0]);fs=[]
    for j in range(n-1):
        for i in range(k if loop else k-1):
            a=j*k+i;b=j*k+(i+1)%k
            fs.append((a,b,b+k,a+k))
    if close:fs.extend([tuple(reversed(range(k))),tuple(range(k*(n-1),k*n))])
    if rev:fs=[f[::-1] for f in fs]
    return geo(name,[a for row in rows for a in row],fs,m,p)
def polygon(name,vs,m,p=None):
    vs=[tuple(a) for a in vs]
    ts=tessellate_polygon([[V(a) for a in vs]])
    return geo(name,vs,ts,m,p,False)
def box(name,loc,dim,m,p=None,b=.0,rot=None):
    a,h,c=[v*.5 for v in dim]
    vs=[(u*a,v*h,w*c) for w in (-1,1) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    fs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o=geo(name,vs,fs,m,p,False);o.location=loc
    if rot!=None:o.rotation_euler=rot
    if b:bevel(o,b)
    return o
geo_cache={}
def ball(name,loc,sz,m,p=None,rot=None,n=24):
    key=(n,m.name)
    if key not in geo_cache:
        vs=[(0.,0.,-1.)];fs=[]
        for j in range(1,n//2):
            v=pi*j/(n//2)-pi/2
            for i in range(n):
                u=i*tau/n
                vs.append((cos(v)*cos(u),cos(v)*sin(u),sin(v)))
        vs.append((0.,0.,1.))
        for i in range(n):
            fs.append((0,(i+1)%n+1,i+1));q=len(vs)-1-n;fs.append((q+i,q+(i+1)%n,len(vs)-1))
        for j in range(n//2-2):
            for i in range(n):
                a=j*n+i+1;b=j*n+(i+1)%n+1
                fs.append((a,b,b+n,a+n))
        o=geo(name,vs,fs,m,p);geo_cache[key]=o.data
    else:o=obj(name,geo_cache[key],p)
    o.location=loc;o.scale=(sz,sz,sz) if isinstance(sz,(float,int)) else sz
    if rot!=None:o.rotation_euler=rot
    return o
def chain(name,groups,r,m,p=None,res=2,loops=False):
    if not groups:return None
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=res;cu.use_fill_caps=True
    for vs in groups:
        if len(vs)<2:continue
        s=cu.splines.new('POLY');s.points.add(len(vs)-1);s.use_cyclic_u=loops
        s.points.foreach_set('co',np.array([(v[0],v[1],v[2],1.) for v in vs],dtype='f').ravel())
        if len(vs[0])>3:s.points.foreach_set('radius',np.array([v[3] for v in vs],dtype='f'))
    return attach(obj(name,cu,p),m)
def line(name,vs,r,m,p=None,res=2,loop=False):
    return chain(name,[vs],r,m,p,res,loop)
def smooth(pts,div=6):
    v=np.array(pts,dtype='f')
    d=np.vstack((v[0],v,v[-1]))
    a,b,c,e=[d[i:i+len(v)-1,None,:] for i in range(4)]
    u=np.arange(div,dtype='f')[None,:,None]/div
    h=.5*(2*b+(-a+c)*u+(2*a-5*b+4*c-e)*u*u+(-a+3*b-3*c+e)*u**3)
    return np.vstack((h.reshape(-1,v.shape[1]),v[-1])).tolist()
def silk(name,vs,r,m,p=None,res=2):
    return line(name,smooth(vs),r,m,p,res)
def tube(name,pts,mat,par=None,n=14,d=5,axis=(0,0,1),twist=0,flutes=0):
    rows=[];s=smooth(pts,d) if d else pts
    a=V(axis)
    for i,v in enumerate(s):
        t=(V(s[min(len(s)-1,i+1)][:3])-V(s[max(0,i-1)][:3])).normalized()
        if abs(t.dot(a))>.998:a=V((1,0,0)) if abs(t.x)<.95 else V((0,1,0))
        a=(a-t*t.dot(a)).normalized();b=t.cross(a).normalized()
        center=V(v[:3]);row=[]
        for j in range(n):
            phi=tau*j/n+twist*i/(len(s)-1)
            h=1.+flutes*cos(6*phi)
            row.append(center+(a*max(.00001,v[3])*cos(phi)+b*max(.00001,v[-1])*sin(phi))*h)
        rows.append(row)
    return grid(name,rows,mat,par,True,False,True)
def ring(name,loc,rx,ry,axis,r,mat,par=None,n=52):
    a,b=[q for q in range(3) if q!=axis];vs=[]
    for i in range(n):
        v=list(loc);v[a]+=rx*cos(tau*i/n);v[b]+=ry*sin(tau*i/n);vs.append(v)
    return line(name,vs,r,mat,par,2,True)
def disc(name,cen,ax,r,h,m,p=None,n=36,b=0):
    v=V(cen);d=V(ax).normalized()*h*.5
    o=tube(name,[(*(v-d),r),(*(v+d),r)],m,p,n,0)
    for f in o.data.polygons[-2:]:f.use_smooth=False
    if b:bevel(o,b,2)
    return o
def anchor(name,p=None,loc=(0,0,0),rot=(0,0,0)):
    o=obj(name,None,p,loc);o.rotation_euler=rot
    return o
def key(o,prop,frame,value,index=-1):
    if index<0:setattr(o,prop,value)
    else:getattr(o,prop)[index]=value
    o.keyframe_insert(data_path=prop,frame=frame,index=index)
def keys(o,prop,vals):
    for f,v in vals:key(o,prop,f,v)
def sizekeys(o,vals):
    keys(o,'scale',[(f,(s,)*3) for f,s in vals])
def vis(o,start,end):
    for tag in ('hide_render','hide_viewport'):
        if start>1:key(o,tag,1,True)
        key(o,tag,start,False)
        if end<144:key(o,tag,end+1,True)
def camera(name,origin,target,focal,roll=0,par=None,up=None):
    c=bpy.data.cameras.new(name);c.lens=focal;c.sensor_width=36.;c.clip_start=.009;c.clip_end=1000.;c.display_size=.4
    o=obj(name,c,par,origin);orient(o,target,roll,up)
    return o
def orient(o,target,roll=0,up=None):
    aim=(V(target)-o.location).normalized()
    if up is None:q=aim.to_track_quat('-Z','Y')
    else:
        right=aim.cross(V(up)).normalized()
        q=Matrix((right,right.cross(aim),-aim)).transposed().to_quaternion()
    o.rotation_euler=(q@Euler((0,0,roll)).to_quaternion()).to_euler()
    return o
def light(name,origin,target,power,tint,size,p=None,typ='AREA',width=None):
    data=bpy.data.lights.new(name,typ);data.energy=power;data.color=col(tint)[:3]
    if typ=='AREA':
        data.shape='RECTANGLE' if width else 'DISK';data.size=size
        if width:data.size_y=width
    if typ=='POINT':data.shadow_soft_size=size
    if typ=='SUN':data.angle=size
    o=obj(name,data,p,origin)
    if target!=None:orient(o,target)
    return o
def material_kit():
    return {k:m for k,m in [
        ('coal',surface('01  Carbon ceramic','0c121c',.54,.4,pattern=(12,'222735'),bump=(210,.16,.00065))),
        ('joint',surface('02  Recess','060812',.17,.56)),
        ('nickel',surface('03  Hand-burnished steel','768599',.86,.26,.3,pattern=(15,'495268'),bump=(350,.08,.0003))),
        ('alloy',surface('04  Cold titanium','293548',.66,.34,pattern=(7,'505d70'),bump=(174,.1,.00045))),
        ('ruby',surface('05  Vermilion ceramic','a03224',.38,.36,.15,pattern=(40,'dc4e28'))),
        ('gold',surface('06  Anodised honey','efb54d',.52,.25,.37,pattern=(40,'ffe69e'))),
        ('enamel',surface('07  Deep pearl blue','123893',.36,.26,.52,pattern=(32,'205aaa'))),
        ('patina',surface('08  Lacquer red','842033',.32,.3,.44,pattern=(25,'bc3033'))),
        ('visor',surface('09  Polarised iridium','041323',.72,.12,.65,pattern=(3,'132945'))),
        ('tape',surface('10  Nylon webbing','32373a',.06,.72,pattern=(58,'4d575a'),bump=(510,.5,.00084),sheen=.16)),
        ('suit',surface('11  Quilted nomex','19292e',.03,.69,pattern=(29,'3d4944'),bump=(630,.45,.001),sheen=.18)),
        ('gasket',surface('12  Black silicone','090f15',.05,.47,bump=(380,.12,.0008))),
        ('canopy',glass('13  Coated canopy','e7f3fc',.217,.052,.028)),
        ('hud',glass('14  Optical laminate','b8e4de',.58,.059,.14)),
        ('ivory',surface('15  Bone white','bac9cd',.33,.32,.27)),
        ('aqua',lightmat('16  Phosphor','6fd4ea',2.4)),
        ('amber',lightmat('17  Tungsten','ff7937',5.4)),
        ('hull',surface('18  Blue-grey weather coat','1c2839',.53,.38,.13,pattern=(4.2,'41516a'),bump=(184,.12,.00052))),
        ('marker',surface('19  Kill marks, chipped coral','cc5c4e',.07,.5,.06,emit=('ffa28a',.17),pattern=(94,'ffc5a5'),bump=(660,.2,.0005))),
        ('steel',surface('20  Nickel alloy','5e7287',.6,.29,.16,pattern=(8.3,'8796a4'),bump=(95,.11,.0006))),
        ('water',surface('21  Water','b9d1da',.13,.055,.45)),
        ('chalk',surface('22  Stencil','a1b2ba',.18,.6)),
    ]}

