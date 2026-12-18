"""Cinematic distant storm volumes with baked optical paths and moving 3D parallax."""
from studio import *
from banks import mul
def lightpoll(S,cams):
    w=S.world;t=w.node_tree
    out=next(n for n in t.nodes if n.type=='OUTPUT_WORLD')
    init=next(n for n in t.nodes if n.type=='BACKGROUND')
    tc=next(n for n in t.nodes if n.type=='TEX_COORD')
    keydir=node(t,'ShaderNodeVectorMath',-1135,-482);keydir.operation='DOT_PRODUCT'
    plug(t,tc,'Generated',keydir,0)
    vals=[(1,19,0,.471,.173),(37,19,0,.455,.167),(38,60,1,-.275,.135),(67,60,1,-.262,.09),(88,88,1,-.328,.019),(102,88,1,-.271,.018),(103,134,2,.266,.269),(144,134,2,.251,.227)]
    for f,fp,c,x,y in vals:
        S.frame_set(fp);cam=cams[c];m=cam.matrix_world
        aim=V((x*18/cam.data.lens,y*18/cam.data.lens,-1)).normalized()
        key(keydir.inputs[1],'default_value',f,m.to_3x3()@aim)
    h=node(t,'ShaderNodeMapRange',-868,-498,From_Min=.39,From_Max=1.)
    # Three-dimensional storm aperture. The corona is interrupted by layers of vapour.
    nn=node(t,'ShaderNodeTexNoise',-1857,-822,Scale=3.61,Detail=8.,Roughness=.61,Distortion=.68)
    nn.noise_dimensions='4D'
    plug(t,tc,'Generated',nn,'Vector')
    keys(nn.inputs['W'],'default_value',[(1,1.01),(37,1.126),(38,.074),(101,.257),(103,5.85),(144,5.926)])
    nraw=mul(t,nn.outputs['Fac'],.46,-1693,-614,'SUBTRACT')
    gain=node(t,'ShaderNodeValue',-1654,-1027)
    keys(gain.outputs[0],'default_value',[(1,.307),(37,.307),(38,1.21),(102,1.21),(103,.253),(144,.253)])
    uneven=mul(t,nraw,gain.outputs[0],-1440,-672)
    hot=mul(t,keydir.outputs['Value'],uneven,-1105,-858,'SUBTRACT')
    t.links.new(hot,h.inputs['Value'])
    for f,v in [(1,.912),(37,.912),(38,.446),(102,.446),(103,.914),(144,.913)]:
        key(h.inputs['From Min'],'default_value',f,v)
    def gradient(y,stops):
        n=ramp(t,-619,y,stops);plug(t,h,0,n,0);return n
    ice=gradient(-493,[(0,(.009,.018,.033)),(.38,(.027,.048,.085)),(.657,(.069,.126,.215)),(.82,(.188,.263,.382)),(.94,(.558,.893,1.41)),(1.,(1.493,2.39,3.86))])
    red=gradient(-775,[(0,(.018,.014,.023)),(.44,(.071,.019,.012)),(.648,(.261,.048,.013)),(.786,(1.436,.266,.051)),(.94,(3.81,1.32,.117)),(1.,(8.67,4.75,1.31))])
    day=gradient(-1002,[(0,(.011,.041,.084)),(.52,(.039,.122,.175)),(.868,(.164,.239,.347)),(.972,(.218,.302,.387)),(1.,(.37,.407,.453))])
    me=node(t,'ShaderNodeMixRGB',-282,-551);plug(t,ice,0,me,1);plug(t,red,0,me,2)
    keys(me.inputs[0],'default_value',[(1,0.),(67,0.),(77,.827),(84,1.),(94,1.),(101,0.)])
    from sunlight import west
    sunset=west(t,tc,init)
    mist=node(t,'ShaderNodeMixRGB',-277,-1193);mist.blend_type='ADD'
    setin(mist,0,.289);plug(t,sunset,0,mist,1);plug(t,day,0,mist,2)
    mq=node(t,'ShaderNodeMixRGB',-54,-692);plug(t,me,0,mq,1);plug(t,mist,0,mq,2)
    keys(mq.inputs[0],'default_value',[(1,0.),(102,0.),(103,1.)])
    b=node(t,'ShaderNodeBackground',214,-551,Strength=1.)
    plug(t,mq,0,b,'Color')
    keys(b.inputs['Strength'],'default_value',[(1,.45),(16,.86),(19,2.811),(23,1.19),(33,.52),(43,.74),(52,1.7),(60,3.17),(64,1.97),(71,.966),(79,1.69),(88,2.37),(96,2.012),(101,8.),(105,1.1),(112,1.44),(118,.76),(136,1.69),(144,1.43)])
    l=node(t,'ShaderNodeLightPath',224,-251)
    mixn=node(t,'ShaderNodeMixShader',538,-2)
    val=mul(t,l.outputs['Is Camera Ray'],l.outputs['Is Transmission Ray'],421,-247,'MAXIMUM')
    t.links.new(val,mixn.inputs[0]);plug(t,init,0,mixn,1);plug(t,b,0,mixn,2)
    out.location=(815,0);plug(t,mixn,0,out,'Surface')
