"""The apparition's wings are continuous membranes. Their three-dimensional
displacement is shared by the spars, the thin areas and all vessels."""
from edit import *
from finish import connect,op,mapped,calc
def transparency(m):
    nt=m.node_tree
    n=nt.nodes.get('Principled BSDF')
    # Thickness comes from the actual fan parameterization. Faint soft light
    # passes through the stretched tips. The base remains opaque.
    c=node(nt,'ShaderNodeAttribute',-894,-1816);c.attribute_name='Translucence'
    t=node(nt,'ShaderNodeTexCoord',-1650,-2010)
    ns=node(nt,'ShaderNodeTexNoise',-1286,-1939,Scale=5.103,Detail=6.21,Roughness=.63,Distortion=.823)
    plug(nt,t,'Object',ns,0)
    k=calc(nt,ns.outputs['Fac'],1.116,-.057,-901,-1834)
    diff=op(nt,k,c.outputs['Fac'],'MULTIPLY',-573,-1793)
    e=ramp(nt,-217,-1674,[(.06,'190512'),(.24,'62201c'),(.39,'b83a1a'),(.53,'f47034'),(.758,'fea446')])
    connect(nt,diff,e,'Fac')
    plug(nt,e,0,n,'Emission Color')
    cues=[(540,.0),(583,.011),(623,.142),(628,.354),(652,.521),(680,.425),(726,.213),
          (748,.39),(768,.637),(794,.879),(821,.374),(832,.441),(841,.073),(852,.012)]
    keys(n.inputs['Emission Strength'],'default_value',cues)
    sub=node(nt,'ShaderNodeBsdfTranslucent',328,-1226)
    plug(nt,e,0,sub,0)
    wt=calc(nt,diff,.371,.033,-183,-1381)
    mx=node(nt,'ShaderNodeMixShader',791,184)
    connect(nt,wt,mx,0);plug(nt,n,0,mx,1);plug(nt,sub,0,mx,2)
    out=nt.nodes.get('Material Output')
    plug(nt,mx,0,out,'Surface');out.location=(1031,128)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
def net(side,mats):
    chitin,horn,blood,sinew,pearl,dark=mats
    plane=get('Sail membranes',side.children)
    grid1=np.array([v.co[:] for v in plane.data.vertices]).reshape(74,134,3)
    def at(t,u):
        v=clamp(t,.001,.9999)*73;w=clamp(u,.0001,.9999)*133
        j,k=int(v),int(w);a,b=v-j,w-k
        return V((grid1[j,k]*(1-b)+grid1[j,k+1]*b)*(1-a)+(grid1[j+1,k]*(1-b)+grid1[j+1,k+1]*b)*a)
    sgn=1. if grid1[0,0,0]>0 else -1.
    rng=random.Random(74219+int(sgn))
    # Keep the closest vein optically thick.
    gu=np.linspace(0.,1.,134)[None,:]
    gt=np.linspace(.0,1.,74)[:,None]
    ribs=np.zeros((74,134))
    def rib(i,t):
        a=.024+.123*i
        return .014+.89*a**1.27+.224*t+.138*np.sin(t*pi)*sin(pi*a)
    for i in range(8):
        delta=(gu-rib(i,gt))/(.0147-.007*gt)
        ribs=np.maximum(ribs,np.exp(-delta*delta))
    translucence=(.073+.94*np.clip(gt*1.071,0.,1.)**1.42)*(.118+.83*np.clip(gu*2.651,.0,1.))*(1.-.88*ribs)
    attr=plane.data.attributes.new('Translucence','FLOAT','POINT')
    attr.data.foreach_set('value',translucence.astype('f').ravel())
    tint=[];silk1=[];cut=[];tingle=[]
    for i in range(7):
        for j in range(4):
            start=.318+.157*j+rng.uniform(-.069,.062)
            amp=rng.uniform(.066,.197);end=min(.998,start+amp)
            del1=rng.uniform(-.022,.019);del2=rng.uniform(-.018,.021)
            def vein(x):
                t=mix(start,end,x)+.011*sin(pi*2.*x+j+i)+.0067*sin(pi*4.*x)
                u=mix(rib(i,t)+del1,rib(i+1,t)+del2,x)
                return t,u
            if vein(.0)[1]>.927:continue
            def point(t,u,height,radius):
                pos=at(t,u);pos.z+=height
                return (*pos,radius)
            pts=[point(*vein(x),.006,.041+.98*sin(pi*x)**.68) for x in np.linspace(0,1.,19)]
            (tint if i%3==0 and j%3==2 else silk1).append(pts)
            for b in range(5):
                s=rng.uniform(.04,.892)
                t0,u0=vein(s)
                tilt=rng.uniform(-.029,.029)
                last=min(.998,t0+rng.uniform(.038,.144))
                if u0>.99 or last-t0<.023:continue
                seg=[point(mix(t0,last,v),u0+v*tilt+.017*sin(5.*v)*v,.0091,1.016-v**.51) for v in np.linspace(0.,1.,16)]
                (tingle if b==2 and j==3 else cut).append(seg)
    chain('Ray   /   pulse',tint,.0057,blood,side,1)
    chain('Ray   /   black web',silk1,.0076,sinew,side,1)
    chain('Ray   /   branching vessels',cut,.0051,chitin,side,1)
    chain('Ray   /   edge vein',tingle,.0041,pearl,side,1)
    for j in [0,1]:
        line('Ray   /   fly edge',[(*at(.997-.0192*j,v),.761+.138*sin(17.*v)+.187*sin(49.*v)) for v in np.linspace(0.022,.982,157)],.0183 if j==0 else .007,sinew if j==0 else chitin,side,1)
    return sgn
