"""Between the two canopies. A cool moving break in the clouds travels down
the upper surface, then the shallow focal plane leaves the actor for the hand."""
from edit import *
import atmos
def lightset(label,targets):
    c=bpy.data.collections.new('LINK  /  '+label)
    for ob in targets:
        if ob.type in ('MESH','CURVE','CURVES'):c.objects.link(ob)
    assert len(c.objects)>0,label
    return c
def bank(label,parent,collection,pos,target,tint,size,height,offset,curve,tilt=0):
    src=V(pos);dest=V(target)
    o=light('Passage   /   '+label,src,dest,0.,tint,size,parent,width=height)
    o.data.shape='ELLIPSE';o.light_linking.receiver_collection=collection
    # The edge of the bright bank moves a little faster than its diffuse bounce.
    keys(o.data,'energy',curve)
    for f,w in offset:
        o.location=src+V(w)
        orient(o,dest,R(tilt+w[0]*4.3))
        key(o,'location',f,o.location);key(o,'rotation_euler',f,o.rotation_euler)
    return o
def crossing(S,hunter,b,p):
    active('28   WEATHER    |    Silver under the leading edge')
    skin=lightset('silver wash',[o for o in get('Airframe').children_recursive if not o.name.startswith('Vesper   ·    Dark crystal canopy')])
    contact=lightset('collar',get('Hunter · lead').children_recursive)
    # Keep a sliver of sky between the crown and the inverted canopy throughout.
    origin=V((.003,1.786,.827))
    keys(b,'location',[(fr,origin+V(w)) for fr,w in [(300,(.024,.016,.014)),(317,(.012,.042,.031)),(356,(.018,.079,.045)),(396,(.035,.081,.038)),
        (420,(.031,.072,.033)),(604,(.021,.063,.049)),(678,(.013,.049,.023)),(745,(.006,.034,.007)),(826,(.022,.019,.017)),(852,(.037,.029,.002))]])
    # A small drift reveals the fractured end of the far wing without
    # abandoning the helmet and bow that establish the observer's position.
    keys(b.data,'shift_x',[(300,.007),(344,.019),(382,.024),(420,.019),(605,.018),(673,.012),(745,.003),(846,.0)])
    keys(b.data,'shift_y',[(300,.009),(348,-.001),(386,-.017),(420,-.008),(605,-.004),(690,.006),(745,.011),(846,.021)])
    for fc in curves(b.data):
        if fc.data_path=='lens':
            for point in fc.keyframe_points:
                f=point.co[0]
                k=.939 if f<=420 else .987 if f<=690 else .953
                point.co[1]*=k;point.handle_left[1]*=k;point.handle_right[1]*=k
            fc.update()
    b.data.dof.aperture_fstop=11.3
    # Umbra, caustic rim and a separate diffuse fill. All softboxes have real depth.
    move=[(300,(-2.4,-2.11,.654)),(360,(.18,-.35,.01)),(393,(1.336,.36,.142)),(429,(1.861,.432,.311)),(537,(2.5,1.,1.3))]
    bank('scattered light',p,skin,(-7.719,5.34,5.41),(0.,2.07,.579),'acd4ff',8.61,1.729,move,
         [(300,0.),(301,288.),(324,541.),(348,803.),(371,645.),(385,407.),(391,756.),(393,1687.),(395,1013.),(400,589.),(414,456.),(433,632.),(471,297.),(503,149.),(527,84.),(541,0.)],23.)
    bank('ribbon on the skin',p,skin,(6.57,-2.7,3.914),(0.,1.,.31),'9fceff',9.6,.475,move,
         [(300,0.),(301,186.),(349,451.),(368,590.),(388,394.),(393,1134.),(396,634.),(416,567.),(438,244.),(465,129.),(494,37.),(514,0.)],-22.)
    bank('red interior',p,skin,(-2.913,-8.3,2.773),(.0,-2.,.333),'ffbc91',6.1,.232,move,
         [(300,0.),(301,178.),(319,261.),(332,201.),(367,376.),(384,178.),(402,172.),(422,36.),(435,0.)],-17.)
    bank('twill at the collar',hunter,contact,(.658,1.502,1.683),(0.,.718,1.189),'a2ceff',.857,.213,
        [(300,(.21,-.062,.032)),(338,(.013,.021,-.051)),(405,(-.14,.2,.14)),(418,(-.09,.23,.137))],
        [(300,0.),(301,1.532),(335,1.49),(371,2.057),(389,2.35),(393,5.57),(399,3.01),(420,2.32),(421,0.)],-34)
    bank('first sun',hunter,contact,(.969,.566,1.56),(0.,.718,1.189),'ffbe91',1.071,.062,
        [(300,(.116,.076,.072)),(403,(-.19,.1,.118))],
        [(300,0.),(301,.525),(320,.934),(359,.743),(371,1.327),(393,.531),(419,1.138),(421,0.)],22)
    # A lifted edge from the rear canopy passes over the braided comms return.
    l=bank('aft of the collar',hunter,contact,(-.583,-.043,1.359),(.0,.654,1.082),'a4ccff',.645,.103,
        [(300,(.092,-.02,.17)),(373,(-.173,.0,-.127)),(403,(0.,.023,-.083)),(606,(-.056,.012,.06)),(703,(.107,.132,.24)),(838,(-.074,.061,.08))],
        [(300,0.),(301,1.68),(335,1.47),(368,2.397),(384,2.05),(392,4.07),(393,7.1),(397,3.045),(420,1.981),(421,0.),
        (604,0.),(605,1.29),(622,2.38),(655,1.653),(693,1.031),(765,2.27),(807,1.79),(831,.938),(847,1.17),(850,5.32),(853,0.)],17)
    keys(l.data,'color',[(301,col('a4ceff')[:3]),(421,col('9ac0ef')[:3]),(605,col('ffc69c')[:3]),(711,col('ff7539')[:3]),(809,col('ffa95a')[:3]),(838,col('badbff')[:3])])
    l=bank('soft return from the seat',hunter,contact,(.632,-.394,.918),(0.,.603,1.104),'86b2e8',.646,.754,
        [(300,(.182,.164,.003)),(401,(-.111,.096,.19)),(612,(.11,.14,.04)),(840,(-.2,.071,-.03))],
        [(300,0.),(301,2.13),(341,1.985),(368,3.54),(390,2.46),(394,4.32),(420,1.98),(421,0.),(604,0.),(605,.857),(645,1.67),(779,2.376),(840,1.479),(850,3.06),(853,0.)],-26)
    l.visible_shadow=False
    l.visible_glossy=False
    # Oblique reflection from the side bow, with enough low light to retain
    # the weave and ratchets under the silhouette of the crown.
    keel=bank('oblique bow',hunter,contact,(.811,-.134,1.284),(0.,.659,1.226),'98beec',1.122,.083,
        [(300,(.081,.176,-.126)),(364,(-.158,.096,-.081)),(393,(-.078,.127,.03)),(420,(.028,.173,.217)),
         (605,(-.127,.223,.156)),(673,(-.069,.178,.248)),(748,(.121,.079,.02)),(838,(.063,.071,.076))],
        [(300,0.),(301,4.41),(323,6.13),(364,5.31),(392,9.24),(393,13.618),(396,8.1),(420,5.7),(421,0.),(604,0.),(605,3.85),(661,3.),(753,2.356),(831,2.1),(850,5.8),(853,0.)],19)
    keel.visible_shadow=False
    keys(keel.data,'color',[(301,col('97c1f0')[:3]),(420,col('aad1fa')[:3]),(605,col('eea481')[:3]),(714,col('fa8d51')[:3]),(810,col('f8a077')[:3]),(842,col('adcbff')[:3])])
    # Stronger, short-lived graphite streaks accelerated by the gust.
    rng=random.Random(777641)
    S.frame_set(381)
    for layer,(dep,count,width,vel,exposure) in enumerate([(3.6,132,.00046,.078,.183),(2.03,61,.000692,.106,.146),(.944,21,.000876,.151,.183)]):
        material,source=atmos.streak_material('dfedff',1.,exposure,'Rain   /   specular break')
        keys(source.inputs['Strength'],'default_value',[(301,1.4),(347,1.87),(381,1.35),(391,2.341),(393,5.94),(397,2.71),(407,1.68),(420,1.87)])
        scale=dep*18./b.data.lens
        for t0 in range(280,421,9):
            rows=[]
            for j in range(count):
                x=rng.uniform(-1.981,.858)
                y=rng.uniform(-.471,1.509)
                z=rng.uniform(.951,1.27)
                p0=V((x*scale,y*scale,-dep*z))
                axis=V((.72+.022*x,-.784+.044*y,.013))
                span=scale*rng.uniform(.026,.19)*(.763+.08*layer)
                a=rng.uniform(.31,1.27)
                rows.append([(*(p0+axis*span*t),r*a) for t,r in [(0,.01),(.24,.32),(.78,.43),(.938,.65),(.974,1.069),(1.,.033)]])
            q=chain('Rain   /   specular needles',rows,width*scale,material,b,0)
            atmos.no_reflect(q)
            vis2(q,max(301,t0),min(420,t0+22))
            keys(q,'location',[(f,V((.732,-.79,.019))*(f-t0)*scale*vel) for f in [t0-1,t0+22]])
            keys(q.data,'bevel_depth',[(t0+f,width*scale*w) for f,w in [(0,.012),(4,.96),(13,1.),(19,.78),(22,.012)]])
