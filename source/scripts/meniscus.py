"""Keep the meniscus continuous at the lower lid even at portrait magnification.
The mobile upper rim and the blink controls remain part of the original cast rig.
"""
from edit import *
from seat import visible
def blood(m):
    if m.get('iris-finish'):return
    m['iris-finish']=1
    t=m.node_tree;bs=t.nodes.get('Principled BSDF')
    uv=node(t,'ShaderNodeTexCoord',-1146,-1012)
    sc=node(t,'ShaderNodeMapping',-862,-1029,Scale=(.503,.791,1.92))
    plug(t,uv,'Object',sc,0)
    # Restrict faint irregular redness to the exposed white.
    noise=node(t,'ShaderNodeTexNoise',-620,-923,Scale=174.,Detail=3.47,Roughness=.587,Distortion=.571)
    plug(t,sc,0,noise,0)
    wave=node(t,'ShaderNodeMath',-311,-1002);wave.operation='SUBTRACT'
    plug(t,noise,0,wave,0);setin(wave,1,.517)
    slope=node(t,'ShaderNodeMath',-82,-1053);slope.operation='ABSOLUTE';plug(t,wave,0,slope,0)
    fil=node(t,'ShaderNodeMapRange',103,-1037,From_Min=.0,From_Max=.019,To_Min=.393,To_Max=.011)
    plug(t,slope,0,fil,0)
    img=next(n for n in t.nodes if n.type=='TEX_IMAGE')
    pick=node(t,'ShaderNodeRGBToBW',-618,-1394);plug(t,img,0,pick,0)
    white=node(t,'ShaderNodeMapRange',-260,-1397,From_Min=.126,From_Max=.544,To_Min=.0,To_Max=1.)
    plug(t,pick,0,white,0)
    sea=node(t,'ShaderNodeMath',361,-1018);sea.operation='MULTIPLY'
    plug(t,fil,0,sea,0);plug(t,white,0,sea,1)
    gloss=node(t,'ShaderNodeMixRGB',885,-284);gloss.blend_type='MULTIPLY'
    plug(t,sea,0,gloss,0);setin(gloss,2,(.923,.471,.358,1.))
    t.links.new(bs.inputs[0].links[0].from_socket,gloss.inputs[1])
    plug(t,gloss,0,bs,0)
