"""A fleeting glimpse through the tinted visor. All of this sits inside the helmet."""
from studio import *

def polarise(mat):
    t=mat.node_tree
    shader=t.nodes.get('Principled BSDF')
    out=t.nodes.get('Material Output')
    out.location=(1046,216)
    trans=node(t,'ShaderNodeBsdfTransparent',280,-160,Color=(.79,.913,1.,1.))
    m=node(t,'ShaderNodeMixShader',761,193)
    plug(t,shader,0,m,1);plug(t,trans,0,m,2);plug(t,m,0,out,0)
    # The lightning briefly overwhelms the reflection. The black visor returns.
    keys(m.inputs[0],'default_value',[(1,0.),(51,0.),(53,.055),(56,.19),(58,.348),(59,.514),
            (60,.539),(61,.325),(62,.59),(63,.522),(64,.297),(66,.009),(67,0.),(144,0.)])

def gaze(p):
    face=anchor('Pilot   ·   periorbital study',p,(0.,.196,.0),(R(18),0,0))
    skin=surface('Pilot   ·   temple','8a4d34',.0,.493,.029,
                 pattern=(231,'c48265',.265),bump=(764,.219,.00015),sss=.059)
    lid=surface('Pilot   ·   orbital fold','784238',.0,.463,.015,pattern=(274,'aa6752'),bump=(837,.167,.00016),sss=.067)
    dark=surface('Pilot   ·   umber fold','341d19',.01,.668,bump=(697,.256,.00011))
    hair=surface('Pilot   ·   brow hair','150e0b',0,.581,pattern=(634,'372422',.34))
    water=surface('Pilot   ·   canthus','a45140',0.,.31,.23,sss=.06)
    rnd=random.Random(91216)
    def skin_at(x,z):
        bridge=.017*exp(-(x/.017)**2)*exp(-((z+.009)/.046)**2)
        cheek=.005*exp(-((abs(x)-.066)/.04)**2-((z+.027)/.014)**2)
        orbit=.005*exp(-((abs(x)-.055)/.057)**2-((z-.03)/.018)**2)
        # Tuck the temples and cheekbones behind the rubber skirt. The cheeks
        # return to the under-helmet on either side of the narrow nose bridge.
        cut=.069*ease((abs(x)-.079)/.047)+.063*ease((-z-.013)/.039)
        cut+=.046*ease((z-.037)/.035)
        return V((x,.001-.016*(x/.129)**2-.007*(z/.069)**2+bridge+cheek+orbit-cut,z))
    grid('Pilot   ·   brow and nasal bridge',[[skin_at(x,z) for x in np.linspace(-.123,.123,157)] for z in np.linspace(-.052,.072,84)],skin,face,rev=True)
    pin=lightmat('Pilot   ·   a reflection on the cornea','deedff',1.68)
    for h in [-1,1]:
        # Each eyeball has its own shallow cornea and pupil. The lids meet the
        # spherical surface, then blend into the surrounding brow and cheek.
        shell=anchor('Pilot   ·   orbit',face,(h*.052,.0,.005))
        mat=surface('Pilot   ·   corneal surface','af9480',0,.208,.282)
        tree=mat.node_tree
        bs=tree.nodes.get('Principled BSDF')
        uv=node(tree,'ShaderNodeTexCoord',-1338,240)
        vec=node(tree,'ShaderNodeVectorMath',-1133,177)
        vec.operation='MULTIPLY';setin(vec,1,(59.8,0.,59.8));plug(tree,uv,'Object',vec,0)
        aim=node(tree,'ShaderNodeVectorMath',-943,216);aim.operation='ADD';plug(tree,vec,0,aim,0)
        keys(aim.inputs[1],'default_value',[(51,(-.468+h*.042,0.,-.221)),(55,(-.313+h*.043,0.,-.201)),
                (58,(h*.031,0.,-.067)),(62,(h*.028,0.,-.067)),(66,(h*.027,0.,-.088))])
        rad=node(tree,'ShaderNodeVectorMath',-731,252);rad.operation='LENGTH';plug(tree,aim,0,rad,0)
        iris=ramp(tree,-478,341,[(0.,'0b0a0c'),(.264,'100d0d'),(.297,'402923'),(.408,'623b21'),(.557,'47251c'),(.622,'1e1613'),(.674,'574440'),(.729,'b6a191'),(.935,'8e6f64'),(.995,'79564d')])
        plug(tree,rad,'Value',iris,0);plug(tree,iris,0,bs,'Base Color')
        def eye(a,z):
            return V((a*h,-.023+sqrt(max(0,.0376**2-a*a-z*z)),z))
        def aperture(t,upper):
            w=max(0.,1.-t*t)
            return .0028*t-.00055+(.00973 if upper else -.00766)*w**.71
        def globe(t,v):
            return eye(t*.0311,mix(aperture(t,False),aperture(t,True),v))
        ax=np.linspace(-1.,1.,61)
        grid('Pilot   ·   sightline',[[globe(t,v) for t in ax] for v in np.linspace(0.,1.,23)],mat,shell,rev=h>0)
        for px,pz,w in [(-.004,.0046,.00107),(-.0067,.004,.00042)]:
            glint=ball('Lightning   ·   catchlight',eye(px*h,pz)+V((0,.00048,0)),(w*1.27,w*.47,w*.68),pin,shell,n=12)
            glint.visible_shadow=False
        def fold(t,v,upper):
            inner=globe(t,1. if upper else 0.)
            x=h*(.052+.0347*t)
            z=.005+aperture(t,upper)+(.018 if upper else -.0157)*(.646+.354*(1.-t*t))
            edge=skin_at(x,z)-shell.location
            edge.y-=.00035
            pt=inner.lerp(edge,v)
            pt.y+=.00134*(1.-v)+sin(v*pi)*(.0039 if upper else .0027)*max(0,1.-t*t)**.58
            return pt
        for up in [False,True]:
            grid('Pilot   ·   sculpted upper and lower lids',[[fold(t,v,up) for t in ax] for v in np.linspace(0,1,12)],lid if up else skin,shell,rev=(h>0)==up)
            line('Pilot   ·   waterline',[(*fold(t,.018,up),.09+.99*(1.-t*t)**.67) for t in ax],.00107 if up else .00054,hair if up else water,shell,2)
            line('Pilot   ·   fold shadow',[(*fold(t,.446 if up else .693,up),.05+.89*(1.-t*t)**.63) for t in ax],.00057 if up else .00033,dark if up else lid,shell,2)
        brow=[];lashes=[]
        for i in range(92):
            t=i/92
            x=.018+t*.079;z=.025+t*.024-.022*t**3+rnd.uniform(-.004,.0034)
            if h<0:z+=.0014*t
            a=skin_at(h*x,z)
            b=skin_at(h*(x+.0052),z+.004-.003*t)
            end=skin_at(h*(x+.011),z+.005-.009*t**2)
            for v in (a,b,end):v.y+=.0012
            brow.append([(*a,.88),(*b,1.),(*end,.065)])
        chain('Pilot   ·   individual brow hairs',brow,.000411,hair,face,1)
        for x in np.linspace(-.74,.995,34):
            a=fold(x,.01,True)
            end=a+V((h*.0019,.0035,rnd.uniform(.0003,.0025)))
            lashes.append([(*a,1.),(*end,.08)])
        chain('Pilot   ·   lashes',lashes,.00027,hair,shell,1)
    glow=light('Pilot   ·   reflected lightning',(-.081,.145,.069),(0.,0.,.01),0.,'e2f0ff',.047,face,width=.009)
    glow.visible_shadow=False
    keys(glow.data,'energy',[(1,0.),(51,0.),(53,.011),(56,.048),(58,.107),(59,.317),(60,.258),(61,.101),(62,.339),(63,.276),(64,.097),(66,.0)])

