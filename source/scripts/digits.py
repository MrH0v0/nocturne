"""Anatomical prosthetics for the eight hands and their two close-up doubles."""
from edit import *
from finish import layer,connect,calc,op,mapped
def materials():
    p=surface('Ungual   /   pearl under horn','140f15',.237,.295,.207,pattern=(16.77,'54434a',1.96),bump=(271,.293,.00102),sss=.084)
    dorsal=surface('Bone   /   blood-black chitin','110e13',.314,.377,.169,pattern=(10.15,'443838',2.44),bump=(172,.16,.00153),sss=.068)
    flesh=surface('Articular   /   velvet','1e0d13',.089,.487,.079,pattern=(46.013,'5a3536',1.816),bump=(186,.321,.0023),sss=.171)
    pale=surface('Bone   /   hairline fracture','594139',.314,.391,.137,pattern=(110,'946d4d'),bump=(340,.39,.000578))
    scar=surface('Bone   /   capillaries','481716',.194,.309,.111,pattern=(107,'a63d1b'),emit=('dc592a',.138),sss=.124)
    pure=surface('Bone   /   split','10090c',.07,.539)
    pads=surface('Bone   /   pads','23141a',.153,.383,.05,pattern=(41,'44222b',1.384),bump=(399,.46,.000761),sss=.091)
    for mi in [p,dorsal,flesh]:
        t=mi.node_tree;b=t.nodes.get('Principled BSDF')
        tc=node(t,'ShaderNodeTexCoord',-2649,-1581)
        vec=mapped(t,tc.outputs['Object'],(.46,4.71,6.28),(.0,.0,.0),-2369,-1656)
        ns=node(t,'ShaderNodeTexNoise',-2001,-1632,Scale=46.,Detail=6.1,Roughness=.601,Distortion=.53)
        connect(t,vec,ns,0)
        freckles=node(t,'ShaderNodeTexVoronoi',-2062,-2127,Scale=138.)
        plug(t,tc,'Object',freckles,'Vector')
        w=node(t,'ShaderNodeMapRange',-1527,-1963,From_Min=.031,From_Max=.197,To_Min=.073,To_Max=.98)
        plug(t,freckles,0,w,0)
        tone=op(t,calc(t,ns.outputs[0],.89,-.021,-1326,-1477),calc(t,w.outputs[0],.163,.016,-1278,-1894),'ADD',-983,-1541)
        st=ramp(t,-682,-1364,[(.18,'311111'),(.342,'a16853'),(.570,'d6bfab'),(.738,'fff7ee')])
        connect(t,tone,st,0)
        m=node(t,'ShaderNodeMixRGB',-241,-1098);m.blend_type='MULTIPLY';setin(m,0,.873)
        connect(t,b.inputs['Base Color'].links[0].from_socket,m,1);plug(t,st,0,m,2);plug(t,m,0,b,0)
        nm=layer(t,tone,.00126,.438,-534,-1779,b.inputs['Normal'].links[0].from_socket)
        connect(t,nm,b,'Normal')
        setin(b,'Coat Roughness',.246 if mi!=p else .171)
        setin(b,'Thin Film Thickness',267. if mi==p else 194.);setin(b,'Thin Film IOR',1.35)
    return p,dorsal,flesh,pale,scar,pure,pads
