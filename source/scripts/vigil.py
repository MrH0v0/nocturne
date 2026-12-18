"""A dark, pendant echo of the upper visor, grown between the two auricles.
Score and actor share two unequal pulses and then stop."""
from edit import *
def setup(root,mats):
    skin,horn,vein,wet,ivory,shadow=mats
    seed=random.Random(77229)
    # Attached at the palate. One breath, a tiny adjustment towards the
    # observer, then absolute stillness. The head never leaves its socket.
    mount=anchor('Vigil   /   atlanto-occipital articulation',root,(.0,6.736,.79))
    keys(mount,'rotation_euler',[(f,(R(x),R(y),R(z))) for f,x,y,z in [
        (535,-21.,3.,11.),(603,-16.,4.,8.),(625,-11.3,2.95,5.6),(664,-5.1,.644,5.112),
        (689,1.613,-1.6,-4.872),(706,2.43,-4.244,-6.24),(717,7.613,1.044,-6.977),
        (723,9.842,6.472,-6.713),(748,7.172,8.251,-7.13),(787,7.658,8.476,-7.105),
        (808,8.,8.4,-7.11),(852,8.,8.4,-7.11)]])
    keys(mount,'scale',[(f,(x,x*(1.+w),x*(1.+.62*w))) for f,x,w in [
        (540,.247,-.1),(589,.373,-.095),(610,.552,-.046),(650,.94,-.01),(677,1.,.012),
        (695,1.,-.019),(705,1.,.021),(712,1.,.003),(722,1.,.029),(736,1.,.0),(806,1.,.0)]])
    # Charred keratin around a quiet curved lens. Lateral folding lobes
    # keep the form continuous with the old hood even at oblique angles.
    ebony=surface('Vigil   /   burnt horn','0a080e',.242,.361,.267,pattern=(6.8,'342631',2.57),bump=(153,.217,.00171),sss=.069)
    horn2=surface('Vigil   /   iodine','140c13',.277,.287,.21,pattern=(7.18,'53272a',1.41),bump=(169,.233,.00083))
    mirror=surface('Vigil   /   borrowed glass','040409',.52,.153,.664,pattern=(10.2,'221826',.79),bump=(273,.077,.00019))
    setin(mirror.node_tree.nodes.get('Principled BSDF'),'Thin Film Thickness',471.)
    setin(mirror.node_tree.nodes.get('Principled BSDF'),'Coat Roughness',.191)
    # An unbroken skull in little overlapping lobes.
    table=np.array(smooth([(-.528,.008,.196,.182),(-.17,.031,.426,.316),(.106,.058,.492,.392),(.416,.084,.544,.412),
         (.722,.109,.61,.474),(.957,.108,.679,.481),(1.146,.117,.618,.423),
         (1.341,.109,.456,.338),(1.457,.089,.229,.189),(1.49,.064,.006,.008)],13))
    def surf(t,a,h=.0):
        y=mix(-.517,1.487,t)
        z,w,r=(float(np.interp(y,table[:,0],column)) for column in table.T[1:])
        f=sin(pi*t)**.71
        c=cos(a);s=sin(a)
        return V((-.115*t+.033*sin(2.*pi*t)+(w+h)*s*(1.-.031*cos(a*3.)),
                  y+.062*f*s*s,
                  z+(r+h)*c+.031*f*(sin(3.06*a+.153)+.59*cos(5.915*a))))
    core=grid('Vigil   /   fold beneath the lobes',[[surf(t,a) for a in np.linspace(0,tau,79,endpoint=False)] for t in np.linspace(0.,1.,92)],ebony,mount,True,rev=False,close=True)
    for h in [-1.,1.]:
        def bone(t,u):
            k=.07+.291*sin(pi*t)
            v=.243+.701*t+.053*u*u-.029*sin(pi*u)
            a=h*(k+2.47*u-.106*sin(pi*t*2.)-.157*t)
            return surf(clamp(v),a,.013+.024*sin(pi*(.017+.966*u))+.041*sin(pi*t)**.73)
        rows=[[bone(t,u) for u in np.linspace(0,1,47)] for t in np.linspace(0.,1.,61)]
        ob=grid('Vigil   /   wet cranial lobe',rows,horn,mount,rev=h<0)
        sub=ob.modifiers.new('Folded shell','SOLIDIFY');sub.thickness=.008
        for j in (0,3,5,12,27,29):
            line('Vigil   /   raised margin',[(*v[j],.032+sin(pi*k/60.)**.79) for k,v in enumerate(rows)],
                 .0061 if j in (0,3,29) else .0037,wet if j in (0,12) else horn2 if j in (3,27) else shadow,mount,1)
        # Minute sutures, interrupted by a slight split near the central nerve.
        threads=[];fissures=[]
        for j in range(19):
            start=.276+.031*j
            t0=seed.uniform(.36,.511)
            t1=seed.uniform(.897,.973)
            row=[]
            for u in np.linspace(0,1,27):
                a=h*(start+.037*sin(u*4.+j*.49)+.084*u)
                row.append((*surf(mix(t0,t1,u),a,.049+.007*sin(14.*u+j*.27)),.041+sin(pi*u)**.71))
            (threads if j%3 else fissures).append(row)
        chain('Vigil   /   keratin striae',threads,.00391,wet,mount,1)
        chain('Vigil   /   broken shell',fissures,.00211,vein,mount,1)
        # Flexor strands tether the head back into the older auricle on the body.
        for i in range(7):
            q=i/6
            path=[(h*(.619-.21*q),-.589,.284+.103*q,.037),(h*(.811-.133*q),-.067,.191+.201*q,.052),
                  (h*(.673-.271*q),.242,.081+.296*q,.033),(h*(.622-.346*q),.631,.094+.353*q,.019),
                  (h*(.422-.141*q),.843,.154+.26*q,.009)]
            tube('Vigil   /   neck cord',path,horn if i%3 else wet,mount,14,7)
    # Soft oval reflects the same rim of cloud as the helmet. A dark vertical
    # fold converges on a teardrop instead of giving it a literal human face.
    def lens(t,u,offset=0.):
        v=.369+.52*t+.026*u*u*(.54-t)
        a=u*(.059+.798*sin(pi*t)**.612)
        return surf(v,a,.048+.116*(1-u*u)**.88*sin(pi*t)**.61+offset)
    rows=[[lens(t,u) for u in np.linspace(-1.,1.,69)] for t in np.linspace(0.,1.,55)]
    ob=grid('Vigil   /   black oval',rows,mirror,mount)
    so=ob.modifiers.new('Curved glass','SOLIDIFY');so.thickness=.0082
    for i in (0,68):
        pts=[(*row[i],.32+.668*sin(k*pi/54.)**.694) for k,row in enumerate(rows)]
        line('Vigil   /   dark limbus',pts,.0211,ebony,mount,2)
    for j in (-1.,1.):
        pts=[(*lens(t,.045*j,.006),.061+.863*sin(pi*(t-.071)/.73)**.691) for t in np.linspace(.071,.799,45)]
        line('Vigil   /   median cleft',pts,.00861,shadow,mount,1)
        tube('Vigil   /   pit stalk',[(h*j-.041,y,z,r) for h,y,z,r in [
                (.027,-.184,.469,.082),(.141,.097,.544,.079),(.146,.252,.637,.069),(.033,.583,.681,.033),(.028,.97,.719,.007)]],wet,mount,14,7)
        for k in range(4):
            ctr=lens(.074+.064*k,j*(.16+.11*k),.021)
            r=.018+.015*sin(pi*(k+1)/5.)
            ball('Vigil   /   black pearl',ctr,(r,.94*r,1.16*r),mirror,mount,n=18)
            ball('Vigil   /   setting sun',ctr+V((-.31*r,.0,r)),(.327*r,.171*r,.175*r),mat('Ecdyse   ·   glints'),mount,n=10)
    # A change in roughness along the underside suggests the rim of a pupil.
    for i,t in enumerate([.89,.907,.919,.937,.966]):
        pts=[(*surf(t+.021*cos(a*3.16),a,.041+.013*sin(a*8.)),.07+.76*sin(pi*k/62.)**.819) for k,a in enumerate(np.linspace(-1.43,1.43,63))]
        line('Vigil   /   gathering edge',pts,.0118 if i in (0,3) else .0078,horn2 if i in (0,2) else shadow,mount,1)