def wet(S,actor):
    cn=actor['costume']=='CN'
    active('39   PERFORMANCE    |    Waterline')
    face=get('Pilot   ·   periorbital study',actor.children_recursive)
    socket=get('Inner   /   cheek and tear line',face.children_recursive)
    brow=get('Performance  /  epidermis',socket.children)
    blood(get('Performance  /  Iris',face.children_recursive).active_material)
    v=np.empty((len(brow.data.vertices),3),'f')
    brow.data.shape_keys.key_blocks[0].data.foreach_get('co',v.ravel())
    # The inferior lid describes a shallow arc, with a lower centre and a
    # slightly higher outer corner. Apply the same displacement to each pose,
    # the wet edge and lash roots, so the closing lid remains independent.
    def lift(x,y,z):
        u=(abs(x)-.031)/.041
        a=clamp((y-.006)/.016)*ease((z+.024)/.013)
        if u<-.2 or u>1.24 or not a:return 0.
        a*=ease((u+.164)/.263)*ease((1.158-u)/.306)
        limit=-.0046+.0067*ease((u-.53)/.491)
        a*=1.-ease((z-limit+.0036)/.00473)
        a*=1.-.172*sin(123*x+1.85)
        return (.00041+.00104*(2*u-1.12)**2+.00162*exp(-((u-.842)/.266)**2))*a
    if not brow.get('arc'):
        brow['arc']=True
        zadd=np.array([lift(*co) for co in v])
        for block in brow.data.shape_keys.key_blocks:
            for k in np.where(zadd>.000002)[0]:
                block.data[int(k)].co.z+=float(zadd[k])
                block.data[int(k)].co.y+=float(.346*zadd[k])
        v[:,2]+=zadd;v[:,1]+=.346*zadd
        for strand in socket.children:
            if strand.type!='CURVE' or strand.data.shape_keys or not strand.name.startswith(('Acting  /  tapered lashes','Acting  /  wet margin')):continue
            for spline in strand.data.splines:
                for pt in spline.points:
                    dz=lift(*pt.co.xyz)
                    pt.co.z+=dz;pt.co.y+=.346*dz
        brow.data.update()
    old=set(socket.children_recursive)
    plica=surface('Tear   /   inner corner','975947',.012,.375,.136,pattern=(524,'b46654',.729),bump=(1613,.087,.000112),sss=.134)
    rim=surface('Tear   /   lower lid','8c5b4c',.008,.333,.164,pattern=(446,'c1836c',.652),bump=(1287,.093,.000146),sss=.073)
    glaze=glass('Tear   /   meniscus','fff4ef',.392,.061,.084)
    vein=surface('Tear   /   tiny vessel','712c29',.036,.329,.161,sss=.118)
    for s in [plica,rim]:
        b=s.node_tree.nodes.get('Principled BSDF')
        setin(b,'Subsurface Scale',.00089)
        setin(b,'Coat Roughness',.141)
    base=np.array(smooth([v[i] for i in (72,53,50,47,44,41,36,33,30,27)],13))
    for h in [-1.,1.]:
        def lower(t):
            k=(len(base)-1)*clamp(t)
            j=min(len(base)-2,int(k))
            a,b,c=base[j]+(base[j+1]-base[j])*(k-j)
            return V((h*a,b,c))
        def pr(t,q,dp=0.):
            v=lower(t)
            k=.143+.858*sin(pi*t)**.587
            off=.000137*sin(37.97*t)+.000091*sin(52.74*t+.4*q)
            return v+k*V((h*.00019*q,-.000284+.000866*sin(q*pi)+off+dp,-.00074+.001592*q+.000312*cos(7.44*t)))
        tt=np.linspace(.034,.978,101)
        lips=grid('Tear   /   rounded rim',[[pr(t,q) for t in tt] for q in np.linspace(0.,1.,13)],rim,socket,rev=h>0)
        lips.modifiers.new('Thickness under lip','SOLIDIFY').thickness=.00061
        glints=[(*pr(t,.771,.000119),.063+sin(pi*t)**.805) for t in tt]
        edge=line('Tear   /   pool',glints,.000246,glaze,socket,3)
        edge.visible_shadow=False
        # A single tapered ridge follows the lid, disappearing under skin
        # at both ends. In profile there is no separate bead on the cheek.
        def canthus(f,q,offset=0.):
            t=.09+.13*f
            p=lower(t)
            w=sin(pi*f)**1.31
            return p+V((h*(q-.5)*.00041,
                -.000903+.001271*w+.00047*sin(q*pi)*w+offset,
                .000241+w*(.00163*q+.000521)-.00029*sin(q*pi)))
        folds=grid('Tear   /   caruncle',[[canthus(f,q) for f in np.linspace(0.,1.,41)] for q in np.linspace(0,1,9)],plica,socket,rev=h>0)
        folds.modifiers.new('Soft turn','SOLIDIFY').thickness=.00054
        line('Tear   /   corner film',[(*canthus(f,.71,.000041),sin(pi*f)) for f in np.linspace(.071,.93,41)],.000192,glaze,socket,3)
        line('Tear   /   interrupted capillary',[(*canthus(f,.31+.106*cos(f*8),.000021),sin(pi*f)) for f in np.linspace(.143,.868,31)],.000059,vein,socket,1)
        # Vary the exposed wick. Do not repeat a mirror copy of the same highlight.
        t=.73 if h>0 else .276
        l=ball('Tear   /   collected water',pr(t,.82,.000181),(.001717,.000252,.000311),glaze,socket,(.0,-.055,h*(.253 if h<0 else -.247)),n=34)
        l.visible_shadow=False
    for ob in set(socket.children_recursive)-old:
        if cn:visible(ob,True)
        else:vis2(ob,1,852)
def finish(S,info):
    actors=[get('Hunter · lead'),next(o for o in S.objects if o.get('costume')=='CN')]
    for actor in actors:wet(S,actor)
    info('waterline',len(group('Tear   /   rounded rim')))
