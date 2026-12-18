"""Three-dimensional treatment for the second actor and the close insert."""
from edit import *
from passage import lightset,bank
from vespers import wrists
def cabin(S):
    active('35   CONTACT    |    Light through two curved windows')
    actor=next(o for o in S.objects if o.get('costume')=='CN')
    cap=get('Helmet',actor.children_recursive)
    face=get('Pilot   ·   periorbital study',cap.children_recursive)
    # Keep the key off the outer glazing. Both the filter cap and the mask
    # receive the light. A second narrow bank glides just over the brow.
    helmet=lightset('over the filter',[ob for ob in cap.children_recursive if ob.name.startswith(
        ('Crown ','Press  /','Breathe','Breath  /','Mask ','Tensioner  /','Visor surround','Hose','Headset return','Root','Pitch','Return  /','Composite shell',
        'Raked ear shell','Pivot','Visor pivot','Lock','Shell gasket','Trim','Crown band','Paint pinstripe','Latch','Seal ','CN • helmet'))])
    glass=lightset('amber edge of the upper visor',group('Visor wrap',cap.children))
    cheek=lightset('beneath the second visor',[o for o in face.children_recursive if o.name.startswith(('Acting  /','Performance  /','Inner  /'))])
    iris=lightset('where two eyes meet',[o for o in face.children_recursive if o.name.startswith(('Performance  /  Iris','Performance  /  Cornea','Acting  /  wet margin'))])
    move=[(420,(-.118,.239,.206)),(446,(-.081,.161,.167)),(477,(.038,.025,.033)),(503,(.071,-.114,-.048)),(523,(.134,-.157,-.092)),(540,(.19,-.198,-.133))]
    cold=bank('opal armature',actor,helmet,(.353,.147,.638),(.01,-.042,.079),'9dc8ee',.536,.099,move,
              [(420,0.),(421,.461),(451,.973),(475,1.866),(490,1.175),(503,1.634),(514,1.427),(525,.843),(537,.148),(541,0.)],-19)
    fire=bank('mica at temple',actor,helmet,(-.508,-.05,.48),(.0,.011,.09),'ffc597',.618,.065,move,
              [(420,0.),(437,.062),(456,.217),(487,.422),(505,.674),(520,1.043),(524,.961),(533,.318),(541,0.)],43)
    bezel=bank('storm in the dark glazing',actor,glass,(.326,.011,.67),(.0,-.018,.082),'b5defb',.448,.0189,move,
              [(420,0.),(421,.19),(446,.335),(464,.177),(480,.225),(490,.172),(506,.095),(513,.088),(526,.211),(538,.071),(541,0.)],-39)
    # A glint tied to real corneal geometry allows the dark iris to survive
    # the amber stratum. Slightly lower fill as the fingers cover the glass.
    warms=[]
    for j in [0,1]:
        src=V((.086,.124,.051)) if j==0 else V((-.069,.113,.041))
        p=light('Inverted  /  soft bounce',src,(.013,.0,.004),0.,'ffcfa7' if j==0 else 'cce9ff',.124 if j==0 else .0141,face,width=.072 if j==0 else .0048)
        p.light_linking.receiver_collection=cheek if j==0 else iris
        p.data.shape='ELLIPSE'
        p.visible_shadow=False
        p.visible_glossy=j!=0
        keys(p.data,'energy',[(f,v*(.212 if j==0 else .048)) for f,v in [(420,.0),(441,.36),(467,.671),(479,1.12),(486,.92),(493,.79),(507,1.097),(513,.987),(521,.787),(525,.463),(531,.073),(537,.0)]])
        keys(p,'location',[(438,src+V((-.012,.0,.012))),(474,src+V((.006,.0,.003))),(512,src+V((.017,.014,-.011))),(542,src+V((.017,-.009,-.013)))])
        warms.append(p)
    for lamp in [cold,fire,bezel]+warms:
        lamp.visible_volume_scatter=False
        lamp.data.volume_factor=.0
    return cap
def strengthen(S):
    active('36   CONTACT    |    The palms on the glass')
    q=get('Vigil   /   glass and chitin')
    palms=sorted(group('Touch  /  palm',q.children_recursive),key=lambda k:k.name)
    assert len(palms)==2
    dark=mat('Bone   /   split')
    wet=mat('Ungual   /   pearl')
    hor=mat('Bone   /   blood-black')
    muscle=mat('Articular   /   velvet')
    scar=mat('Bone   /   capillaries')
    pearl=mat('Bone   /   hairline')
    start=set(q.children_recursive)
    wrists(palms,(muscle,hor,scar,wet,pearl,dark))
    for i,palm in enumerate(palms):
        h=-1 if i==0 else 1
        for piece in palm.children:
            if piece.name.startswith(('Touch  /  tendon over the palm','Touch  /  Metacarpal tendon')):
                piece.animation_data_clear()
                piece.hide_render=True;piece.hide_viewport=True
        for j in range(4):
            digit=get('Touch  /  Finger '+str(j+1),palm.children)
            p=digit.location
            # Rooted fan receives the first plate, with a set of transverse folds
            # whose coverage still overlaps the palm at maximum finger extension.
            pts=[]
            for u in np.linspace(-.151,.107,27):
                s=clamp((u+.151)/.258)
                z=.041+.054*sin(s*pi*.948)+.012*s
                w=.005+.064*sin(s*pi)**.56
                pts.append((u,.0071*sin(6.*s+j),z,w,.00093+.0313*sin(pi*s)**.437))
            g=tube('Touch   /   folded capsule',pts,hor,digit,n=31,d=2,axis=(0.,1.,0.),flutes=.019)
            for k in (5,6,8,10,18):
                section=[]
                for u in np.linspace(-1.,1.,23):
                    idx=k-int(3*u*u)
                    x,y,z,w,b=pts[idx]
                    section.append((x+.0031*sin(6.*u),y+.964*u*w,z+b*sqrt(1.-.964**2*u*u)+.001,.037+max(0.,1.-u*u)**.41))
                line('Touch   /   fold on the bell',section,.00191 if k!=5 else .00283,muscle if k in (5,8,18) else wet,digit,1)
            seg=[]
            for a,b,c,d in [(0.,.0,.075,.1),(.131,.32,.118,.593),(.227,.53,.137,.897),(.346,.801,.166,1.),(.426,.936,.174,.652),(.484,1.,.103,.018)]:
                seg.append((a-.019*abs(j-1.5),p.y*b,c,d))
            silk('Touch   /   arch over the carpus',seg,.01673,hor,palm,2)
            for s in [-1.,1.]:
                silk('Touch   /   duct',[(x,y+.0101*s*d,z+.014*d,d) for x,y,z,d in seg],.00217,scar if s*h>0 else wet,palm,2)
    for o in set(q.children_recursive)-start:
        if o.type in ('MESH','CURVE'):vis2(o,466,604)
def setup(S,info):
    cabin(S)
    strengthen(S)
    info('ocular',len(group('Touch   /   folded capsule')),'knuckles')
