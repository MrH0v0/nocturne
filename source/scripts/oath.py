"""In the observer's sightline the fingers find the canopy before the body changes.
The two hands inherit the phalanges and carapace of the amplified apparition.
Everything travels with the same inverted parent in aircraft-local coordinates.
"""
from edit import *

def cover(S,primary):
    active('26   VISION    |    On the other side of the glass')
    dark=mat('Ecdyse   ·   jet')
    shale=mat('Ecdyse   ·   basalt')
    ivory=mat('Ecdyse   ·   fossil')
    bronze=mat('Ecdyse   ·   dark electrum')
    red=mat('Ecdyse   ·   warm tendon')
    line0=mat('Ecdyse   ·   burnt umber')
    q=anchor('Vigil   /   glass and chitin',primary)
    rng=random.Random(3441)
    for idx,h in enumerate((-1,1)):
        model=get('Hand '+str(1+idx))
        # A hand from outside the glass articulates inward, wrapping the curve.
        wrist=anchor('Touch  /  volar arc',q)
        form=anchor('Touch  /  palm',wrist)
        form.scale=(.536,.569,.536)
        delay=idx*4
        def cue_at(fr):
            return round(506+(fr-491)*.687) if fr<542 else 541+(fr-542)
        origin=3.65 if idx==0 else 3.411
        angle=0. if h==-1 else 180.
        # Move the actual wrist and forearm. Contact is first on the temple;
        # fingers hesitate before the final overlap over the eyes.
        for fr,x,y,z,turn,reach,pitch in [
            (430,2.081,1.259,-.231,96,2,13),
            (454,1.591,.92,.347,82,2,24),
            (467,1.176,.66,.849,69,2,36),
            (491,.795,.396,1.101,59,-3,44),
            (502,.726,.297,1.188,48,8,35),
            (509,.693,.239,1.228,39,18,30),
            (515,.649,.209,1.259,29,19,27),
            (518,.61,.184,1.268,27,17,29),
            (524,.568,.128,1.291,18,13,31),
            (530,.527,.093,1.305,14,8,32),
            (536,.514,.066,1.316,8,6,32),
            (542,.507,.045,1.322,7,2,32),
            (580,.503,.02,1.312,6,1,31)]:
            f=cue_at(fr)+delay
            key(wrist,'location',f,(x*h,origin-h*y,z+idx*.037))
            key(wrist,'rotation_euler',f,(R(-h*reach*.331),R(-pitch),R(angle-turn)))
        def copy_branch(src,parent):
            for item in src.children:
                if item.type=='EMPTY':
                    arm=anchor('Touch  /  '+item.name,parent,item.location.copy())
                    arm.scale=item.scale.copy()
                    if item.name.startswith('Finger'):
                        slot=int(item.name[7])-1
                        offset=[3.,.82,0.,1.25][slot]
                        stagger=idx*3+offset*.75
                        for fr,rake,clasp,spread in [(478,-8.,-3.,22.),(502,6.,3.,13.),(511,2.,4.,14.),(516,3.,-2.,12.),(521,14.,1.,9.),(525,11.,-2.,10.),(531,21.,-3.,6.),(540,25.,.5,3.),(571,24.,3.,3.)]:
                            tilt=(slot-1.5)*h
                            key(arm,'rotation_euler',cue_at(fr)+stagger,(R(tilt*3.),R(rake+2.5*tilt),R(tilt*spread+clasp)))
                    copy_branch(item,arm)
                elif item.type in ('MESH','CURVE'):
                    b=obj('Touch  /  '+item.name,item.data,parent)
                    b.matrix_basis=item.matrix_basis.copy()
                    if 'Knuckle' in item.name and b.type=='MESH':subdiv(b,1)
                    if item.name.startswith('Tapered phalanx'):
                        b.modifiers.new('Silhouette','SUBSURF').render_levels=1
                    if item.name.startswith('Translucent nail'):
                        tip=item.data.vertices[-1].co
                        # A shorter, translucent ridge along the nail catches a thread of cold light.
                        low=item.data.vertices[0].co
                        crown=[(a,1.-u**1.6) for u,a in [(i,low.lerp(tip,i)+V((.0,.002,.019*sin(i*pi)))) for i in np.linspace(.0,.983,21)]]
                        line('Touch  /  onyx cuticle',[(*a,r) for a,r in crown],.0036,bronze,parent,1)
        copy_branch(model,form)
        # Hinged wrist and paired plates flowing into several strands of flexor tissue.
        main=[(-.89,.214,-.449,.031,.038),(-.645,.094,-.281,.078,.084),(-.396,-.026,-.143,.10,.115),(-.195,.029,-.069,.074,.093),(-.009,0,0,.054,.055),(.083,0.,.013,.064,.056)]
        tube('Touch  /  radius',main,dark,wrist,n=26,axis=(0,1,0))
        for side in (-1,1):
            pts=[]
            for j,(x,y,z,ry,rz) in enumerate(main):
                pts.append((x,y+side*ry*.553,z+rz*.738,ry*.439,rz*.39))
            tube('Touch  /  sclerite',pts,shale,wrist,n=22,axis=(0,1,0))
            silk('Touch  /  nerve',[(x,y+s*side,z+r*.758,.94-.111*i) for i,(x,y,z,s,r) in enumerate(pts)],.00354,bronze if side!=h else red,wrist,2)
        for i in range(6):
            drift=(i-2.5)*.0275
            phase=rng.uniform(-1.8,1.8)
            silk('Touch  /  fascia',[(-.81,drift*2.76,-.389,.93),(-.587,drift*2.36,-.153+.035*sin(phase),1.),(-.276,drift*1.78,.043+.042*cos(phase),.71),(-.069,drift,.037,.558),(.012,drift*.476,.039,.34)],.0049 if i%2 else .00941,shale if i%3 else line0,wrist)
        # The two tendons leading from each palm pass between the metacarpals.
        for i in range(5):
            v=h*(i-2)*.073
            widths=[(.04,.079),(.179,.131),(.381,.164),(.485,.121)]
            row=[(x,v*(.4+x),z,(1-x)*.932) for x,z in widths]
            silk('Touch  /  tendon over the palm',row,.0058,ivory if i==1 else line0,form)
    for o in q.children_recursive:
        if o.type in ('MESH','CURVE'):vis2(o,466,604)
    # Grazing gold arrives just as the fingers slip between the two faces.
    for h in (-1,1):
        l=light('Touch  /  raking light',(1.07*h,3.273+.371*h,1.872),(0,3.58,1.363),0.,'fab078' if h==1 else 'a4cbff',.97,primary,width=.148)
        l.visible_glossy=False
        keys(l.data,'energy',[(466,0.),(482,1.24),(496,3.1),(510,3.18),(520,5.93),(532,9.71),(539,10.43),(548,0.)])
    # A narrow outline, visible on the fingers and the glazing only.
    l=light('Touch  /  afterglow',(-.376,4.773,1.993),(.0,3.591,1.402),0.,'ff8135',2.14,primary,width=.066)
    l.visible_glossy=False
    keys(l.data,'energy',[(502,0.),(518,1.73),(532,12.5),(540,19.),(555,0.)])

