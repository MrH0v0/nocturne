"""A living quarry, twice echoed in the flight crew's markings."""
from studio import *
def wings(root,h,m,skin,web,hot):
    pivot=anchor('Wyvern   |   shoulder',root,(h*.138,.219,.097))
    q=lambda t:V((h*t[0],t[1],t[2]))
    upper=[(.0,0.,0.),(.598,.052,.267),(1.018,.331,.568),(1.512,.542,.917),(1.94,.72,.892),(2.37,.38,1.078),(2.97,-.292,1.261),(3.85,-2.021,1.357)]
    tips=[(.0,-1.117,-.269),(.654,-1.322,-.087),(1.239,-1.708,.084),(1.767,-1.827,.413),(2.428,-2.043,.574),(2.914,-2.177,.673),(3.391,-2.216,.985),upper[-1]]
    fore=[q(x) for x in upper];tips=[q(x) for x in tips]
    tubes=[];bones=[]
    ribs=[.153,.124,.111,.084,.072,.046,.024,.0013]
    tube('Wing · extensor',[(*p,r) for p,r in zip(fore,ribs)],skin,pivot,n=19,d=6)
    for i in [2,4]:
        ball('Wing knuckle',fore[i],(.118,.118,.121),skin,pivot,n=16)
        tube('Thumb hook',[(*fore[i],.074),(*(fore[i]+q((.003,.146,.204))),.043),(*(fore[i]+q((.058,.341,.191))),.002)],m['coal'],pivot,n=10)
    flame=[];rng=random.Random(12+h)
    for i in range(len(upper)-1):
        def at(u,t):
            pp=fore[i].lerp(fore[i+1],u).lerp(tips[i].lerp(tips[i+1],u),t)
            flutter=(.112+.087*sin(3*i))*sin(u*pi)**.652
            bite=.047*abs(sin(36*u+3*i))*(.6+.4*cos(13*u))+.091*max(0.,sin(u*7*pi+i))**5
            if i in (1,2,5) and h==1:bite+=.204*max(0.,sin(u*4.1*pi+.4))**6
            pp.y+=(.055*sin(t*pi)+.261*sin(u*pi)**.69*t**2.2+bite*t**5.3)
            pp.z+=flutter*sin(t*pi)-.103*sin(u*pi)*t**2+.052*sin(5*u+1.5*i)*t
            return pp
        grid('Patagium   ·   tattered',[[at(u,t) for u in np.linspace(0,1,37)] for t in np.linspace(.0,1.,16)],web,pivot,rev=h>0)
        tube('Digit',[(*at(0,t),.006+.055*(1.-t)**2) for t in np.linspace(0,1,8)],skin,pivot,n=9,d=2)
        for d in range(4):
            bones.append([(*at((d+1)*t/5,t),.69-t*.507) for t in np.linspace(.2,.976,9)])
        if i in (1,2,3,4,5):
            for u0,u1 in zip([.035,.36,.67],[.29,.451,.858]):
                if rng.random()<.184:continue
                span=[(*at(u,1.),rng.uniform(.46,1.442)) for u in np.linspace(u0,u1,8)]
                flame.append(span)
                for j in (1,3):
                    if rng.random()<.572:continue
                    strand=V(span[j][:3])
                    flame.append([(*strand,.84),(*(strand+q((.027,-.092,.011))),.27),(*(strand+q((.134,-.287,.071))),.008)])
    chain('Veins',bones,.014,skin,pivot,0)
    chain('Living ember',flame,.0127,hot,pivot,1)
    poses=[]
    for f in range(0,43,2):
        y=-h*(7+24*sin((f-13)*.172))
        poses.append((f,(R(6+5*cos(f*.195)),R(y),R(h*(5.7-10*cos(.172*f))))))
    keys(pivot,'rotation_euler',poses)
