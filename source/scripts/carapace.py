"""Organic texture, bending shell folds and veining for the apparition."""
from studio import *
import finish
def antique(q):
    for name in ('chitin','scute','os','lacquer','sable','tendon','membrane','pearl'):
        mat=q[name];t=mat.node_tree
        pp=t.nodes.get('Principled BSDF')
        setin(pp,'Coat Weight',.121 if name!='lacquer' else .179)
        setin(pp,'Coat Roughness',.224 if name!='membrane' else .292)
        setin(pp,'Metallic',.183 if name!='os' else .04)
        r=next(n for n in t.nodes if n.type=='MAP_RANGE')
        setin(r,'To Min',.552 if name!='lacquer' else .44)
        setin(r,'To Max',.290 if name not in ('sable','membrane') else .377)
        tex=next(n for n in t.nodes if n.type=='TEX_COORD')
        ws=1.5 if name=='membrane' else 2.42
        coord=finish.mapped(t,tex.outputs['Object'],(ws,.43*ws,ws),(1.46,.22,-.03),-1443,-644)
        grain=node(t,'ShaderNodeTexNoise',-1178,-659,Scale=4.9,Detail=7.6,Roughness=.588,Distortion=1.268)
        t.links.new(coord,grain.inputs[0])
        gate=finish.calc(t,grain.outputs[0],3.06,-1.591,-863,-618)
        ss=node(t,'ShaderNodeTexVoronoi',-1139,-1080,Scale=8.63,Randomness=.843)
        ss.feature='DISTANCE_TO_EDGE'
        t.links.new(coord,ss.inputs['Vector'])
        vc=node(t,'ShaderNodeMapRange',-779,-1011,From_Min=.003,From_Max=.077,To_Min=.54,To_Max=1.)
        plug(t,ss,'Distance',vc,0)
        ridges=finish.op(t,vc.outputs[0],gate,'MULTIPLY',-542,-818)
        var=finish.calc(t,ridges,.91,.998,-329,-771)
        tint=node(t,'ShaderNodeMixRGB',-24,-871);tint.blend_type='MULTIPLY'
        setin(tint,0,.66);t.links.new(pp.inputs['Base Color'].links[0].from_socket,tint.inputs[1]);t.links.new(var,tint.inputs[2]);plug(t,tint,0,pp,'Base Color')
        bump=finish.layer(t,ridges,.0097,.374,-241,-594,pp.inputs['Normal'].links[0].from_socket)
        lift=finish.layer(t,vc.outputs[0],.0044,.256,67,-522,bump)
        t.links.new(lift,pp.inputs['Normal']);pp.location=(399,95)
        t.nodes.get('Material Output').location=(738,57)
def flesh(root,rank,handed,q,e,w,scale):
    # A thin, webbed ligament connects humerus to forearm, where pairs of long folds overlap.
    rng=random.Random(5980+rank)
    a=V((0,0,0));z=V((0,0,.069*scale))
    span=.46 if rank in (1,2) else .287
    def web(s,t):
        aa=e.lerp(a,span*s)
        bb=e.lerp(w,span*s*.852)
        u=aa.lerp(bb,t)
        u+=z*(.816*sin(t*pi)-.65*sin(s*1.67)+.182*cos(12*t+s))
        return u.lerp(e,(.396*sin(t*pi))*(.546+.481*s))
    grid('Patagium',[[web(s,t) for t in np.linspace(.0,1.,29)] for s in np.linspace(.036,1.,23)],q['sable'],root)
    for t in np.linspace(.118,.914,5):
        line('Under the fold',[(*web(s,t),.609+.379*sin(s*2.6)) for s in np.linspace(.008,.969,17)],.0165*scale,q['tendon'],root,2)
    line('Patagial edge', [(*web(.99,t),.61+.33*sin(4*t)) for t in np.linspace(.0,1.,25)],.024*scale,q['chitin'],root,2)
    # Cantilevered chitin blades, like a cicada's knee, never a spherical bearing.
    tab=(e-w).normalized()
    n=tab.cross(V((0,0,1))).normalized()
    for i in range(3):
        l=scale*(.286-i*.069)
        o=e+n*(i-1)*scale*.111
        tube('Epiphysis',[(*(o-tab*.21),.056*scale,.037*scale),(*(o+z*.64),.12*scale,.094*scale),
             (*(o+z*1.43+tab*l),.072*scale,.056*scale),(*(o+z*1.94+tab*l*1.59),.003,.003)],q['chitin'] if i!=1 else q['scute'],root,n=14)
    if rank<7:
        for i in range(5):
            off=n*scale*rng.uniform(-.129,.116)
            pts=[]
            for t in np.linspace(0.,1.,23):
                pt=w.lerp(e,t)+z*(1.17+.318*cos(6*t)+1.042*t)+off*(1+.24*sin(t*pi))
                pt+=n*.014*math.sin(4*t+rank+i)
                pts.append((*pt,.17+.81*sin(pi*t)**.59))
            line('Long forearm tendon',pts,.021 if i==1 else .0134,q['tendon'] if i in [0,3] else q['scute'],root,1)
