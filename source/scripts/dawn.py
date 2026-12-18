"""The same flight master exits the pall. Layers, glints and translucent
pressure sheets are all evaluated in the three-dimensional set."""
from edit import *
from lead import vtx,on,zbody,front,back
from finish import mapped,calc,connect,op
from passage import lightset,bank
from atmos import no_reflect
def raincoat():
    m=mat('Vesper    •   storm graphite')
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    assert bs!=None and not bs.inputs['Coat Weight'].links
    tc=node(nt,'ShaderNodeTexCoord',-3114,-2803)
    coords=mapped(nt,tc.outputs['Object'],(7.31,.625,3.449),(.0,-.869,.739),-2870,-2801)
    field=node(nt,'ShaderNodeTexNoise',-2540,-2713,Scale=4.47,Detail=6.431,Roughness=.541,Distortion=.633)
    connect(nt,coords,field,'Vector')
    cols=node(nt,'ShaderNodeTexNoise',-2540,-3154,Scale=2.38,Detail=5.37,Roughness=.631,Distortion=.64)
    plug(nt,tc,'Object',cols,'Vector')
    mask=op(nt,calc(nt,field.outputs[0],.56,.0,-2199,-2689),calc(nt,cols.outputs[0],.44,.0,-2199,-3107),'ADD',-1892,-2833)
    factor=node(nt,'ShaderNodeMapRange',-1611,-2751,From_Min=.359,From_Max=.634,To_Min=.097,To_Max=.82)
    factor.interpolation_type='SMOOTHERSTEP'
    connect(nt,mask,factor,'Value')
    amt=node(nt,'ShaderNodeValue',-1514,-3201)
    keys(amt.outputs[0],'default_value',[(1,.0),(852,.0),(853,.251),(889,.413),(938,.394),(978,.320),(1014,.271),(1056,.197)])
    bloom=op(nt,factor.outputs[0],amt.outputs[0],'MULTIPLY',-1271,-2798)
    weight=calc(nt,bloom,.913,.091,-980,-2640)
    connect(nt,weight,bs,'Coat Weight')
    rough=calc(nt,bloom,-.603,.36,-966,-3062)
    connect(nt,rough,bs,'Coat Roughness')
    wet=calc(nt,bloom,-.186,.0,-1007,-3413)
    gloss=op(nt,bs.inputs['Roughness'].links[0].from_socket,wet,'ADD',-705,-3279)
    connect(nt,gloss,bs,'Roughness')
    # The last reflection is a warm grazing slice, not a white paint stripe.
    setin(bs,'Coat IOR',1.367)
def skylight(S,p,body):
    panels=[o for o in body.children_recursive if not o.name.startswith(('Vesper   ·    Dark crystal canopy','Pilot','Performance','Acting','Eyebrow','Iris'))]
    outer=lightset('the lee side at dawn',panels)
    world=get('Dawn')
    trajectory=[(854,(.78,4.61,-1.49)),(889,(1.24,2.97,-1.13)),(929,(1.14,.89,.661)),(973,(-.92,.61,-.12)),(1011,(-.48,-1.311,-.313)),(1057,(-1.39,-2.27,.471))]
    sliver=bank('a shard of sky',world,outer,(-5.21,-6.871,3.711),(.1,1.49,.38),'ffc38c',8.596,.827,trajectory,
               [(852,.0),(868,72.),(908,241.),(936,324.),(965,426.),(988,452.),(1008,521.),(1026,611.),(1041,441.),(1056,396.)],36)
    blue=bank('morning',world,outer,(10.418,-2.561,7.431),(2.58,1.49,.547),'9dc9ff',9.818,4.938,trajectory,
               [(852,.0),(870,161.),(893,324.),(932,315.),(958,597.),(979,568.),(1002,667.),(1016,693.),(1047,731.),(1056,789.)],-22)
    # The hull picks up a moving patch of daylight as it meets the air.
    crest=bank('a line in the water',p,outer,(-7.2,-7.43,6.61),(.0,1.763,.24),'e7ebff',6.848,.841,
               [(852,(5.16,-1.188,.132)),(891,(4.44,-.32,.0)),(927,(3.84,-1.476,-.249)),(961,(1.31,-.816,.236)),
                (993,(-.182,-2.159,.19)),(1024,(-2.21,.281,-.161)),(1056,(-2.532,1.06,.267))],
               [(852,.0),(879,74.),(895,391.),(923,486.),(967,537.),(991,453.),(1009,384.),(1021,477.),(1039,627.),(1056,522.)],-36)
    # A soft underfill preserves depth near the lower silhouette. Keep it
    # out of the air volume and off the distant cloud bank.
    keel=bank('pale horizon',world,outer,(6.674,8.74,-5.893),(.211,2.824,.011),'b4c8ed',12.51,6.1,trajectory,
               [(852,.0),(873,278.),(897,464.),(923,672.),(983,874.),(1015,572.),(1033,620.),(1055,762.)],22)
    keel.visible_glossy=False
    for light0 in [sliver,blue,crest,keel]:
        light0.visible_volume_scatter=False
        if hasattr(light0.data,'volume_factor'):light0.data.volume_factor=.0
    # The actual pilot is now visible beneath the warm reflected bank.
    lead=next(o for o in body.children_recursive if o.get('costume')=='CN')
    faces=lightset('under the far glass',lead.children_recursive)
    key0=bank('local warm key',body,faces,(.992,3.821,2.153),(.0,3.76,1.26),'ffe1ba',.975,.28,
              [(852,(.194,-.281,-.036)),(944,(-.358,.034,.062)),(1009,(.163,.193,-.038)),(1055,(.348,.384,.012))],
              [(852,.0),(889,1.312),(927,2.36),(947,3.202),(983,4.713),(1007,6.431),(1042,5.18),(1056,4.73)],-45)
    key0.visible_shadow=False;key0.visible_volume_scatter=False
    if hasattr(key0.data,'volume_factor'):key0.data.volume_factor=.0
