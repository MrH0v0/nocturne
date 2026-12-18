"""Cinema silhouette based solely on the supplied reference art."""
from studio import *
from crew import crew,livery
import finish
import culture
def front(x):
    u=abs(x)
    return 7.72-1.958*min(u,2.78)-1.189*max(0,u-2.78)
def back(x):
    u=abs(x)
    return -6.93+.38*max(0,u-1.42)-.096*max(0.,1-abs((u-.094)%1.08-.54)/.315)*ease((7.8-u)*.53)
def zbody(x,y,s=1):
    u=abs(x);end=front(x);start=back(x)
    v=clamp((end-y)/max(.03,end-start))
    at=clamp((7.72-y)/14.72)
    taper=ease(v/.14)**.43
    toe=ease((1-v)/.174)**.53
    thin=.044+.251*max(0,1-u/7.978)**.92
    keel=.85*exp(-(u/(1.04+.69*ease((5-y)/4.4)))**2.47)
    chine=ease((3.55-y)*.887)*exp(-((u-1.094)/.457)**2)
    backridge=exp(-(u/.315)**2)*ease((2.8-y)*.704)
    shoulder=exp(-((u-1.978)/1.156)**2)*ease((5.48-y)*.486)
    center=.89*keel+.169*chine+.083*backridge+.156*shoulder
    if s<0:center=.77*keel+.192*chine+.211*shoulder
    fore=min(1.,max(0,7.72-y)/4.84)
    roll=.25+.75*toe
    fade=clamp(sin(pi*v))
    skin=(thin*fade**.67+center*taper*roll)*(.073+.927*fore**.942)
    cheek=.088*ease(v/.024)*ease((1-v)/.13)*(1-.84*ease(u/8.02))*(.32+.68*fore)
    return .057*at-.097*sin(pi*at)+.066*ease((u-2.7)/4.6)+s*(.008+.019*fore+skin+cheek)
def vtx(x,t,s=1,h=.0):
    y=mix(front(x),back(x),t)
    return (x,y,zbody(x,y,s)+s*h)
def on(x,y,h=.004,s=1):return (x,y,zbody(x,y,s)+s*h)
def arcxy(pts,offset=.005,s=1,k=12):
    out=[]
    for a,b in zip(pts,pts[1:]):
        for t in np.linspace(0,1,k,endpoint=False):
            x,y=mix(a[0],b[0],t),mix(a[1],b[1],t)
            out.append(on(x,y,offset,s))
    return out+[on(*pts[-1],offset,s)]
