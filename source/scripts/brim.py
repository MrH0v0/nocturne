"""Rolled visor brow with recessed cam covers and a closed return at the temple."""
from edit import *
def return_arc(cap):
    metal=mat('Cuff   /   machined')
    rubber=mat('Cuff   /   oil resistant')
    slate=mat('Seal   /   black fluoropolymer')
    rim=mat('Tarnish  /  smoke nickel')
    matte=surface('Return    /    charcoal crown','0d1117',.275,.387,.224,pattern=(228,'272f35'),bump=(799,.134,.00016))
    def shell(t,v,add=0.):
        # Starting lip at the upper edge of the actual lens. The rear edge
        # rolls down *into* the painted shell at its own latitude.
        a=t*1.408
        b=abs(sin(a))
        x=sin(a)*.2066
        y=cos(a)*.1912+.0014
        z=.018+.1131*(1-.36*b*b)+.04*b**3-.015*cos(a*1.9)
        z-=.0121*ease((b-.951)/.066)
        tangent=V((x,y,z))
        # A little more room at the bridges over the pivots.
        z0=.143+.0037*cos(a*3.65)-.035*b**3
        c=sqrt(max(.001,1-((z0-.01)/.199)**2))
        anchor1=V((.181*c*sin(a),.198*c*cos(a)-.019,z0))
        lift=V((sin(a)*.0093,cos(a)*.0047,.0147-.00365*b))*sin(pi*v)
        return tangent.lerp(anchor1,v)+lift+V((.48*sin(a),.14*cos(a),.92))*add
    uv=np.linspace(-1.,1.,223)
    obj0=grid('Habit  /  brow fillet',[[shell(t,v) for t in uv] for v in np.linspace(.0,1.,35)],matte,cap,rev=True)
    b=obj0.modifiers.new('Plies','SOLIDIFY');b.thickness=.0068;b.offset=-1.
    bevel(obj0,.000883,3)
    for pos,r,m in [(.024,.0022,rubber),(.136,.00073,rim),(.879,.00131,rubber)]:
        line('Habit  /  crowned trim',[shell(t,pos,.00046) for t in uv],r,m,cap,3)
    for h in [-1.,1.]:
        for i in (0,1,2):
            t=h*(.319+i*.279)
            f=.444-.068*i
            anchor0=shell(t,f)
            dt=shell(t+.0011,f)-shell(t-.0011,f)
            du=shell(t,f+.0011)-shell(t,f-.0011)
            axis=du.cross(dt).normalized()
            if axis.z<0:axis=-axis
            for r,w,p,mt,n in [(.00531,.00236,.000319,rubber,35),(.00389,.00171,.00153,rim,38),(.00298,.0012,.00219,metal,37),(.00149,.00047,.00266,rubber,6)]:
                disc('Habit  /  sunken fastener',anchor0+axis*p,axis,r,w,mt,cap,n,.000278)
            track=[]
            for a in np.linspace(0,tau,44,endpoint=False):
                track.append(anchor0+.0067*(dt.normalized()*sin(a)+axis.cross(dt.normalized())*cos(a))+axis*.000068)
            line('Habit  /  score',track,.000218,rubber,cap,1,True)
        # The moulding wraps around the temple on both sides. The edge returns
        # under the gasket. Nothing hangs above the visor in a three-quarter view.
        sections=[]
        for q in np.linspace(0.,1.,43):
            profile=[]
            for a in np.linspace(0.,tau,51,endpoint=False):
                rad=.5+.5*cos(a)
                x=.1987-.0031*q+.0062*sin(pi*q)+.0071*sin(a)
                y=mix(.039,.028,q)+rad*(.033+.0074*sin(pi*q))
                z=.1496-.079*q-.0062*cos(a)**2+.0007*sin(a*.99)
                profile.append((h*x,y,z))
            sections.append(profile)
        corner=grid('Habit  /  visor stop',sections,matte,cap,True,rev=h<0,close=True)
        bevel(corner,.00193,3)
        rail=[V(row[13]) for row in sections]
        line('Habit  /  guide',rail,.00208,rubber,cap,3)
        for j in [9,23]:
            center=V(sections[j][13])
            for r,dx,w,mt,n in [(.0067,.0,.0024,slate,43),(.00461,.0014,.00176,rim,43),(.00214,.00229,.000418,rubber,6)]:
                disc('Habit  /  pivot',center+V((h*dx,0.,0.)),(h,0.,0.),r,w,mt,cap,n,.00029)
        for i in range(5):
            q=31+i
            path=[V(p)+V((h*.000149,0.,0.)) for p in sections[q][7:19]]
            line('Habit  /  witness mark',path,.000556,slate,cap,2)
