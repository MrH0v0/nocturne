from studio import *
def cameras(S,p,root):
    active('12   CAMERAS    |    Story')
    a=camera('01   Last mark',(4.51,-.13,1.22),(0,-.04,.79),31.5,R(9),root)
    b=camera('02   The witness',(.003,1.786,.827),(.003,.06,11),16.6,0,up=(-.752,.659,0))
    c=camera('03   Cloudbreak',(15.,72,20.),(4,48,13),41.5,R(-4))
    for f,origin,target,lens,roll in [(1,(4.13,-.74,1.15),(0,-.28,.725),31.75,6),(19,(4.58,-.28,1.206),(0,-.098,.798),30.7,9),(37,(4.365,.291,1.31),(0,.154,.922),32.5,12)]:
        a.location=V(origin)+V((.113,.57,-.071));orient(a,V(target)+V((0,.453,.319)),R(roll+.91)); a.keyframe_insert('location',frame=f);a.keyframe_insert('rotation_euler',frame=f)
        key(a.data,'lens',f,lens*1.082)
    prev=None
    for f,angle,rx,ry,lens in [(37,41,.011,-.32,16.),(52,47,.018,-.174,16.2),(63,49,.005,-.078,16.4),(72,51,-.001,.022,17.44),(87,57,-.054,.119,19.7),(98,58,-.063,.235,20.3),(106,59,-.078,.391,20.6)]:
        orient(b,b.location+V((rx-.053,ry-.093+ease((f-65)/25)*.092,1)),0,up=(-sin(R(angle+3)),cos(R(angle+3)),0))
        q=b.rotation_euler.to_quaternion()
        if prev is not None and prev.dot(q)<0:q.negate()
        key(b,'rotation_quaternion',f,q);prev=q
        key(b.data,'lens',f,lens*.792)
    b.rotation_mode='QUATERNION'
    # Same side of the axis, subjective eyeline insert. Keep the canopy in front of the camera.
    d=camera('02B   Tête-à-tête',(.064,1.489,1.038),(0,3.91,10.7),79,0,up=(-.731,.68,0))
    prev=None
    for f,off,roll,lens in [(50,(-.27,-.32,.0),47,71.),(58,(-.136,-.15,.0),49,87.),(63,(.013,.042,.0),50,102.),(69,(.056,.114,.04),51,113.)]:
        S.frame_set(f)
        aim=p.matrix_world@V((0.,3.69,1.174))+V(off)
        orient(d,aim,0,up=(-sin(R(roll)),cos(R(roll)),0))
        q=d.rotation_euler.to_quaternion()
        if prev is not None and prev.dot(q)<0:q.negate()
        key(d,'rotation_quaternion',f,q);prev=q
        key(d.data,'lens',f,lens*.852)
        key(d.data.dof,'focus_distance',f,(aim-d.location).length)
    d.rotation_mode='QUATERNION'
    d.data.shift_y=-.0102
    d.data.dof.aperture_fstop=4.14
    # An optical push during the second flash keeps the same eye line. It is
    # the real helmet at every instant. Focus moves from the rim to the eyes.
    for f,lens in [(58,74.124),(60,79.25),(61,94.),(63,148.),(65,179.),(66,184.),(69,186.)]:
        key(d.data,'lens',f,lens)
    eyes=next(o for o in S.objects if o.name.startswith('Pilot   ·   periorbital study'))
    for f in [58,60,62,64,66,69]:
        S.frame_set(f)
        dist=(eyes.matrix_world.translation-d.matrix_world.translation).length
        key(d.data.dof,'focus_distance',f,dist)
    # Ground the camera paths in the actual motion of the common subject.
    for f,offset,aim,lens,roll in [
        (100,(22.4,34,4.1),(2.3,2.32,0),46,7),(108,(25.147,32,5.07),(1.4,1.55,.66),47,4),
        (117,(27.31,31,5.58),(.47,1,.08),39.,0),(122,(25.74,28.92,4.82),(.12,.21,0),34.5,1.5),(125,(24.46,26.81,4.18),(.12,.21,0),37.7,2),
        (131,(20.371,23.13,3.36),(.06,-.28,0),49.2,.88),(135,(16.04,19.98,2.26),(.14,-1.012,-.23),48.1,-3),
        (139,(11.57,17.31,1.94),(.533,-1.13,-.19),44.12,-4.03),(144,(4.76,13.54,1.09),(.913,-1.08,-.16),34.37,-7)]:
        S.frame_set(f)
        c.location=p.location+V(offset)
        orient(c,p.location+V(aim),R(roll))
        c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f)
        key(c.data,'lens',f,lens)
    for cam in [a,b,c,d]:
        cam.data.passepartout_alpha=1.;cam.data.dof.use_dof=True;cam.data.dof.aperture_blades=9
    a.data.dof.focus_distance=4.35;a.data.dof.aperture_fstop=5.8
    b.data.dof.focus_distance=5.8;b.data.dof.aperture_fstop=13
    c.data.dof.focus_distance=26;c.data.dof.aperture_fstop=6.
    for f,dst in [(99,42.),(109,41.),(122,37.2),(129,31.6),(135,24.),(139,18.3),(144,12.3)]:
        key(c.data.dof,'focus_distance',f,dst)
    for f,cm in [(1,a),(38,b),(52,d),(67,b),(103,c)]:
        S.timeline_markers.new(cm.name,frame=f).camera=cm
    for f,title in [(19,'The hunt'),(60,'Eye contact'),(72,'Transfiguration'),(88,'Veiled face'),(101,'Whiteout'),(111,'Cloud lightning'),(125,'Breaking the cloud'),(136,'Return')]:
        S.timeline_markers.new(title,frame=f)
    S.camera=a;S.frame_set(1)
    return a,b,c