def birdbody(p,m):
    active('05   J36    |    Silhouette')
    alloy=surface('Vesper    •   storm graphite','242d38',.36,.459,.086,pattern=(2.3,'475566',.31),bump=(164,.19,.00061))
    smoke=surface('Vesper    •   gunmetal patch','293140',.38,.442,.11,pattern=(2.4,'445061'),bump=(121,.175,.00078))
    rim=surface('Vesper    •   leading edge','687286',.49,.347,.12,pattern=(3,'3d4658'),bump=(90,.12,.00046))
    shadow=surface('Vesper   •   gap seal','273341',.38,.47)
    j=m['joint']
    # Closed, cambered shell. Even spacing and extra rings at the sharp outer rim.
    finish.weather(alloy,True)
    finish.weather(smoke,False,.543,.978)
    finish.weather(rim,False,.76,1.1)
    xs=np.unique(np.r_[np.linspace(-8,8,411),-2.78,2.78,0])
    tt=np.linspace(0,pi,114);tt=(1-np.cos(tt))/2
    rows=[[vtx(x,t,1) for t in tt]+[vtx(x,t,-1) for t in reversed(tt)] for x in xs]
    hull=grid('Vesper     ·     Sculpted continuous skin',rows,alloy,p,True,False,True)
    culture.opening(hull)
    darklines=[];slivers=[];fast=[];reg=[];pat=[]
    for h in [-1,1]:
        for s in [-1,1]:
            for u0,u1,mat in [(0,.007,rim),(.009,.025,smoke),(.972,1,smoke)]:
                grid('Bevel strip',[[vtx(x,u,s,.003) for u in np.linspace(u0,u1,10)] for x in h*np.linspace(0,7.99,171)],mat,p,rev=(s*h<0))
            for t in [.023,.043,.813,.958,.970]:
                darklines.append([vtx(h*x,t,s,.0065) for x in np.linspace(.001,7.996,183)])
            for x in [.29,.825,1.53,1.84,2.78,3.36,4.99,6.12,7.23]:
                secs=[(.039,.158),(.81,.966)]
                if x<3.1:secs=[(.058,.84),(.873,.967)]
                for f,g in secs:darklines.append([vtx(h*x,t,s,.005) for t in np.linspace(f,g,40)])
            for a,b in [(2.8,4.99),(5.0,6.11),(6.13,7.23),(7.26,7.8)]:
                grid('Inset leaf',[[vtx(h*x,t,s,.004) for x in np.linspace(a,b,37)] for t in np.linspace(.818,.942,11)],smoke,p)
            for a,b in [(1.89,2.75),(2.85,4.93),(5.04,6.09),(6.17,7.22)]:
                darklines.append([vtx(h*x,.148,s,.006) for x in np.linspace(a,b,21)])
                darklines.append([vtx(h*x,.61,s,.006) for x in np.linspace(a,b,23)])
            for x in [1.84,2.78,3.36,4.99,6.12,7.23]:
                for t in np.linspace(.83,.95,8):fast.append(vtx(h*(x+.021),t,s,.007))
            for t in [.061,.821]:
                for x in np.linspace(1.88,7.86,84):fast.append(vtx(h*x,t,s,.007))
            for y in [-5.34,-4.74,-3.42,-2.44,-.63,1.47,2.45,3.44,5.36,6.27]:
                mixx=min((7.72-y)/1.958,1.847)
                darklines.append(arcxy([(0,y),(h*mixx*.83,y),(h*mixx*.91,y-.13)],.006,s))
            for x,y in [(.38,5.1),(.33,5.74),(1.21,3.34),(1.98,-2.63),(2.12,-3.5),(2.89,-1.76),(3.69,-1.382),(.45,-3.5)]:
                darklines.append(arcxy([(h*(x+u),y+v) for u,v in [(0,0),(.025,.053),(.199,.064),(.24,.019),(.232,-.235),(.20,-.263),(.021,-.26),(0,-.22),(0,0)]],.006,s,4))
            for x0 in (.75,1.21,2.30):
                darklines.append(arcxy([(h*x0,front(x0)-.78),(h*(x0+.15),front(x0)-1.56),(h*(x0+.16),-3.7),(h*(x0+.21),-4.15)],.006,s,24))
            for y,x,l in [(5.71,.77,.14),(4.11,1.45,.12),(.09,2.52,.34),(-2.04,3.11,.31),(-2.32,3.11,.31),(-2.28,5.3,.24),(-4.39,4.88,.47)]:
                for k in range(3):reg.append(arcxy([(h*x,y-.029*k),(h*(x+l*(1-.19*k)),y-.029*k)],.011,s,3))
            for w in [1.4,2.36,4.48,6.98]:
                slivers.append([vtx(h*x,.01,s,.011) for x in np.linspace(w,w+.38,11)])
        for x in [.31,.94,1.67,2.71,3.29,4.99,6.12,7.23]:
            y=back(x)
            reg.append([on(h*x,y+.041),on(h*(x+.36),back(x+.36)+.041)])
        for x in [.00,1.035]:
            if h==-1 and x==0:continue
            rows=[]
            for t in np.linspace(0,1,26):
                rows.append([on(h*(x+u*(.457-.084*t)),-6.818+1.83*t,.009+.044*t*(1-abs(u))) for u in np.linspace(-1,1,14)])
            grid('Smoke enamel',rows,m['coal'],p)
            for i in range(12):
                v=(i/11-.5)*.807
                darklines.append([on(h*(x+v*(1-.153*t)),-6.767+1.6*t,.02+.037*t) for t in np.linspace(0,1,13)])
            for t in [.067,.13,.23,.79]:slivers.append(rows[int(t*25)])
        # The single red oculus matches the reference, readable both in shadow and sunlight.
        for s in [1,-1]:
            cx=h*.371;cy=6.137
            path=[(0,.164),(-.067,-.031),(-.056,-.084),(0,-.099),(.056,-.084),(.067,-.031)]
            grid('Ember    ·    red eye',[[on(cx+u*e,cy+v*e,.005,s) for u,v in path] for e in np.linspace(.0001,1,8)],m['ruby'],p,True)
            for radius,mat,off in [(.037,shadow,.008),(.008,m['gold'],.011)]:
                polygon('Oculus',[on(cx+radius*cos(t),cy-.048+radius*sin(t),off,s) for t in np.linspace(0,tau,32,endpoint=False)],mat,p)
        fwd=V(vtx(7.92*h,.123,1,.01))
        ball('Nav glint',fwd,(.025,.065,.016),m['amber'] if h<0 else m['aqua'],p,n=16)
    active('06   J36    |    Etched details')
    chain('Fine breaks · across the coating',darklines,.000914,shadow,p,1)
    chain('Panel breaks',slivers,.0037,rim,p,1)
    chain('Stencil & registration',reg,.0037,m['chalk'],p,1)
    chain('Sealed fasteners',[[v,(v[0]+.006,v[1],v[2])] for v in fast],.0031,smoke,p,0)
    finish.code_marks(p,m)
    return hull
