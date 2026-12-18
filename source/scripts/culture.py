"""Photographic details of the hero insert. Sight lines, interleaved glazing and worn materials."""
from studio import *
def opening(hull):
    # Trim only the top sheet of the fictional film prop. Overscan is buried under the coaming.
    import bmesh
    m=bmesh.new();m.from_mesh(hull.data);cut=[]
    for f in m.faces:
        c=f.calc_center_median()
        if c.z>0. and (c.x/.468)**2+((c.y-3.659)/1.13)**2<1.:
            cut.append(f)
    bmesh.ops.delete(m,geom=cut,context='FACES')
    m.to_mesh(hull.data);m.free();hull.data.update()
def cabin(p,m,zz,bubble):
    from lead import zbody
    a=m['alloy'];k=m['coal'];nick=m['nickel'];b=m['gasket'];iv=m['ivory'];rub=m['joint']
    def wall(y,t):
        z=zbody(.0,y)
        s=max(.01,sqrt(max(.0,1-((y-3.64)/1.8468)**2)))**1.47
        x=.574*s*sin(t)
        radius=sqrt((x/.468)**2+((y-3.659)/1.13)**2)
        r=ease((.827-radius)/.194)
        return (x,y,zbody(x,y)+.035-r*.982)
    grid('Bowl  ·  cockpit shadows',[[wall(y,t) for t in np.linspace(-pi/2,pi/2,87)] for y in np.linspace(1.8,5.48,181)],k,p)
    for u,width,mt in [(.855,.021,b),(.913,.008,a),(.958,.0039,nick)]:
        pts=[]
        for t in np.linspace(0,tau,181,endpoint=False):
            x=.468*u*cos(t);y=3.659+1.13*u*sin(t)
            pts.append((x,y,zbody(x,y)+.036))
        line('Coaming · braided seal',pts,width,mt,p,2,True)
    # Recessed, chamfered cheek mouldings. Bronze caps identify opposing sides.
    rng=random.Random(5064)
    for h in [-1,1]:
        for g in range(5):
            y=3.24+.221*g
            box('Cockpit bracket',(h*.399,y,zz-.224),(.099,.206,.065),a,p,.012)
            box('Recess',(h*.392,y,zz-.193),(.079,.182,.024),k,p,.005)
            for e in range(2):
                for j in range(3):
                    u=h*(.364+e*.047);t=y-.042+j*.046
                    disc('Stud',(u,t,zz-.175),(0,0,1),.0114,.013,nick if rng.random()>.45 else a,p,12,.001)
                    if g==2:box('White witness',(u,t,zz-.166),(.01,.003,.003),iv,p)
        for x,dd in [(.461,.009),(.469,.004),(.482,.006)]:
            silk('Braided run',[(h*x,3.083,zz-.25),(h*(x-.016),3.4,zz-.163),(h*x,3.981,zz-.18),(h*(x-.071),4.223,zz-.189)],dd,b if dd>.005 else nick,p)
        zz1=zz-.19
        tube('Grab strap',[(h*.302,3.375,zz1,.017),(h*.344,3.442,zz1+.118,.025),(h*.354,3.58,zz1+.101,.029),(h*.339,3.699,zz1,.023)],b,p,n=13)
        for u,rad,mat in [(1.077,.003,iv),(1.135,.008,k),(1.204,.004,nick)]:
            line('Glass rim inlay',[bubble(y,h*u,.006) for y in np.linspace(2.007,5.341,91)],rad,mat,p)
        for y in np.linspace(2.414,5.,24):
            ball('Recess bolt',bubble(y,h*1.238,.009),(.0046,.0092,.0062),nick,p,n=10)
        for ty in [2.79,3.097,4.425]:
            for q in range(8):
                t=h*(.17+q*.128)
                loc=bubble(ty+.057*cos(t),t,.002)
                ball('Trim',loc,(.004,.009,.006),nick,p,n=10)
        # A reflection field in the visor, never a visible floating lamp in the glazing.
        l=light('Cabin   ·   instrument return',(h*.213,3.931,zz+.183),(0,3.717,zz-.018),.961,'a9defc' if h==1 else 'ffc89f',.16,p,width=.028)
        l.visible_glossy=False
        keys(l.data,'energy',[(1,.37),(44,.677),(54,1.179),(60,1.28),(68,.897),(74,.1),(79,0.),(121,.041),(135,.29)])
def witness(m):
    # Slightly warmer polarised laminate than the hunter, with cloud reflections.
    mat=surface('Witness     ·     indigo to honey glass','131a23',.58,.179,.41,pattern=(5,'493832',.51),bump=(604,.038,.00034))
    t=mat.node_tree;p=t.nodes.get('Principled BSDF')
    layer=node(t,'ShaderNodeLayerWeight',-1036,824,Blend=.41)
    rampn=ramp(t,-709,791,[(0.,'131823'),(.24,'201e25'),(.53,'5d3d2e'),(.84,'946444'),(1.,'6bb2c7')])
    plug(t,layer,'Facing',rampn,0);plug(t,rampn,0,p,'Base Color')
    setin(p,'Thin Film Thickness',281.);setin(p,'Thin Film IOR',1.38)
    tex=node(t,'ShaderNodeTexCoord',-1429,-763)
    vec=node(t,'ShaderNodeMapping',-1142,-816);setin(vec,'Rotation',(R(12),R(2),R(-66)))
    bg=node(t,'ShaderNodeTexEnvironment',-882,-801)
    bg.image=bpy.data.images.load(str(A/'wasteland_clouds_puresky_2k.hdr'),check_existing=True)
    plug(t,tex,'Reflection',vec,0);plug(t,vec,0,bg,0)
    plug(t,bg,0,p,'Emission Color')
    keys(p.inputs['Emission Strength'],'default_value',[(1,.031),(44,.086),(52,.107),(59,.267),(61,.166),(66,.047),(73,.031),(126,.078)])
    return mat