def mat_deep(tone,hd,inten):
    m,t,out=newmat('Cirrus   |   '+tone)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    dens=node(t,'ShaderNodeVolumeInfo',-1090,341)
    ir=node(t,'ShaderNodeAttribute',-1152,-30);ir.attribute_name='illum'
    dt=mul(t,dens.outputs['Density'],hd,-850,472)
    h=mul(t,ir.outputs['Fac'],.1527,-867,-26)
    if tone=='day':colors=[(0,(.012,.021,.046)),(.291,(.042,.066,.091)),(.43,(.108,.156,.221)),(.634,(.271,.392,.507)),(.754,(.81,.833,.852)),(.908,(2.821,1.76,.994)),(1.,(7.5,3.98,1.68))]
    else:colors=[(0,(.009,.019,.039)),(.22,(.023,.048,.082)),(.425,(.066,.126,.205)),(.624,(.197,.326,.492)),(.803,(.545,.875,1.36)),(.943,(1.35,2.007,2.779)),(1.,(2.61,3.907,5.041))]
    rr=ramp(t,-591,-115,colors);t.links.new(h,rr.inputs[0])
    shade=rr.outputs[0]
    if tone=='storm':
        r=ramp(t,-601,-427,[(0,(.016,.012,.022)),(.26,(.049,.023,.028)),(.46,(.214,.053,.024)),(.6,(.613,.112,.018)),(.75,(1.49,.379,.034)),(.91,(4.811,1.936,.192)),(1,(9.72,5.56,.937))])
        t.links.new(h,r.inputs[0])
        # Cycles 5.3 can fail in optimize_volume_output on a nonzero legacy MixRGB.
        # Interpolate linear radiance with two scale nodes instead.
        transition=[(38,0.),(66,0.),(72,.314),(81,1.),(96,1.),(102,0.)]
        for index,source in enumerate([rr,r]):
            scale=node(t,'ShaderNodeVectorMath',-272,-194-index*258)
            scale.operation='SCALE';plug(t,source,0,scale,0)
            keys(scale.inputs['Scale'],'default_value',[(f,weight if index else 1.-weight) for f,weight in transition])
            if index==0:blue=scale
        combined=node(t,'ShaderNodeVectorMath',-72,-223)
        combined.operation='ADD'
        plug(t,blue,0,combined,0);plug(t,scale,0,combined,1)
        shade=combined.outputs[0]
    absn=node(t,'ShaderNodeVolumeAbsorption',0,326,Color=(0.,0.,0.,1.))
    t.links.new(dt,absn.inputs['Density'])
    light=node(t,'ShaderNodeEmission',7,85)
    t.links.new(shade,light.inputs['Color'])
    v=node(t,'ShaderNodeValue',-683,224)
    wt=mul(t,v.outputs[0],dt,-287,139)
    t.links.new(wt,light.inputs['Strength'])
    z=node(t,'ShaderNodeAddShader',302,232)
    plug(t,absn,0,z,0);plug(t,light,0,z,1);plug(t,z,0,out,'Volume')
    cues={'day':[(103,.236),(111,1.452),(116,.574),(126,.785),(134,.946),(144,.774)],
          'hunt':[(1,.519),(17,.742),(19,1.99),(21,.97),(23,1.32),(27,.653),(37,.428)],
          'storm':[(38,.587),(46,.87),(48,1.536),(53,1.132),(59,2.29),(61,1.79),(63,1.954),(68,1.01),(72,2.076),(76,1.238),(87,1.89),(96,1.53),(101,5.3),(102,7.)]}
    keys(v.outputs[0],'default_value',[(f,w*inten) for f,w in cues[tone]])
    return m
