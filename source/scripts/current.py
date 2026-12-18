from edit import *
import atmos
def quarry(S):
    # A full stroke with an asymmetric beat and a short glide on the gust.
    anchors=group('Wyvern   |   shoulder')
    def phase(f):
        return (f-156.)*tau/43.+.37*sin((f-156.)*.072)+pi*.5
    for o in anchors:
        h=1 if o.location.x>0 else -1
        o.animation_data_clear()
        values=[]
        for f in range(69,231,2):
            a=phase(f)+h*.047
            beat=sin(a-.165*cos(a))
            feather=sin(a-.89)
            y=-h*(10.7+(20.+3.1*sin(.08*f))*beat+2.1*feather)
            values.append((f,(R(4.2+4.1*cos(a)+1.7*feather),R(y),R(h*(3.-8.*cos(a-.19))))))
        keys(o,'rotation_euler',values)
        # Flex at the distal wing on the downstroke. The splines and patagium
        # receive the same radial field, including the hot edges.
        for g in o.children:
            if g.type not in ('MESH','CURVE'):continue
            if not g.name.startswith(('Wing · extensor','Living ember','Patagium','Digit','Veins','Thumb hook')):continue
            g.shape_key_add(name='Spread')
            flex=g.shape_key_add(name='Pressure at the tip')
            flex.slider_min=-1.
            for pt in flex.data:
                x=abs(pt.co[0]);q=clamp((x-.88)/3.)
                pt.co[2]+=.491*q*q
                pt.co[1]-=.059*q*q+.167*max(0.,-pt.co[1]-1.1)*q
            keys(flex,'value',[(f,.905*cos(phase(f)-.33+h*.061)) for f in range(69,231,3)])
    for i,o in enumerate(sorted(group('Caudal joint'),key=lambda x:x.name)):
        o.animation_data_clear()
        keys(o,'rotation_euler',[(f,(R(10.*sin(.103*f-i*.749)+3.1*sin(i)),R(1.7*cos(f*.121-i*.33)),R(11.3*cos(.092*f-i*.643)))) for f in range(66,233,3)])
    # Release location from the deformed wings. The particles detach before drifting astern.
    edges=group('Living ember')
    rnd=random.Random(118)
    ashes=group('Shedding · windblown')
    for i,k in enumerate(range(70,219,5)):
        S.frame_set(k)
        for obj1 in ashes[i::30]:
            obj1.animation_data_clear()
            w=rnd.choice(edges)
            sp=rnd.choice([s for s in w.data.splines if len(s.points)>5])
            offset=sum(len(s.points) for s in list(w.data.splines)[:list(w.data.splines).index(sp)])
            it=rnd.randint(0,len(sp.points)-1)
            a=sp.points[it].co.xyz
            flex=w.data.shape_keys.key_blocks[1]
            co=a.lerp(flex.data[offset+it].co,flex.value)
            pos=w.matrix_world@co
            wind=V((rnd.uniform(-.021,.023),rnd.uniform(.094,.265),rnd.uniform(-.006,.096)))
            life=rnd.randint(9,24);t=k+rnd.randint(0,1)
            if max(85,t)>min(216,t+life):
                obj1.hide_viewport=True;obj1.hide_render=True
                continue
            vis2(obj1,max(85,t),min(216,t+life))
            keys(obj1,'location',[(t+j,pos+wind*j+V((.00036*j*j,0.,-.0027*j*j))) for j in [0,life//3,life]])
            sizekeys(obj1,[(t,.013),(t+2,1.23),(t+life//2,.98),(t+life,.013)])
def storm_age(t,tag,profile,gain):
    mt=mat(tag+' · '+str(t));nt=mt.node_tree
    nt.animation_data_clear()
    a=next(n for n in nt.nodes if n.type=='MIX_SHADER')
    keys(a.inputs[0],'default_value',[(f,gain*clamp(x)) for f,x in profile])
def electric(t,profile):
    storm_age(t,'Lightning',profile,.842)
    storm_age(t,'Branches',profile,.69)
    for o in group('Leader   ·   %03d'%t):
        o.animation_data_clear();vis2(o,profile[0][0],profile[-1][0])
def air(S,a,b):
    # The shutter samples free travelling drops. New cohorts cross at a
    # different depth, length and focus rather than being held on the lens.
    rng=random.Random(9867)
    for ob in group('Rain   ·   depth'):
        ob.animation_data_clear()
        ob.hide_render=True;ob.hide_viewport=True
    for cam,start,end,angle,ref in [(a,85,216,-170.,147),(b,301,420,-48.,387),(b,605,684,-48.,657),(b,745,852,-46.,803)]:
        S.frame_set(ref)
        warm=start>600
        mats=[]
        for j,(dep,number,radius,ang,rate) in enumerate([(3.21,277,.00049,angle-.4,.041),(1.793,132,.00066,angle+1.3,.069),(.942,51,.00093,angle-3.07,.102)]):
            if cam==a:dep*=.542
            m,n=atmos.streak_material('ffcd93' if warm else 'b8d8f5',1.03+.49*j,.163+.019*j,'Backscatter  /  drops')
            if cam==a:keys(n.inputs['Strength'],'default_value',[(85,1.44),(149,1.66),(155,4.39),(157,3.45),(160,1.42),(166,2.27),(173,1.36),(216,1.19)])
            if warm:keys(n.inputs['Color'],'default_value',[(603,col('d5dcff')),(627,col('ffb873')),(697,col('ffdbab')),(812,col('f5b987')),(850,col('dae2ff'))])
            fac=dep*18/cam.data.lens;axis=V((cos(R(ang)),sin(R(ang)),.027))
            for bat in range(3):
                interval=24-2*j
                for begin in range(start-interval+bat*interval//3,end+1,interval):
                    final=begin+interval
                    if final<=start:continue
                    groups=[]
                    for s in range(number//3):
                        x=rng.uniform(-1.94,1.94);y=rng.uniform(-1.47,1.47)
                        center=V((x*fac,y*fac,-dep*rng.uniform(.871,1.276)))
                        v=axis+V((.041*x,.037*y,0.))
                        d=v*fac*rng.uniform(.028,.111)*(.68+.228*j)
                        rd=rng.uniform(.137,1.17)
                        groups.append([(*center,rd*.05),(*(center+d*.193),rd),(*(center+d*.667),rd*.35),(*(center+d),rd*.016)])
                    weight=.86+rng.random()*.26
                    o=chain('Passing droplets',groups,radius*fac,m,cam,0);atmos.no_reflect(o)
                    vis2(o,max(start,begin),min(end,final))
                    keys(o,'location',[(f,(f-begin-interval/2)*axis*rate*fac*weight) for f in [begin-2,final+2]])
                    keys(o.data,'bevel_depth',[(f,k*radius*fac) for f,k in [(begin,.05),(begin+4,1.),(final-4,1.),(final,.05)]])
def downrange():
    # Faint step, bright return stroke and a slower decay in the cloud.
    # The camera changes focal length during the echo, not the world position of the flash.
    trace=[(384,0.),(389,.024),(391,.127),(392,.312),(393,.547),(394,.236),(396,.073),(399,.005),(402,0.),
           (476,0.),(479,.057),(480,.169),(481,.97),(482,.538),(483,.207),(485,.027),(489,0.),
           (502,0.),(503,.049),(504,.153),(505,.625),(506,.36),(508,.057),(512,.0)]
    fade=[(822,.0),(827,.033),(830,.193),(832,.703),(833,.337),(835,.082),(838,.048),(842,.013),(846,.25),(849,1.),(851,.793),(852,.593),(853,0.)]
    before=[(853,.182),(855,.067),(856,.473),(857,.656),(858,.282),(859,.097),(862,.0)]
    depth=[(878,0.),(881,.019),(883,.101),(884,.372),(885,1.),(886,.408),(888,.146),(891,.003),(892,.0)]
    after=[(893,0.),(896,.046),(898,.427),(899,.193),(901,.047),(903,.0)]
    for ref,vals in [(59,trace),(98,fade),(104,before),(111,depth),(114,after)]:electric(ref,vals)
    shadow=get('Occultation').data
    shadow.animation_data_clear()
    keys(shadow,'energy',[(f,142000.*v) for f,v in [(1,.0),(364,.0),(387,.043),(391,.206),(393,.439),(394,.33),(397,.205),(401,.054),(409,.0),
           (464,.0),(475,.025),(478,.132),(481,1.007),(482,.667),(485,.331),(492,.121),(496,.041),(501,.107),(505,.583),(506,.434),(512,.113),(524,.004),(536,.0),
           (611,.0),(619,.025),(622,.184),(624,.809),(626,.53),(631,.157),(644,.0),(723,.0),(792,.0),
           (813,.038),(824,.071),(829,.214),(832,.533),(833,.391),(839,.103),(843,.112),(846,.46),(849,1.29),(851,1.091),(852,.903),(853,.0)]])
    silver=get('In the cloud').data
    silver.animation_data_clear()
    keys(silver,'energy',[(f,44000.*v) for f,v in [(1,.0),(852,.0),(853,.347),(855,.251),(857,.735),(859,.325),(864,.083),(871,.0),(873,.173),(876,.063),
           (878,.017),(882,.187),(883,.362),(885,1.37),(886,.887),(889,.411),(893,.077),(895,.048),(898,.511),(899,.301),(903,.094),(908,.0),(918,.0),(920,.043),(923,.181),(928,.073),(934,.0)]])
def setup(S,hunter,a,b,c,d,p,info):
    active('24   WEATHER    |    Vectors')
    quarry(S)
    first=[(148,0.),(151,.013),(153,.07),(155,.786),(156,1.),(157,.447),(159,.062),(161,.022),(164,.314),(165,.091),(168,.0)]
    electric(19,first)
    flash=get('Distant rumbles').data
    flash.animation_data_clear()
    keys(flash,'energy',[(f,56300*v) for f,v in first])
    downrange()
    air(S,a,b)
    S.frame_set(1)

