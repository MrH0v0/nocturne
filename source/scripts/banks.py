"""Deep sky: two 3D OpenVDB optical-depth fields plus Cycles scattering in front."""
from studio import *
def mul(t,n,m,x,y,op='MULTIPLY'):
    f=node(t,'ShaderNodeMath',x,y);f.operation=op
    for i,a in enumerate((n,m)):
        if isinstance(a,(float,int)):setin(f,i,float(a))
        else:t.links.new(a,f.inputs[i])
    return f.outputs[0]
def nearbank(S,args):
    if 'clear' in args.fx:return
    from cloudfront import crossing
    crossing(S)
    active('17   WEATHER    |    Crossing')
    for i,(x,y,z,sx,sy,sz,d,st,fn) in enumerate([
        (.9,5.71,8.9,14.,9.,9.,.082,91,114),
        (1.2,15.15,12.4,15.9,11.1,9.6,.548,103,129),
        (5.4,22.1,9.45,13.4,10.7,9.07,.26,103,134),
        (-5.4,23.7,17.1,9.4,11.4,8.12,.254,103,144),
        (9.49,26.47,18.2,9.07,9.65,7.28,.172,103,144),
        (7.15,32.28,10.64,11.39,8.13,6.1,.096,103,144),
        (3.3,38.12,13.84,12.43,4.86,4.7,.044,109,144)
    ]):
        v=bpy.data.volumes.new('Pressure front')
        v.filepath=str(volume_path('thunder_%d.vdb'%(i%2)))
        v.display.density=.14
        m,t,out=newmat('Vapour   ·   %.2f'%d)
        n=node(t,'ShaderNodeVolumePrincipled',160,200,Density=d,Color=col('c4d2e1'),Anisotropy=.37)
        setin(n,'Density Attribute','density')
        plug(t,n,0,out,'Volume')
        v.materials.append(m);vol=obj('Veil',v,loc=(x,y,z));vol.scale=(sx,sy,sz)
        vol.rotation_euler=(.25*i,.311*i,.508*i)
        vis(vol,st,fn)