def diadem(root,q):
    # Pinched, tear-shaped cavities sit behind the blind forehead and under the actual hands.
    active('08   VEIL    |    Sclerites')
    mat=q['chitin'];sinew=q['tendon'];spine=q['sable'];socket=q['socket']
    for h in (-1,1):
        foil=[]
        for k in range(7):
            phi=k/6
            path=[(h*(.54-.079*phi),5.635+.13*phi,.653,.092),(h*(.896-.035*phi),6.068+.111*phi,1.007+.286*phi,.12),
                  (h*(.786-.04*phi),6.714-.071*phi,1.042+.304*phi,.127),(h*(.55-.392*phi),7.227-.293*phi,.788+.369*phi,.08),
                  (h*(.147-.109*phi),7.38-.35*phi,.729+.439*phi,.018)]
            tube('Auricle',path,q['scute'] if k%2 else spine,root,17,7)
            foil.append([(*x[:3],.114+x[3]*3) for x in path])
        for i in (1,5):
            silk('Tympanum',foil[i],.0194,q['os'],root,1)
        tube('Facial keel',[(h*.11,5.86,1.61,.14,.105),(h*.381,6.15,1.376,.115,.168),(h*.64,6.49,1.371,.111,.083),
            (h*.4,6.903,1.219,.082,.055),(h*.086,7.013,1.119,.01,.004)],mat,root,n=18,axis=(1,0,0))
        for i in range(3):
            y=6.33+i*.229;x=.313+.047*cos(i*3.4)
            z=1.327-.013*i;rad=.087 if not i else .046
            ball('Lacrimal indentation',(h*x,y,z),(rad*1.68,rad*1.51,rad),sinew,root,n=28)
            ball('Lacrimal bead',(h*x,y,z+.057),(rad*1.403,rad*1.408,rad*.961),socket,root,n=28)
            ball('Inverted reflection',(h*x+.014,y+.018,z+.054+rad*.962),(rad*.31,rad*.139,rad*.169),q['ember'],root,n=14)
        for j in range(6):
            phi=j/5
            path=[(h*1.28,1.44+phi*.33,1.01,.006),(h*(1.726+phi*.279),2.377,.686+.12*phi,.056),
             (h*(1.961+.073*j),3.749,.581+.43*phi,.072),(h*(1.587+.307*phi),4.828,.642+.342*phi,.046),
             (h*.946,5.481+.26*phi,.779+.151*phi,.029),(h*.709,5.908+.18*phi,.869,.002)]
            tube('Visceral rib',path,mat if j%4 else q['tendon'],root,n=11)
    for u in range(7):
        t=u/6
        tube('Soft palate',[(h*(.224+.171*t),6.215+t*.501-.083*abs(h),1.352+.021*t+.085*cos(h*1.57),.011+.014*(1-h*h)) for h in np.linspace(-1.,1.,8)],q['tendon'] if u%3 else mat,root,n=10)