def dragon(m):
    active('04   QUARRY    |    Wyvern')
    root=anchor('Last wyvern')
    skin=surface('Quarry · carbon scales','141313',.21,.498,.094,pattern=(18,'503233',.86),bump=(119,.413,.0042))
    membrane=surface('Quarry · sail','190f13',.086,.571,.12,pattern=(7.,'6a3725',.421),bump=(33,.322,.0037),sss=.04)
    soot=m['gasket'];hot=lightmat('Sparks · living scar','ff7e2b',6.414)
    tube('Thorax',[(0,-1.67,-.036,.081,.081),(.034,-1.38,-.039,.151,.157),(.04,-.69,-.153,.229,.257),(.011,-.114,-.121,.33,.309),
       (-.03,.216,.0,.31,.311),(-.05,.677,.135,.229,.213),(-.022,1.029,.267,.159,.17),(.063,1.227,.302,.131,.131),(.044,1.462,.281,.119,.141)],skin,root,n=27,d=7,axis=(1,0,0))
    tube('Lintel',[(.0,1.289,.31,.128,.107),(.0,1.487,.354,.183,.155),(.021,1.694,.322,.149,.127),(-.02,1.859,.279,.09,.068),(-.018,2.014,.246,.047,.032)],skin,root,n=21,axis=(1,0,0))
    tube('Jaw',[(0,1.437,.234,.117,.069),(0,1.608,.166,.096,.032),(0,1.89,.153,.022,.014)],soot,root,n=14,axis=(1,0,0))
    for j in range(17):
        t=j/16
        y=1.212-2.625*t;z=.426-.453*t+.07*sin(t*7)
        tube('Scute',[(0,y,z-.088,.052),(0,y-.058,z+.019,.049),(.0,y-.24,z+.143+.09*sin(t*9)**2,.003)],soot,root,n=9)
    for h in (-1,1):
        wings(root,h,m,skin,membrane,hot)
        for i in [0,1]:
            tube('Brow horn',[(.122*h,1.526,.408-.09*i,.078),((.194+i*.064)*h,1.323,.517-.115*i,.044),((.314+.127*i)*h,1.053,.731-.274*i,.002)],soot,root,n=12)
        ball('Watchful eye',(.159*h,1.624,.359),(.027,.049,.021),hot,root,n=10)
        tube('Bent tarsus',[(h*.149,-.52,-.139,.152),(h*.281,-.676,-.412,.123),(h*.321,-.832,-.481,.088),(h*.347,-1.093,-.38,.073),(h*.36,-1.2,-.462,.045),(h*.38,-1.417,-.599,.038)],skin,root,n=15)
        for u in [-1,0,1]:
            tube('Talon',[(h*.38,-1.417,-.599,.038),(h*.384+u*.078,-1.551,-.638,.024),(h*.373+u*.113,-1.559,-.716,.002)],soot,root,n=9)
        tube('Scapula',[(h*.135,.431,.18,.162),(h*.222,.071,.201,.16),(h*.178,-.584,.021,.086),(h*.091,-.921,.034,.004)],skin,root,n=15)
    # Four linked tail bones wave with a continuous phase delay.
    t=anchor('Tail',root,(0,-1.54,-.044))
    for i in range(5):
        r=(.124,.079,.055,.034,.022,.007)
        ax=anchor('Caudal joint',t,(0,-.553 if i else 0,0))
        keys(ax,'rotation_euler',[(f,(R(10.8*sin(.20*f-i*.74)+4*sin(i)),0,R(17.6*cos(.14*f-i*.83)))) for f in range(0,44,3)])
        tube('Caudal taper',[(0,.052,0,r[i]),(0,-.316,.003,(r[i]+r[i+1])*.5),(0,-.603,.0,r[i+1])],skin,ax,n=12)
        if i==4:
            polygon('Lanceolate vane',[(0,.0,.0),(.081,-.383,.025),(0,-.732,0),(-.081,-.366,.025)],skin,ax)
        t=ax
    keys(root,'location',[(1,(20.3,-8.091,3.731)),(12,(18.714,-8.378,3.93)),(21,(17.78,-9.211,4.155)),(30,(18.219,-9.56,4.912)),(38,(18.84,-12.95,5.92))])
    keys(root,'rotation_euler',[(1,(R(3),R(-23),R(154))),(18,(R(-3),R(1),R(195))),(37,(R(7),R(-27),R(189)))])
    root.scale=(.799,)*3
    return root
