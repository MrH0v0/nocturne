"""Dress the space behind each actor. The cushion and the crown remain
separate while the performer tilts up. Keep the eye contact and camera marks.
"""
from edit import *
def visible(obj,visitor):
    if visitor:
        for prop in ('hide_render','hide_viewport'):keys(obj,prop,[(1,False),(641,True),(853,False)])
    else:vis2(obj,1,300)
def fit(S,info):
    active('34   WARDROBE    |    The air behind the crown')
    artists=[get('Hunter · lead'),get('Hunter · second'),next(o for o in S.objects if o.get('costume')=='CN')]
    for j,actor in enumerate(artists):
        cn=(j==2)
        offset=.218 if cn else .197
        before=set(actor.children_recursive)
        for body in list(actor.children):
            if body.name.startswith(('Rear shell','Seat wiring','Seat cheek','Recessed pin','Seat rail','Headrest','Harness anchor')):
                pos=body.location.copy()
                body.location=pos+V((0.,-offset,0.))
            if body.name.startswith(('Harness webbing','Headrest piping')):
                body.animation_data_clear();body.hide_viewport=True;body.hide_render=True
            elif body.name.startswith('Seat tub'):
                body.location=V((0.,-.450 if cn else -.429,-.549))
                body.rotation_euler.x=R(12.)
        # Cloth collar on both sides of a continuous, recessed head pad.
        steel=mat('Cuff   /   machined')
        graphite=mat('Seal   /   black fluoropolymer')
        web=mat('Suit   |   web')
        nylon=mat('Suit   |   trim')
        matte=mat('Cuff   /   oil resistant')
        body=next(o for o in actor.children if o.name.startswith('Headrest') and o.type=='MESH')
        if not cn:
            body.data=body.data.copy()
            body.data.materials[0]=web
        # Rolled edge, with an outboard seam and a line of depressed stitches.
        for h in [-1.,1.]:
            def welt(rho,z=0.):
                side=abs(cos(rho))**.193
                top=abs(sin(rho))**.203
                p=V((h*.192*side,.0621+z,(.178*top if rho>=0. else -.178*top)))
                return body.location+body.rotation_euler.to_matrix()@p
            seams=[]
            for a in np.linspace(-pi/2,pi/2,321):
                seams.append(welt(a))
            line('Pad   /   hidden cord',seams,.0036,graphite,actor,2)
            # A single unbroken ribbon rolls over the buckle. Tiny overlock
            # and ribbing catch the light at the shoulders of each loop.
            path=np.array(smooth([(h*x,y-offset,z) for x,y,z in [
                (.182,-.246,.024),(.178,-.209,.091),(.172,-.179,.142),(.17,-.184,.173),
                (.168,-.214,.184),(.165,-.278,.195),(.161,-.333,.211),
                (.154,-.38,.202),(.151,-.412,.166),(.155,-.414,.131),(.151,-.403,.089)]],10))
            def ribbon(i,u,add=0.):
                pt=V(path[i])
                dy,dz=(V(path[min(i+1,len(path)-1)])-V(path[max(i-1,0)]))[1:]
                n=V((0.,dz,-dy)).normalized()
                cu=.00186*(1.-u**2)+.00044*sin(31.*u+i*.062)+.00031*sin(i*1.973+u*1.206)
                return pt+n*(add+cu)+V((h*.0176*u,.0013*u,.00014*u))
            rows=[[ribbon(i,u) for u in np.linspace(-1.,1.,15)] for i in range(len(path))]
            band=grid('Pad   /   belt around roller',rows,web,actor,rev=h>0)
            thick=band.modifiers.new('Woven relief','SOLIDIFY');thick.thickness=.00266
            for s in [-1.,1.]:
                line('Pad   /   bound hem',[ribbon(i,s,.00084) for i in range(len(rows))],.00108,graphite,actor,1)
                chain('Pad   /   upholstery thread',[[ribbon(i,s*.817,.00088),ribbon(i+1,s*.821,.00088)] for i in range(6,len(rows)-1,3)],.000341,nylon,actor,1)
            fibres=[[ribbon(i,u,.00034) for i in range(len(rows))] for u in np.linspace(-.81,.81,18)]
            chain('Pad   /   weave',fibres,.000137,nylon,actor,0)
            rod=V((h*.173,-.214-offset,.164))
            for t,stroke,r,mt in [(0.,.057,.0084,matte),(.025,.008,.011,steel),(-.025,.008,.011,steel)]:
                disc('Pad   /   spool',rod+V((t,0.,0.)),(1.,0.,0.),r,stroke,mt,actor,37,.00062)
            disc('Pad   /   hex',rod+V((h*.029,0.,0.)),(1.,0.,0.),.0057,.0018,matte,actor,6,.00041)
            if not cn:
                # The sides curve forward around a recessed central cushion.
                # Leave space at the ear for the head to tilt back into frame.
                def bolster(t,u,d=0.):
                    z=.148-.331*t
                    w=.042*sin(pi*t)**.8
                    front=-.264+w*.31+.0173*sin(2.63*pi*t)-.024*cos(t*pi*2)
                    rear=-.456+.062*t
                    y=mix(rear,front,u)-.009*cos(pi*t)*sin(u*pi)
                    x=.239+.016*u+.022*t*t+.0088*sin(pi*t)*sin(pi*u)+d
                    return V((h*x,y,z-.027*u*u-.048*t*u))
                steps=np.linspace(0.,1.,53)
                pattern=[[bolster(t,u) for u in np.linspace(0.,1.,27)] for t in steps]
                side=grid('Pad   /   swept surround',pattern,web,actor,rev=h>0)
                m=side.modifiers.new('Upholstery','SOLIDIFY');m.thickness=.023;m.offset=0.
                bevel(side,.0032,3)
                line('Pad   /   rolled shoulder cap',[bolster(t,1.,.0006) for t in steps],.0126,matte,actor,4)
                line('Pad   /   bolstered edge',[bolster(t,.891,.0118) for t in steps],.00181,graphite,actor)
                seam=[[bolster(t,.812,.0121),bolster(t+.0128,.812,.0121)] for t in np.linspace(.041,.933,40)]
                chain('Pad   /   grey tie',seam,.000651,nylon,actor,1)
                for t in (.102,.852):
                    top=bolster(t,.186,.012)
                    disc('Pad   /   flat nickel rivet',top,(h,0,0),.0096,.0033,steel,actor,36,.0011)
                    disc('Pad   /   key',top+V((h*.0019,0.,0.)),(h,0,0),.00411,.00082,graphite,actor,6,.0002)
                # A continuous dark gusset joins the back pad to the shoulder.
                # Seen in profile it keeps a bright slit of sky from reading
                # as a reflection painted on the costume.
                def inset(v,u):
                    y=mix(-.473+.043*v,-.202+.083*v-.0134*cos(pi*v),u)
                    z=.024-v*.469-.023*u-.022*sin(pi*u)
                    x=.2326+.0138*u+.0098*v+.0109*sin(pi*v)*sin(pi*u)
                    return V((h*x,y,z))
                coords=np.linspace(0.,1.,44)
                quarter=grid('Pad   /   back support',[[inset(v,u) for u in np.linspace(.0,1.,19)] for v in coords],matte,actor,rev=h>0)
                layer=quarter.modifiers.new('Compressed felt','SOLIDIFY')
                layer.thickness=.0179;layer.offset=0.
                bevel(quarter,.0021,2)
                line('Pad   /   support ridge',[inset(v,1.) for v in coords],.00921,graphite,actor,2)
                for t in [.439,.487,.739]:
                    line('Pad   /   cover seam',[inset(v,t)+V((h*.009,0.,0.)) for v in coords],.00187,web,actor,2)
            # Soft triangular gussets behind each shoulder meet the recessed cushion.
            rows=[]
            for t in np.linspace(0.,1.,47):
                r=[]
                for u in np.linspace(0.,1.,16):
                    x=(.226+.065*t+.016*sin(pi*t)+.069*u)*h
                    y=-.224-offset+.068*t+.157*u*t-.039*u
                    z=.066-.58*t-.109*u-.039*sin(t*3.14)
                    r.append(V((x,y,z)))
                rows.append(r)
            g=grid('Pad   /   arched bolster',rows,matte,actor,rev=h<0)
            g.modifiers.new('Flank','SOLIDIFY').thickness=.025
            line('Pad   /   shoulder roll',[r[-1] for r in rows],.0074,web,actor,2)
        for ob in set(actor.children_recursive)-before:
            if ob.type in ('MESH','CURVE'):visible(ob,cn)
    info('wardrobe clearance',len(group('Pad   /   belt around roller')))