def reveal(S,d,p,info):
    active('29   VISION    |    The last glance')
    tips=lightset('across the nails',get('Vigil   /').children_recursive)
    # A light on the body cannot give detail to the backs of the dark hands.
    # These aperture-sized pools catch only their silhouette and nail folds.
    for h,tint,src,offset,size,hh,shift,power in [
        (-1,'acc9ff',(-.798,4.19,2.18),(.36,.02,-.23),1.29,.183,26,13.61),
        (1,'ff9c67',(.676,3.053,2.072),(.14,.28,.136),1.21,.137,-15,16.21),
        (-1,'ffe2bf',(-.017,4.144,2.24),(.43,-.012,.217),.742,.079,9,4.711)]:
        l=bank('on the nails',p,tips,src,(0.,3.67,1.573),tint,size,hh,[(467,V(offset)*-1.41),(502,V(offset)*-.43),(526,V(offset)*.19),(540,V(offset))],
               [(f,power*v) for f,v in [(465,.0),(491,.071),(505,.129),(511,.238),(516,.409),(521,.573),(526,.828),(528,.743),(536,1.167),(540,1.207),(541,.0)]],shift)
    # Rack focus to the moving row of middle phalanges under the cold glint.
    # Take all depth readings from the animated shot camera after it is posed.
    from bpy_extras.object_utils import world_to_camera_view as w
    coeff=[]
    for frame in [501,511,514,516,518,520,522,524,527,529,531,534,537,540]:
        S.frame_set(frame)
        col=[]
        for k in group('Touch  /  Finger',get('Vigil   /').children_recursive):
            if k.type!='EMPTY':continue
            for x in [.28,.49,.65,.803,.89]:
                v=k.matrix_world@V((x,.0,.11-.051*x))
                q=w(S,d,v)
                if .22<q.x<.78 and .13<q.y<.87:col.append(q.z)
        if col:
            z=np.percentile(col,34.5);boost=ease((frame-514)/13.)
            coeff.append((frame,mix(d.data.dof.focus_distance,float(z),boost)))
    assert len(coeff)>6
    for f,v in coeff:key(d.data.dof,'focus_distance',f,v)
    info('rack',[(f,round(v,3)) for f,v in coeff])
    d.data.dof.aperture_fstop=8.79
def setup(S,hunter,b,d,p,info):
    crossing(S,hunter,b,p)
    reveal(S,d,p,info)

