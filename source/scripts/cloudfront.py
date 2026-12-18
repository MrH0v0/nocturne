"""The cloud crossing. A dense advecting foreground and separate sunlit plane."""
from studio import *
from banks import mul

def crossing(S):
    active('17   WEATHER    |    Crossing')
    def drift(label,idx,sc,tilt,bounds,positions,opac,power):
        v=bpy.data.volumes.new(label)
        v.filepath=str(volume_path('thunder_%d.vdb'%idx))
        v.display.density=.008
        if hasattr(v,'space'):v.space='WORLD'
        m,t,out=newmat(label+'   /   forward haze')
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        d=node(t,'ShaderNodeVolumeInfo',-1320,332)
        x=node(t,'ShaderNodeValue',-1320,512)
        keys(x.outputs[0],'default_value',opac)
        rho=mul(t,d.outputs['Density'],x.outputs[0],-978,399)
        absorb=node(t,'ShaderNodeVolumeAbsorption',-332,565,Color=col('060a12'))
        t.links.new(mul(t,rho,.82,-655,550),absorb.inputs['Density'])
        scatter=node(t,'ShaderNodeVolumeScatter',-334,337,Color=col('b8d1e8'),Anisotropy=.32)
        t.links.new(mul(t,rho,.18,-652,286),scatter.inputs['Density'])
        # Neutral daylight in the cloud shadows. Lightning excites the same density.
        ambient=node(t,'ShaderNodeEmission',-333,-11,Color=col('c3e2ff'))
        l=node(t,'ShaderNodeValue',-978,9)
        keys(l.outputs[0],'default_value',power)
        t.links.new(mul(t,rho,l.outputs[0],-628,-46),ambient.inputs['Strength'])
        one=node(t,'ShaderNodeAddShader',11,493)
        two=node(t,'ShaderNodeAddShader',289,318)
        plug(t,absorb,0,one,0);plug(t,scatter,0,one,1);plug(t,one,0,two,0);plug(t,ambient,0,two,1);plug(t,two,0,out,'Volume')
        v.materials.append(m)
        cloud=obj(label,v)
        cloud.scale=sc;cloud.rotation_euler=tuple(R(i) for i in tilt)
        keys(cloud,'location',positions);vis(cloud,*bounds)
        cloud.visible_glossy=False
    drift('01  Cumulus · edge caught over the canopy',0,(13.,13.7,7.1),(12,-17,-13),(92,102),
        [(92,(4.1,12.3,7.88)),(97,(2.16,6.07,6.7)),(101,(.3,1.66,5.9)),(102,(-.48,.76,5.71))],
        [(92,.002),(96,.083),(98,.196),(100,.85),(101,1.47),(102,1.23)],
        [(92,.278),(95,.253),(97,.37),(98,1.53),(99,.69),(100,1.43),(101,11.7),(102,4.4)])
    drift('02  Cumulus · hidden turn',1,(26.9,26.8,17.1),(-12,-6,24),(103,129),
        [(103,(3.1,13.51,11.7)),(117,(3.9,14.07,11.9)),(129,(4.6,14.47,12.43))],
        [(103,.724),(108,.598),(113,.361),(116,.236),(119,.142),(122,.103),(129,.002)],
        [(103,3.57),(104,2.87),(105,.919),(107,.287),(108,.693),(110,.323),(111,3.82),(112,1.012),(113,.524),(114,.975),(118,.394),(126,.616)])
