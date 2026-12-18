from edit import *
from finish import layer,connect
def lining(parent,face,upper=False):
    # Recessed opening returning to the arc of the visor. The cutaways at the
    # outer temples fall underneath the cushioning, never against a flat edge.
    m=surface('Visor / sintered rubber','070c10',.057,.547,pattern=(419,'202226'),bump=(1101,.168,.00017))
    pip=mat('Suit   |   web')
    def position(t,s):
        c=cos(t);h=sin(t)
        x=math.copysign(abs(c)**.75,c);z=math.copysign(abs(h)**.81,h)
        X=x*(.098+.052*s)
        Z=z*((.0358 if h>0 else .0252)+.058*s)+.0058-.0025*x*x
        Y=.0205-.016*x*x-.079*s**2+.00426*sin(pi*s)
        Y-=.0141*x*x*(1-s)
        Y+=.0062*abs(x)**14
        Y-=.009*max(0.,-h)
        return V((X,Y,Z))
    def flag(o):
        if not upper:vis2(o,1,852)
        else:
            for tag in ['hide_render','hide_viewport']:keys(o,tag,[(1,False),(641,True),(853,False)])
    seal=grid('Contoured visor lining',[[position(t,s) for t in np.linspace(0,tau,144,endpoint=False)] for s in np.linspace(0.,1.,26)],pip,face,True)
    flag(seal)
    for t0,r in ((.009,.00203),(.049,.00114),(.09,.00049)):
        flag(line('Eye seal / piping',[position(t,t0)+V((0,.00057,0)) for t in np.linspace(0,tau,166,endpoint=False)],r,m,face,2,True))
    obs=[x for x in face.children_recursive if 'sculpted upper' in x.name]
    for o in obs:
        for v in o.data.vertices:
            if v.index//61>=8:
                n=(v.index//61-8)/3
                motion=V((0,-.0031*n*n,0))
                if o.data.shape_keys:
                    for block in o.data.shape_keys.key_blocks:block.data[v.index].co+=motion
                v.co+=motion
        o.data.update()
    # Small gloss islands on the lower lid, lashes and pores across the orbital ridge.
    for q in [o for o in [face]+list(face.children_recursive) if o.type=='MESH' and
              any(name in o.name for name in ['brow and nasal','sculpted upper'])]:
        mt=q.active_material;nt=mt.node_tree
        if mt.get('microfinish'):continue
        mt['microfinish']=True
        tx=node(nt,'ShaderNodeTexCoord',-1842,-718)
        detail=node(nt,'ShaderNodeTexVoronoi',-1497,-684,Scale=1208.,Randomness=.891)
        plug(nt,tx,'Object',detail,'Vector')
        coarse=node(nt,'ShaderNodeTexNoise',-1476,-1034,Scale=842.,Detail=4.,Roughness=.741)
        plug(nt,tx,'Object',coarse,'Vector')
        pore=node(nt,'ShaderNodeMapRange',-1134,-772,From_Min=.023,From_Max=.35,To_Min=.19,To_Max=.88)
        plug(nt,detail,'Distance',pore,0)
        bs=nt.nodes.get('Principled BSDF')
        height=layer(nt,pore.outputs[0],.000283,.413,-384,-1028,bs.inputs['Normal'].links[0].from_socket)
        rough=node(nt,'ShaderNodeMapRange',-891,-1240,From_Min=.249,From_Max=.732,To_Min=.31,To_Max=.681)
        plug(nt,coarse,0,rough,0);plug(nt,rough,0,bs,'Roughness')
        connect(nt,height,bs,'Normal')
    if upper:return
    for h in [-1,1]:
        a=mat('04  Cold')
        for scale in (1.,.67):
            flag(silk('Scalloped mask binding',[(h*.013,.256,-.025),(h*.036,.252,-.042),(h*.073,.224,-.061),
                    (h*.081,.214,-.087),(h*.078,.207,-.123)],.0027*scale,a if scale<1 else m,parent,2))
        for q in range(4):
            x=.037-.003*q
            flag(silk('Valve louvers',[(h*x,.2603,-.077-.009*q),(h*(x+.012),.257,-.076-.009*q),(h*(x+.026),.2492,-.071-.009*q)],.00198,m,parent,1))