def waves(side,h):
    leaves=[o for o in side.children if o.type in ('MESH','CURVE')]
    la=bpy.data.lattices.new('Wind   /   membrane')
    la.points_u=19;la.points_v=23;la.points_w=2
    la.interpolation_type_u='KEY_BSPLINE';la.interpolation_type_v='KEY_BSPLINE';la.interpolation_type_w='KEY_LINEAR'
    obj0=obj('Ray   /   moving air',la,side,(h*4.,0.,0.))
    obj0.display_type='WIRE';obj0.hide_select=True;obj0.hide_render=True
    obj0.scale=(.551,.837,3.03)
    sx,sy,sz=obj0.scale
    obj0.shape_key_add(name='Rest',from_mix=False)
    for i in range(3):
        key1=obj0.shape_key_add(name=['Travelling wave','Return','Fan out'][i],from_mix=False)
        key1.slider_min=-1.;key1.slider_max=1.
        for v,q in zip(la.points,key1.data):
            x0,y0,z0=v.co
            x=h*x0*sx+4.;y=y0*sy
            weight=ease((x-1.18)/5.94)
            f=ease((2.948-y)/6.433)
            phase=1.154*y+.921*x+.26*sin(x*1.62)+pi*.5*i+h*.38
            amplitude=weight*(.071+.237*f)
            if i<2:
                z=amplitude*sin(phase);y2=-.169*amplitude*cos(phase*1.4)
                q.co=V((x0-h*.25*amplitude*sin(phase)/sx,y0+y2/sy,z0+z/sz))
            else:q.co=V((x0+h*weight*.235/sx,y0+weight*.216/sy,z0+weight*(.311+.323*f)/sz))
        if i<2:
            signals=[(f,(.317+.581*ease((f-604.)/70.))*cos((f-510.)*.0913-1.57*i+h*.749)) for f in range(536,866,5)]
        else:
            signals=[(536,.0),(604,-.211),(636,-.424),(667,.072),(688,.38),(718,-.131),(746,-.26),
                     (779,.585),(796,.851),(819,.316),(842,-.457),(855,-.426)]
        keys(key1,'value',signals)
    for v in leaves:
        mod=v.modifiers.new('Wave   /   along the fan','LATTICE')
        mod.object=obj0
def setup(root,mats):
    active('32   VESPERS    |    Tissues')
    membrane=mat('Ecdyse   ·   opalescent sail')
    transparency(membrane)
    for side in group('Ribbed fan',root.children):
        h=net(side,mats);waves(side,h)