def sculpt(ob,slot,h,mats):
    nail,bone,muscle,pearl,scar,suture,pads=mats
    length=[.67,.90,.937,.809][slot]
    rng=random.Random(slot*9+h+389)
    gender=[.82,.93,1.,.922][slot]
    # One continuous cuticle with a patella under each joint. The palmar
    # surface flattens as it touches the canopy. Extensor grooves run to the crescent.
    splines=[
        (-.064,0.,-.006,.053,.044),(.0,0.,.0,.073,.063),(.071,.006,.021,.066,.061),
        (.165,.009,.055,.055,.053),(.281,.010,.074,.048,.047),(.346,.012,.077,.052,.05),
        (.384,.014,.079,.061,.054),(.408,.015,.081,.058,.052),(.453,.016,.073,.053,.046),
        (.611,.027,.056,.041,.042),(.678,.029,.047,.042,.04),(.729,.031,.035,.046,.043),
        (.784,.032,.025,.042,.038),(.839,.033,.006,.035,.034),(.882,.034,-.012,.034,.032),
        (.934,.035,-.022,.038,.031),(.978,.036,-.029,.036,.03),(1.032,.038,-.046,.027,.026),
        (1.056,.039,-.053,.016,.017),(1.069,.039,-.059,.003,.004)]
    ctrl=np.asarray(smooth(splines,5))
    def prof(t):
        return np.array([np.interp(t,ctrl[:,0],ctrl[:,j]) for j in range(1,5)])
    def at(v,t,off=.0):
        y,z,a,b=prof(v)
        u=cos(t);w=sin(t)
        skin=1.0+.029*sin(t*3.+v*14.11)+.037*cos(t*2.-v*1.73)
        ledge=.00541*sum(exp(-((v-x)/.015)**2) for x in [.036,.443,.787])
        groove=.00297*sum(exp(-((v-x)/.009)**2) for x in [.108,.339,.362,.417,.65,.72,.758,.922])
        cleft=.00183*exp(-((w-.845)/.052)**2)*clamp(v*6.)*clamp((1-v)*5.6)
        r=off+ledge-groove-cleft
        return V((v*length,y*(slot-1.)*h+u*(a*gender*skin+r),z+w*(b*skin*gender+r)*(.84 if w<0 else 1.)))
    ts=np.linspace(0,tau,24,endpoint=False)
    rows=[[at(v,t) for t in ts] for v in np.linspace(-.064,1.069,109)]
    grid('Finger  /  bending skin',rows,muscle,ob,True,rev=True,close=True)
    # Involuted, overlapping dark plates wrap the tops of the knuckles.
    for j,(lo,hi) in enumerate([(-.034,.408),(.396,.742),(.726,.933)]):
        rows=[]
        for u in np.linspace(0.,1.,27):
            row=[]
            for b in np.linspace(-1.,1.,21):
                v=lo+(hi-lo)*u+.012*sin(u*6.+j)*b+.023*b*b*(1-u)-.028*b*b*u
                t=pi*.5+b*(1.19-.28*u+.101*sin(u*pi))
                r=.0028+.0057*(1.-b*b)**2*max(0.,sin(u*pi))**.47+.00231*(1.-u)**4
                row.append(at(v,t,r))
            rows.append(row)
        o=grid('Finger  /  overlapping scute',rows,bone,ob,rev=True)
        so=o.modifiers.new('Involute wall','SOLIDIFY');so.thickness=.0049
        for k in (0,20):
            line('Finger  /  folded edge',[row[k] for row in rows],.00175,suture,ob,1)
        line('Finger  /  calcified lip',rows[0],.00231,bone,ob,1)
        for k in (6,14):
            line('Finger  /  flexor channel',[(*row[k],.021+.923*sin(a*pi/26.)) for a,row in enumerate(rows)],.00118,pearl if k==6 and slot==1 else muscle,ob,1)
        for u in [.212,.285]:
            t=pi*.5
            pt=at(mix(lo,hi,u),t,.008)
            ball('Finger  /  pin pore',pt,(.0037,.00213,.00179),suture,ob,n=11)
        # Colour pools only in the creases, no glowing stripes on the top of the finger.
        for k in range(3):
            seam=[]
            for t in np.linspace(pi*.78,pi*2.123,31):
                v=hi-.028+.014*k-.018*sin(t*2.43)
                seam.append(at(v,t,.00262))
            line('Finger  /  compression fold',seam,.00166 if k!=1 else .00134,suture if k!=1 else scar,ob,1)
    # Curved, fluted nail: dark root, translucent shell, horn-coloured free edge.
    nailctrl=np.array(smooth([(.849,.035,.032,.009,.005),(.92,.034,.018,.031,.013),(.983,.036,.007,.036,.016),(1.049,.039,-.019,.029,.013),(1.138,.043,-.069,.0161,.0084),(1.198,.046,-.12,.0073,.0041),(1.223,.052,-.156,.00069,.00043)],7))
    nail1=tube('Finger  /  curved ungual plate',[(x*length,y*(slot-1.)*h,z,g*gender,r) for x,y,z,g,r in nailctrl],nail,ob,n=24,d=0,axis=(0.,1.,0.),flutes=.042)
    filaments=[]
    for i in range(9):
        a=(i-4)*.206;ridge=[]
        for j,(x,y,z,g,r) in enumerate(nailctrl):
            u=j/(len(nailctrl)-1)
            ridge.append((x*length,y*(slot-1)*h+g*gender*a,z+r*sqrt(1.-a*a)+.00041,.031+.89*sin(u*pi)**.61))
        filaments.append(ridge)
    chain('Finger  /  horn striations',filaments,.00081,pearl if slot==2 else bone,ob,1)
    silk('Finger  /  free edge',[(x*length,y*(slot-1)*h+g*gender*.878,z+r*.53,g/.032) for x,y,z,g,r in nailctrl[17:]],.00237,pearl,ob)
    # The fulcrum of each finger is covered by an overlapping saddle. The long
    # end of each scute rides over the metacarpal while the shorter end is
    # attached to the moving proximal digit, even at full extension.
    root=1.-.097*abs(slot-1.66)
    sec=[(-.394,.004,.058,.004,.008),(-.317,.013,.071,.022,.013),(-.23,.007,.088,.029,.021),
         (-.136,.002,.097,.042,.024),(-.055,-.004,.082,.058,.034),(.015,-.003,.061,.067,.031),(.083,.001,.075,.056,.026),
         (.126,.005,.091,.043,.017),(.181,.004,.111,.023,.008),(.232,.011,.111,.003,.004)]
    sec=[(x*(length if x>0 else .841),y*h,z-.013*(1.-root),a*root,b) for x,y,z,a,b in sec]
    tube('Finger  /  articulated saddle',sec,bone,ob,n=24,d=4,axis=(0.,1.,0.),flutes=.022)
    ball('Finger  /  capsular joint',(-.007,.0,.019),(.098,.071*root,.079),muscle,ob,n=23)
    for h2 in [-1.,1.]:
        silk('Finger  /  dorsal ridge',[(x,y+a*.576*h2,z+b*.839,.06+sin(pi*j/9.)**.6) for j,(x,y,z,a,b) in enumerate(sec)],.00287,
            scar if h2*h<0. else nail,ob,2)
        silk('Finger  /  overlaid ligature',[(x,y+a*.862*h2,z+b*.31,.036+sin(pi*j/9.)**.49) for j,(x,y,z,a,b) in enumerate(sec)],.00394,muscle,ob,1)
    for j in range(4):
        s=.031*j
        crease=[(-.013+s-.012*cos(a),.061*root*cos(a),.016+s*.312+.061*sin(a),sin(i*pi/20.)**.5) for i,a in enumerate(np.linspace(.127,3.03,21))]
        line('Finger  /  membrane fold',crease,.00292 if j%2==0 else .00191,muscle if j!=1 else scar,ob,1)
    # Tensioned membranes blend the roots into the palm.
    for d in [-1.,1.]:
        tube('Finger  /  long tendon',[(x*length,d*r*.45,z,.0021+.009*clamp((.292-x)*4.)) for x,r,z in [
            (-.298,.011,.042),(-.19,.035,.074),(-.08,.059,.065),(.016,.064,.071),(.092,.06,.089),(.198,.043,.114),(.29,.034,.126)]],bone if d==h else muscle,ob,n=9,d=3)
        twigs=[]
        for k in range(7):
            u0=rng.uniform(.088,.869);ang=(.2 if d>0 else pi-.2)-.54*d
            span=rng.uniform(.03,.16)
            strand=[]
            for q in np.linspace(0,1,13):
                pt=at(u0+span*q,ang+.194*sin(6.22*q+k)+.367*d*q,.00084)
                strand.append((*pt,.003+1.-q**1.86))
            twigs.append(strand)
        chain('Finger  /  capillary fan',twigs,.0011,scar,ob,0)