def cockpit(p,m):
    active('07   J36    |    Canopy & witness')
    frame=m['alloy'];k=m['coal'];iv=m['nickel'];rub=m['gasket']
    def bubble(y,t,r=0):
        aa=(y-3.64)/1.847
        s=math.sqrt(max(0.,1-aa*aa))
        x=(.574*s**1.47+r)*sin(t)
        return (x,y,zbody(x,y)+.017+(.499*s**2.89+r)*cos(t))
    rows=[[bubble(y,t) for t in np.linspace(-pi/2,pi/2,53)] for y in np.linspace(1.803,5.48,105)]
    crystal=glass('Vesper · gold interference','d5e3e7',.336,.118,.067)
    from laminate import acrylic
    acrylic(crystal,True)
    gl=grid('Vesper   ·    Dark crystal canopy',rows,crystal,p);gl.visible_shadow=False
    for s in [-1,1]:
        fair=[]
        for y in np.linspace(1.799,5.485,98):
            x,_,z=bubble(y,s*1.49,.014)
            fair.append([on(x*(1.+a*.381),y,.004+.072*(1-a)**1.53) for a in np.linspace(0,1.,13)])
        grid('Recessed crystal frame',fair,m['hull'],p,rev=s<0)
        for t,r,mat in [(1.56,.031,k),(1.49,.025,frame),(1.39,.009,iv),(1.28,.006,frame)]:
            line('Canopy perimeter',[bubble(y,s*t,.015) for y in np.linspace(1.815,5.473,94)],r,mat,p)
        for y in np.linspace(2.27,5.08,27):ball('Lock bolt',bubble(y,s*1.56,.033),.006,iv,p,n=12)
    for y in [2.72,3.018,4.487]:
        line('Vesper   ·   bow',[bubble(y+.083*cos(t),t,.001) for t in np.linspace(-pi/2,pi/2,51)],.031 if y<3.1 else .013,k,p)
        line('Crown seam',[bubble(y+.08*cos(t)-.016,t,.017) for t in np.linspace(-pi/2,pi/2,51)],.008,iv,p)
    zz=zbody(0,3.705)+.243
    culture.cabin(p,m,zz,bubble)
    costume=m.copy()
    costume['visor']=culture.witness(m)
    pilot=crew('Witness     ·    inverted',p,(0,3.69,zz),1.,costume,True)
    box('Backwall',(0,3.019,zz-.214),(.79,.34,.403),k,p,.09)
    box('Binnacle',(0,4.292,zz-.265),(.807,.354,.31),rub,p,.056)
    for h in [-1,1]:
        box('Coaming',(h*.425,3.72,zz-.3),(.159,1.416,.22),m['alloy'],p,.052)
        # Reserve one continuous painted panel beyond the trim, clear of both
        # bowed metal lips and the two long engraved seams.
        livery(p,m,lambda u,v,d:on(h*(1.074-(v-10)*.0109),3.78+h*(u-15)*.0114,.00254+d*.00057),True,'cockpit sill')
        for i in range(12):
            box('Glass telltale',(h*.39,3.39+i*.062,zz-.169),(.013,.018,.006),m['aqua'] if i in [1,5,6,9] else k,p)
    for h in [-1,1]:
        li=light('Instruments',(h*.251,3.942,zz+.067),(0,3.73,zz+.048),2.49 if h==1 else 2.05,'b2e6ff' if h==1 else 'ffa474',.198,p)
        li.visible_glossy=False
        keys(li.data,'energy',[(1,1.21),(40,2.66),(54,3.72),(62,6.67 if h==1 else 5.1),(70,.34),(82,0.),(106,.47),(135,.95)])
    l=light('Witness   ·   amber eyeline',(-.231,3.822,zz+.209),(0,3.746,zz+.121),0,'ffb47c',.192,p,width=.062)
    l.visible_glossy=False
    keys(l.data,'energy',[(1,0),(41,.13),(53,1.08),(59,1.81),(64,1.58),(71,.09),(81,0),(122,0),(135,.28)])
    return pilot
def craft(m):
    active('05   J36    |    Silhouette')
    p=anchor('VESPER   ·   flight master')
    body=anchor('Airframe',p)
    birdbody(body,m); cockpit(body,m)
    # Camera-relative path in the hunter's moving reference frame.
    keys(p,'location',[(1,(.8,-23.,16.1)),(25,(.55,-14.,14.3)),(38,(.05,-6.,12.44)),(55,(-.53,-.9,11.68)),(69,(-.45,.12,11.26)),(86,(-.32,.85,11.07)),(96,(-.19,1.73,11.1)),(104,(.014,5.22,11.11)),(112,(.45,12.82,11.44)),(121,(1.91,26.36,11.94)),(134,(4.4,48.11,13.01)),(144,(5.03,68.21,13.32))])
    keys(p,'rotation_euler',[(f,(R(a),R(b),R(c))) for f,a,b,c in [
        (1,-3,188,6),(36,1,182,4),(61,1,179,2),(79,1,180,2),(96,1,180,1),(102,1,180,0),(110,3,161,-4),(117,4,119,-8),(122,4,80,-10),(129,2,39,-7),(135,1,19,-4),(144,0,6,1)]])
    for f,offset in [(55,.25),(69,.53),(86,.628),(96,.681)]:
        bpy.context.scene.frame_set(f)
        key(p,'location',f,tuple(p.location+V((offset,.26,.744))))
    return p,body

