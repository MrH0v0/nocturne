"""Rounded droplets swept over a moving, doubly curved windscreen."""
from studio import *
def acrylic(mat,lead):
    t=mat.node_tree
    transparent=next(n for n in t.nodes if n.type=='BSDF_TRANSPARENT')
    spec=next(n for n in t.nodes if n.type in {'BSDF_GLOSSY','BSDF_ANISOTROPIC'})
    tc=node(t,'ShaderNodeTexCoord',-1904,-233)
    space=node(t,'ShaderNodeMapping',-1597,-229)
    setin(space,'Scale',(13.1,1.52,10.62) if not lead else (8.7,.93,7.6))
    plug(t,tc,'Object',space,0)
    n=node(t,'ShaderNodeTexNoise',-1365,-268,Scale=3.64,Detail=6.1,Roughness=.61,Distortion=.244)
    plug(t,space,0,n,0)
    haze=node(t,'ShaderNodeMapRange',-807,-277,From_Min=.258,From_Max=.818,To_Min=.025 if lead else .027,To_Max=.099 if lead else .069)
    plug(t,n,0,haze,0);plug(t,haze,0,spec,'Roughness')
    bump=node(t,'ShaderNodeBump',-467,-502,Strength=.141,Distance=.00084 if lead else .00057)
    plug(t,n,0,bump,'Height');plug(t,bump,0,spec,'Normal')
    tint=ramp(t,-911,211,[(.077,'94abae' if lead else 'a9bacc'),(.498,'d7e2e4' if lead else 'd0e0ed'),(.803,'dbe3e2' if lead else 'e0e8eb')])
    plug(t,n,'Fac',tint,0);plug(t,tint,0,transparent,'Color')
    # Attenuation along an oblique path through the laminate.
    amt=next(n for n in t.nodes if n.type=='MAP_RANGE' and n!=haze)
    setin(amt,'To Min',.073 if lead else .043);setin(amt,'To Max',.464 if lead else .34)
    if not lead:
        keys(amt.inputs['To Min'],'default_value',[(1,.043),(37,.043),(38,.022),(102,.022)])
        keys(amt.inputs['To Max'],'default_value',[(1,.34),(37,.34),(38,.187),(102,.187)])
def running_water(p,m):
    water=m['water'];n=water.node_tree.nodes.get('Principled BSDF')
    setin(n,'Transmission Weight',1.);setin(n,'IOR',1.333);setin(n,'Metallic',.0)
    setin(n,'Roughness',.032);setin(n,'Coat Weight',.0);setin(n,'Base Color',col('e2f1fa'))
    rng=np.random.default_rng(62823)
    def field(name,N,sides,large,moving):
        y0=rng.uniform(-2.488,2.452,(N,1))
        a0=rng.uniform(-1.349,1.355,(N,1))
        size=.00046+rng.random((N,1))**3.44*large
        speed=.0021+rng.uniform(.0,.0083,(N,1))*(size/large)**.771
        size*=1.+.16*np.cos(a0*34+y0)
        trail=.0014+size*rng.uniform(.35,2.38,(N,1))
        if moving:trail+=np.maximum(0.,(size/large-.662))*rng.uniform(.053,.278,(N,1))
        wob=rng.uniform(-.11,.11,(N,1));phase=rng.uniform(0,tau,(N,1))
        turn=2*pi/sides*np.arange(sides)[None,:]
        cs=np.cos(turn);sn=np.sin(turn)
        # Sweep cross sections: component along the glass, width, height and normal lift.
        knots=[(-.87,.391,.116,.096),(-.421,.887,.463,.343),(.0,1.,.556,.439),(.34,.737,.402,.313),(.74,.316,.203,.131),(1.,.042,.057,.037)]
        if not moving:knots=[(-.81,.435,.134,.093),(-.03,1.,.618,.441),(.713,.589,.431,.286),(.996,.12,.109,.072)]
        if moving:knots=[(-.92,.34,.163,.12),(-.44,.875,.541,.415),(.0,1.,.633,.421),(.02,.8,.405,.325),(.089,.31,.19,.153),(.46,.19,.135,.127),(1.,.03,.04,.029)]
        L=len(knots)
        def cloud(frame):
            tm=frame-42.
            y=y0-tm*speed+.0024*np.sin(phase+.25*tm)
            a=a0-(y-y0)*wob+.0021*np.sin(.3*tm+phase)
            r=size*np.clip((2.544-np.abs(y))/.207,.004,1.)
            y=np.clip(y,-2.461,2.41)
            dims=np.sqrt(1.-((y+.04)/2.58)**2.)
            dist=np.maximum(.211,np.sqrt((.616*dims**.64*np.cos(a))**2+((.947-.071*y)*dims**1.03*np.sin(a))**2))
            bands=[]
            for s,rad,top,z0 in knots:
                yt=np.clip(y+s*(r if s<=0 else np.minimum(2.49-y,trail)), -2.589,2.521)
                at=a+wob*(yt-y)+cs*(rad*r/dist)+.0011*s*(np.sin(phase+3*s+.072*tm) if moving else 0.)
                lift=r*(z0+top*sn)+.000124
                dr=np.sqrt(np.maximum(.00005,1-((yt+.04)/2.58)**2))
                x=(.616*dr**.64+lift)*np.sin(at)
                z=.778-.007*yt**2+((.947-.071*yt)*dr**1.03+lift)*np.cos(at)
                bands.append(np.stack((x,yt+cs*0.,z),axis=-1))
            return np.stack(bands,axis=1).astype(np.float32).reshape(-1,3)
        verts=cloud(1)
        faces=[]
        for q in range(L-1):
            for i in range(sides):
                u=q*sides+i;v=q*sides+(i+1)%sides
                faces.append((u,u+sides,v+sides,v))
        fs=(np.asarray(faces)[None,:,:]+np.arange(N)[:,None,None]*L*sides).reshape(-1,4)
        ob=geo(name,verts.tolist(),fs.tolist(),water,p)
        ob.visible_shadow=False;ob.visible_diffuse=False;ob.visible_glossy=False
        if moving:
            ob.shape_key_add(name='Basis',from_mix=False)
            for fr in list(range(9,105,8))+[105]:
                block=ob.shape_key_add(name='Advection %03d'%fr,from_mix=False)
                block.data.foreach_set('co',cloud(fr).ravel())
                keys(block,'value',[(fr-8,0.),(fr,1.),(fr+8,0.)])
            if ob.data.shape_keys.animation_data:
                for layer in ob.data.shape_keys.animation_data.action.layers:
                    for strip in layer.strips:
                        for bag in strip.channelbags:
                            for curve in bag.fcurves:
                                for pt in curve.keyframe_points:pt.interpolation='LINEAR'
    field('Fine spray   ·   diffusion',2780,6,.000765,False)
    field('Water   ·   moving rivulets',1340,10,.00377,True)
def leaves(p,m,canopy):
    # Hairline arcs: reflections striate in the direction of the curved glass.
    g=surface('Baked seals   ·   smoke blue','2a4252',.6,.256,.24,pattern=(11,'758899'))
    a=m['nickel']
    for f,b in [(-2.423,-.12),(-.099,1.754),(1.815,2.377)]:
        for side in [-1,1]:
            chain('Screen bond',[[canopy(y,j*side,.0042) for y in np.linspace(f,b,87)] for j in [1.304,1.343]],.00171,g,p,1)
            for y in (f+.023,b-.037):
                line('Bow · laminated lip',[canopy(y+.081*cos(q),side*q,.0031) for q in np.linspace(.107,1.481,45)],.00187,a,p,1)

