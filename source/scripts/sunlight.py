"""A textured, moving casting plane for the clear-air shaft of low sun."""
from studio import *
def flag(rig):
    m,t,o=newmat('Cloudbreak · moving transmission')
    n=node(t,'ShaderNodeBsdfTransparent',326,146)
    c=node(t,'ShaderNodeTexCoord',-1287,116)
    u=node(t,'ShaderNodeMapping',-1048,141)
    keys(u.inputs['Location'],'default_value',[(99,(-19.,-4.,.125)),(120,(-6.57,-1.,.11)),(133,(0,0,.06)),(145,(6.,1.67,.09))])
    b=node(t,'ShaderNodeTexNoise',-718,141,Scale=.162,Detail=5.48,Roughness=.592,Distortion=.496)
    setin(u,'Scale',(.68,1.1,1.62))
    r=ramp(t,-349,72,[(0.,'191e25'),(.387,'323c49'),(.488,'777f87'),(.625,'f6f4ec'),(.72,'ffffff')])
    plug(t,c,'Object',u,0);plug(t,u,0,b,0);plug(t,b,'Fac',r,0);plug(t,r,0,n,0);plug(t,n,0,o,0)
    obj=geo('Cloud shadows · projection outside frame',[(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[(0,1,2,3)],m,rig,False)
    obj.location=(-11.56,-8.18,13.)
    obj.visible_camera=False;obj.visible_diffuse=False;obj.visible_glossy=False;obj.visible_transmission=False;obj.visible_volume_scatter=False
    vis(obj,110,144)
def west(t,tc,init):
    # A different HDR environment for the two sides of the cloud wall.
    m=node(t,'ShaderNodeMapping',-1553,-1567)
    setin(m,'Rotation',(R(-4.3),R(4.),R(93.)))
    env=node(t,'ShaderNodeTexEnvironment',-1244,-1623)
    env.image=bpy.data.images.load(str(A/'qwantani_sunset_puresky_2k.hdr'),check_existing=True)
    plug(t,tc,'Generated',m,0);plug(t,m,0,env,0)
    spec=node(t,'ShaderNodeVectorMath',-871,-1605);spec.operation='MINIMUM';setin(spec,1,(134.,112.,79.))
    plug(t,env,0,spec,0)
    env_mix=node(t,'ShaderNodeMixRGB',-343,490)
    t.links.new(init.inputs[0].links[0].from_socket,env_mix.inputs[1])
    plug(t,spec,0,env_mix,2);plug(t,env_mix,0,init,0)
    keys(env_mix.inputs[0],'default_value',[(1,0.),(102,0.),(119,.33),(129,.68),(144,.72)])
    display=node(t,'ShaderNodeVectorMath',-542,-1601);display.operation='SCALE'
    setin(display,'Scale',.0171);plug(t,spec,0,display,0)
    cool=node(t,'ShaderNodeVectorMath',-319,-1603);cool.operation='MULTIPLY'
    setin(cool,1,(.731,.943,1.32));plug(t,display,0,cool,0)
    return cool