def ambience(S,args):
    active('13   LIGHT    |    Photometry')
    w=bpy.data.worlds.new('Last light, first thunder');S.world=w
    if not w.node_tree:w.use_nodes=True
    t=w.node_tree;t.nodes.clear()
    tex=node(t,'ShaderNodeTexCoord',-1250,100)
    mapn=node(t,'ShaderNodeMapping',-988,100);setin(mapn,'Rotation',(0.,.06,R(98)))
    img=node(t,'ShaderNodeTexEnvironment',-702,130)
    img.image=bpy.data.images.load(str(A/'wasteland_clouds_puresky_2k.hdr'),check_existing=True)
    colm=node(t,'ShaderNodeMixRGB',-371,100);colm.blend_type='MULTIPLY';setin(colm,0,1.0);setin(colm,2,(.46,.697,1.,1.))
    b=node(t,'ShaderNodeBackground',-92,100,Strength=.39)
    q=node(t,'ShaderNodeOutputWorld',185,100)
    plug(t,tex,'Generated',mapn,'Vector');plug(t,mapn,'Vector',img,'Vector');plug(t,img,'Color',colm,1);plug(t,colm,'Color',b,'Color');plug(t,b,0,q,0)
    for f,p in [(1,.414),(32,.353),(44,.314),(51,.38),(56,.519),(60,.614),(64,.46),(69,.297),(76,.141),(88,.161),(100,.311),(111,.458),(124,.538),(144,.65)]:
        key(b.inputs['Strength'],'default_value',f,p*.21)
    for f,tint in [(1,'acccf4'),(65,'abbef0'),(82,'ffb099'),(97,'fec197'),(104,'bad2f5'),(128,'d2e0ff')]:
        key(colm.inputs[2],'default_value',f,col(tint))
    for name,loc,targ,pow,tint,sz,wid in [
        ('Silver lining',(-4,1.35,4.92),(0,.3,.74),731,'aadfff',6.,2.2),
        ('Bow highlight',(1.28,-1.91,4.36),(0,.2,.61),67,'9cc4fa',6.11,1.184),
        ('Long reflection',(1.84,5.49,1.87),(0,0,.55),69,'e7faff',4.2,1.24),
        ('Wing bounce',(5.58,1.41,.31),(0,.11,.62),41,'b2c4e9',4.86,2.56)]:
        l=light(name,(-loc[0],-loc[1],loc[2]),(-targ[0],-targ[1],targ[2]),pow,tint,sz,width=wid)
        if name in ['Bow highlight','Long reflection']:l.visible_glossy=False
        if name=='Silver lining':
            l.data.shape='ELLIPSE';l.data.size=7.23;l.data.size_y=2.84
            l.data.specular_factor=.19
            locs=[(1,(4.96,-.37,4.13)),(27,(3.37,-1.81,5.59)),(37,(2.,-1.78,6.4))]
            keys(l,'location',locs)
            # The clear stripe breaks up as the window banks out of the sky.
            fill=light('Silver lining · through rain',l.location,None,0.,tint,7.23,width=2.84)
            fill.rotation_euler=l.rotation_euler;fill.visible_glossy=False
            fill.data.shape='ELLIPSE';keys(fill,'location',locs)
            keys(fill.data,'energy',[(1,0.),(21,0.),(26,pow*.173),(30,pow*.512),(34,pow*.354),(38,pow*.018),(100,pow*.031),(103,0.)])
            keys(l.data,'energy',[(1,pow),(21,pow*.961),(26,pow*.781),(30,pow*.428),(34,pow*.117),(37,0.)])
            continue
        keys(l.data,'energy',[(1,pow),(30,pow*.94),(38,pow*.018),(100,pow*.031),(103,0)])
    a=light('Blue hour',(-24,-17,27),(0,0,0),2.06,'c0e0ff',R(4.2),typ='SUN')
    keys(a.data,'energy',[(1,1.918),(29,1.951),(45,2.3),(65,2.631),(81,.53),(96,.67),(108,1.75),(127,5.43),(136,6.96),(144,4.5)])
    keys(a.data,'angle',[(1,R(4.2)),(110,R(4.2)),(125,R(1.52)),(144,R(1.23))])
    for f,tint in [(1,'c7ddff'),(59,'bad7ff'),(83,'ffc19c'),(95,'ffbd91'),(106,'d6e3ff'),(130,'ffcd9c')]:
        key(a.data,'color',f,col(tint)[:3])
    for name,loc,targ,tint,sz,wd,curve in [
        ('Abyss · moving reflection',(-10,7,4.7),(0,0,10),'7ca4f2',10.,1.2,[(1,0),(37,0),(44,790),(58,1445),(70,1282),(84,867),(97,720),(102,0)]),
        ('Cold break',(7,-5,7.1),(0,.4,10),'bdedff',7,1.3,[(1,0),(36,0),(44,405),(60,698),(74,370),(88,418),(97,514),(102,0)]),
        ('Crown',(-2.64,.78,3),(0,.35,1.32),'bceaff',1.85,.23,[(1,0),(36,0),(42,196),(59,169),(74,153),(88,111),(99,258),(106,0)]),
        ('Mirage · amber bounce',(-3,-5,12),(0,1,10),'ff8443',7.,3.,[(1,0),(64,0),(73,989),(79,3233),(87,4345),(96,3611),(101,290),(103,0)]),
        ('Mirage · rim',(7,8,9.03),(0,.27,10),'ffac63',6.,.63,[(1,0),(66,0),(79,2210),(90,3560),(98,2110),(103,0)]),
        ('Mirage · skin',(1,-2,3.5),(0,.22,10),'bbcbef',6,2.63,[(1,0),(39,0),(58,369),(70,235),(87,1337),(100,393),(103,0)]),
        ('Mirage · eye light',(.38,3,2.63),(.1,3,9),'ff853c',2.,1.,[(1,0),(68,0),(84,206),(93,173),(100,61),(102,0)])]:
        lightobj=light(name,loc,targ,0,tint,sz,width=wd)
        lightobj.visible_glossy=False
        keys(lightobj.data,'energy',curve)
        if name=='Cold break':
            keys(lightobj.data,'energy',[(1,0),(36,0),(44,761),(52,1234),(59,2061),(67,1241),(74,380),(88,418),(97,514),(102,0)])
    cloudkey=light('Oblique cold rim',(4.12,3.86,5.25),(0.,3.32,10.57),0,'97ceff',3.4)
    side=light('Filament · grazing light',(-3.107,7.71,7.68),(0,4.73,9.83),0,'ffbb72',3.1)
    side.data.shape='ELLIPSE';side.data.size_y=1.16
    keys(side.data,'energy',[(1,0),(67,0),(77,324),(87,524),(97,421),(102,0)])
    cloudkey.data.shape='ELLIPSE';cloudkey.data.size_y=1.91
    cloudkey.visible_glossy=False
    keys(cloudkey.data,'energy',[(1,0),(38,0),(47,176),(52,480),(58,836),(60,590),(66,474),(72,0)])
    active('14   LIGHT    |    Flash')
    for name,loc,en,rad,colr,flashes in [
        ('Distant rumbles',(26,-8.,6),56300,2.53,'b3d8ff',[(19,1),(22,.63)]),
        ('Occultation',(-4,6,24),142000,3.9,'98cfff',[(48,.37),(59,1),(62,.58),(72,.76),(98,.47),(101,1.32)]),
        ('In the cloud',(2.1,18.,17.4),44000,3.1,'cad7ff',[(104,.62),(108,.27),(111,1.4),(114,.42),(119,.19)]),
        ('Behind the veil',(4.,-7,20),167000,4.1,'ffa251',[(79,.48),(83,.69),(88,1.04),(92,.84)])]:
        l=light(name,loc,None,0,colr,rad,typ='POINT')
        # Do not interpolate from frame one to a stroke in a different shot.
        data={1:0,flashes[0][0]-2:0,144:0}
        for fr,value in flashes:
            data[fr-1]=.035;data[fr]=value;data[fr+1]=value*.27;data[fr+2]=0
        keys(l.data,'energy',[(f,en*v) for f,v in sorted(data.items())])
    active('15   LIGHT    |    Clear air')
    rig=anchor('Dawn')
    keys(rig,'location',[(1,(0,0,0)),(103,(0,3,11)),(115,(1,16.1,11.7)),(126,(2.57,34,12.5)),(136,(4.5,52,13)),(144,(5.03,68.3,13))])
    for nm,loc,tint,sz,wd,en in [
        ('Edge of sun',(-9,-12,4),'ffbf83',6,.26,2530),
        ('Windward',(5.,-2,13),'e3f4ff',13,3.6,926),
        ('Canopy strip',(-10.,5,6),'83c5fe',9,.72,1471),
        ('Ice',(10,5,1.2),'b1d2ff',9.,4.,521)]:
        l=light(nm,loc,(0,0,0),0,tint,sz,rig,width=wd);keys(l.data,'energy',[(1,0),(103,0),(115,en*.08),(124,en*.66),(134,en),(144,en*.97)])
        l.visible_glossy=False
    from sunlight import flag
    flag(rig)
    fill=light('Cloud return · moving across the near wing',(10,7,3),(0,0,0),0,'b8ceeb',8.,rig)
    fill.data.shape='ELLIPSE';fill.data.size_y=4.54
    keys(fill,'location',[(120,(8.,.713,5.14)),(129,(9,3.515,6.04)),(135,(13.,8.,4.56)),(144,(10.,11.,3.43))])
    keys(fill.data,'energy',[(1,0.),(117,0.),(124,184.),(131,1007.),(135,1086.),(144,1327.)])
    fill.visible_glossy=False