def drops(body):
    rng=random.Random(91504)
    glint=surface('Dawn  /  drops in the lacquer','4e6580',.632,.119,.197)
    p=glint.node_tree.nodes.get('Principled BSDF')
    setin(p,'Coat Roughness',.064)
    glaze=glass('Dawn  /  beads','d4e9f3',.46,.081,.013)
    def dome(y,t,w):
        a=(y-3.64)/1.847
        u=math.sqrt(max(0.,1-a*a))
        x=(.574*u**1.47+w)*sin(t)
        return V((x,y,zbody(x,y)+.017+(.499*u**2.89+w)*cos(t)))
    for i in range(3):
        vs=[];fs=[]
        def bead(o,u,v,h,r,long):
            r1=r*long
            m=len(vs)
            for j in range(4):
                b=.5*pi*j/4
                for k in range(11):
                    a=tau*k/11
                    x=cos(a)*cos(b);y=sin(a)*cos(b);z=sin(b)
                    vs.append(o+u*(x*r*(1.-.176*y))+v*(r1*y)+h*(r*(-.103+.87*z)+.0002))
            tip=len(vs);vs.append(o+h*(r*.767+.0002))
            for j in range(4):
                for k in range(11):
                    a=m+j*11+k;b=m+j*11+(k+1)%11
                    fs.append((a,b,tip) if j==3 else (a,b,b+11,a+11))
        for k in range([693,366,590][i]):
            h=rng.choice([-1,1])
            r=.00077+.0037*rng.random()**3.61
            if i<2:
                y=rng.uniform(2.013,5.129)
                phi=(.386+1.012*rng.random()**.397 if i==0 else .047+1.042*rng.random())*h
                if i==1 and 3.18<y<4.65:continue
                o=dome(y,phi,.00039)
                u=(dome(y,phi+.002,.00039)-o).normalized()
                v=(dome(y+.0005,phi,.00039)-o).normalized()
            else:
                x=h*rng.uniform(.994,4.971);f=rng.uniform(.061,.306)
                o=V(vtx(x,f,1.,.0013))
                u=(V(vtx(x+.0008,f,1.,.0013))-o).normalized()
                v=(V(vtx(x,f-.00015,1.,.0013))-o).normalized()
            norm=u.cross(v).normalized()
            if norm.z<0.:norm=-norm
            u=v.cross(norm).normalized()
            bead(o,u,v,norm,r,(1.069+rng.random()**3.4*(3.731 if i<2 else 6.513)))
        o=geo('Dawn   /   clinging spray',vs,fs,glint if i==2 else glaze,body)
        o.visible_shadow=False;vis2(o,853,1056)