def install(S):
    active('27   VISION    |    The anatomy of a hand')
    mats=materials();library={}
    arms=[o for o in S.objects if o.type=='EMPTY' and (o.name.startswith('Hand ') or o.name.startswith('Touch  /  palm'))]
    assert len(arms)==10,(len(arms),[o.name for o in arms])
    for palm in arms:
        early=palm.name.startswith('Touch')
        for oval in palm.children:
            if oval.name.startswith(('Palm','Touch  /  Palm','Opposable thumb','Touch  /  Opposable thumb')) and oval.type=='MESH':
                oval.data.materials[0]=mats[1]
        h=(1 if '.' in palm.name else -1) if early else (-1 if int(palm.name[5:].split('.')[0])%2 else 1)
        for finger in list(palm.children):
            if finger.type!='EMPTY' or 'Finger ' not in finger.name:continue
            slot=int(finger.name.split('Finger ')[1][0])-1
            for ob in list(finger.children):
                if ob.type in ('MESH','CURVE'):
                    bpy.data.objects.remove(ob,do_unlink=True)
            key1=(h,slot)
            if key1 not in library:
                sculpt(finger,slot,h,mats)
                library[key1]=list(finger.children)
            else:
                for src in library[key1]:
                    clone=src.copy()
                    bpy.data.collections['27   VISION    |    The anatomy of a hand'].objects.link(clone)
                    clone.parent=finger;clone.animation_data_clear()
            for piece in finger.children:
                vis2(piece,466 if early else 541,604 if early else 852)