def setup(S,cams,args):
    lightpoll(S,cams)
    if 'clear' in args.fx:return
    active('16   WEATHER    |    Storm formations')
    for cam,fr,frs,sty in zip(cams,[19,64,135],[(1,37),(38,102),(103,144)],['hunt','storm','day']):
        S.frame_set(fr);mx=cam.matrix_world;ori=mx.to_3x3()
        u=ori.col[0].normalized();d=-ori.col[2].normalized();v=ori.col[1].normalized()
        q=Matrix((u,d,v)).transposed().to_quaternion()
        loc=mx.translation.copy()
        def cum(i,x,y,depth,w,tall,phase,ang,drift,opacity=1.):
            world=18/cam.data.lens*depth
            sc=(world*w,world*w*.68,world*w*tall)
            dat=bpy.data.volumes.new('EmberGen / %02d'%i)
            dat.filepath=str(volume_path('cumulo_%02d.vdb'%i));dat.display.density=.037
            dat.materials.append(mat_deep(sty,62.*opacity/sc[1],phase))
            pos=loc+d*depth+(u*x+v*y)*world
            ob=obj('Cumulo · %02d'%i,dat,None,pos)
            ob.rotation_euler=(q@Euler(tuple(R(a) for a in ang)).to_quaternion()).to_euler()
            ob.scale=sc;ob.visible_glossy=False;ob.visible_diffuse=False;ob.visible_shadow=False
            vis(ob,*frs)
            move=u*drift*world
            keys(ob,'location',[(frs[0],pos-move*.464),(frs[1],pos+move*.536)])
        if sty=='hunt':
            cum(1,-.039,.127,69,1.344,1.327,.408,(12,-4,1),-.12,1.74)
            cum(3,.667,.496,51,.79,1.43,.49,(-9,176,-2),-.134,1.84)
            cum(8,-.51,.281,42,.941,1.28,.154,(-2,168,23),-.145,1.6)
            cum(2,1.017,-.066,36,.728,1.03,.341,(2,-11,-8),-.22,1.73)
        if sty=='storm':
            cum(1,-.153,-.183,71,1.07,1.269,.689,(-11,7,4),.049,1.38)
            cum(8,.742,.381,47,.827,1.376,.31,(8,150,7),.091,1.36)
            cum(10,-.17,.424,38,.836,1.68,.787,(7,198,9),.066,1.79)
            cum(2,-.702,.119,34,.556,1.481,.412,(-11,16,4),.081,1.29)
            cum(3,-.21,-.393,33,.793,1.526,1.164,(3,17,0),.118,1.87)
            cum(8,.733,-.027,32,.677,1.482,.546,(-11,-16,14),.126,1.52)
        if sty=='day':
            cum(1,-.047,-.141,219,1.33,1.052,1.043,(-5,8,-9),-.013,2.51)
            cum(2,.646,-.089,159,.84,1.504,1.137,(9,-7,-5),-.019,2.47)
            cum(3,-.713,.086,143,.762,1.54,.388,(9,13,12),-.025,2.63)
            cum(10,-.18,-.297,112,1.165,1.36,1.075,(14,-8,-12),-.031,2.61)
            cum(8,.75,-.271,98,.703,1.576,.947,(7,-11,-24),-.046,1.98)
            cum(3,-.725,-.449,71,.694,1.022,.688,(-8,21,7),-.052,2.13)
    S.frame_set(1)