def mist(body):
    for h in [-1.,1.]:
        for layer in [0,1]:
            m,t,out=newmat('Dawn   /   bending cloud')
            if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
            tc=node(t,'ShaderNodeTexCoord',-1921,-68)
            vec=mapped(t,tc.outputs['Object'],(2.431,.716,2.917),(.01,.42,.11),-1679,-93)
            keys(vec.node.inputs['Location'],'default_value',[(f,(h*.23*layer+.0123*(f-950),.117*(f-950),.13*layer+.0028*(f-970))) for f in (842,910,971,1058)])
            n=node(t,'ShaderNodeTexNoise',-1328,-42,Scale=2.238,Detail=6.093,Roughness=.553,Distortion=.91)
            connect(t,vec,n,0)
            d=node(t,'ShaderNodeMapRange',-1054,0,From_Min=.338,From_Max=.679,To_Min=.013,To_Max=1.)
            d.interpolation_type='SMOOTHERSTEP'
            plug(t,n,'Fac',d,0)
            attr=node(t,'ShaderNodeAttribute',-1068,-342);attr.attribute_name='Dew'
            common=op(t,d.outputs[0],attr.outputs['Fac'],'MULTIPLY',-791,-84)
            fader=node(t,'ShaderNodeValue',-718,-417)
            strength=[(853,.0),(869,.123),(884,.33),(899,.177),(909,.089),(919,.112),(931,.386),(942,.502),
                      (952,.314),(965,.197),(978,.097),(986,.066),(998,.171),(1006,.134),(1017,.064),(1031,.008),(1049,.0)]
            keys(fader.outputs[0],'default_value',[(f,u*(.832 if layer==0 else .594)) for f,u in strength])
            gate=op(t,common,fader.outputs[0],'MULTIPLY',-502,-165)
            air=node(t,'ShaderNodeEmission',-184,31,Color=col('cee2f8' if h>0 else 'fee4ca'),Strength=.831 if layer==0 else .579)
            void=node(t,'ShaderNodeBsdfTransparent',-182,194)
            comb=node(t,'ShaderNodeMixShader',199,221)
            plug(t,void,0,comb,1);plug(t,air,0,comb,2);connect(t,gate,comb,0);plug(t,comb,0,out,0)
            rows=[];dew=[]
            for u in np.linspace(0.,1.,113):
                x=1.143+6.79*u
                row=[]
                for w in np.linspace(0.,1.,53):
                    v=.097+.713*w+.112*u+.022*layer
                    reach=sin(pi*w)**1.38*sin(pi*u)**.84
                    bump=reach*(.117+.083*sin(5.63*u+4.427*w)+.143*layer)
                    p=V(vtx(h*x,v,1.,.043+.027*layer))
                    p.z+=bump+.043*sin(16.*w+13.56*u)*reach
                    row.append(p)
                    dew.append(reach*(.531+.71*u))
                rows.append(row)
            warp=grid('Dawn   /   membrane of vapour',rows,m,body,rev=h<0)
            data=warp.data.attributes.new('Dew','FLOAT','POINT')
            data.data.foreach_set('value',np.array(dew,dtype='f'))
            no_reflect(warp);warp.visible_volume_scatter=False;vis2(warp,853,1048)
def residue(S):
    wake=[o for o in group('Wake') if o.type=='CURVE']
    assert len(wake)==6,len(wake)
    for k,o in enumerate(wake):
        m=o.active_material;t=m.node_tree
        mx=next(b for b in t.nodes if b.type=='MIX_SHADER')
        r=mx.inputs[0].default_value
        tc=node(t,'ShaderNodeTexCoord',-1791,491)
        vec=mapped(t,tc.outputs['Object'],(1.42,.431,1.892),(-.627*k,-.744,.271*k),-1484,511)
        ns=node(t,'ShaderNodeTexNoise',-1131,592,Scale=1.43,Detail=6.213,Roughness=.611,Distortion=1.127)
        connect(t,vec,ns,'Vector')
        speck=node(t,'ShaderNodeMapRange',-882,532,From_Min=.243,From_Max=.727,To_Min=r*.095,To_Max=r*.948)
        speck.interpolation_type='SMOOTHERSTEP'
        plug(t,ns,'Fac',speck,0);plug(t,speck,0,mx,0)
        width=o.data.bevel_depth
        for j,v in enumerate(o.data.splines[0].points):
            s=j/33.
            v.radius*=.41+1.07*ease((s-.091)/.537)+.123*sin(k*2.633+j*.96)
        keys(o.data,'bevel_depth',[(fr,width*a) for fr,a in [(853,.63),(893,.77),(931,1.243),(957,1.364),(982,1.054),(1001,.792),(1027,.47),(1043,.197),(1056,.034)]])
def setup(S,p,info):
    active('33   DAWN    |    In clear air')
    body=get('Airframe',p.children)
    raincoat()
    skylight(S,p,body)
    drops(body);mist(body);residue(S)
    info('clear air',len(group('Dawn   /   clinging spray')),'dew fields',len([o for o in group('Wake') if o.type=='CURVE']),'trails')
