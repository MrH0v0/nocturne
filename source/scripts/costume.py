"""Look development. Neutral inspection of the actual three-dimensional helmet decals."""
from studio import *
from crew import helmet
from finish import finish_kit
import build
def review(args,info):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S=bpy.context.scene
    build.set_profile(S,args)
    active("COSTUME")
    m=material_kit();finish_kit(m)
    for cn in [True,False]:
        p=anchor("Vesper" if cn else "Hunter",None,(0,.253 if cn else -.253,0))
        helmet(p,m,cn)
    light('Window',(1,-.46,1.05),(0,0,0),36,'f3ebde',1.61)
    light('Backlight',(-.71,.216,.67),(0,0,0),57,'b3dbff',1.1)
    light('Bounce',(1.,.85,-.17),(0,0,0),12,'b3ccff',.56)
    S.world=bpy.data.worlds.new('Dusk');S.world.color=col('444e5c')[:3]
    for i,h in enumerate([1,-1]):
        S.camera=camera('Wardrobe',(.94*h,.035,.125),(0,0,.006),31.4)
        S.render.filepath=str(ROOT/'lookdev'/('%s_%d.png'%(args.name,i)))
        bpy.ops.render.render(write_still=True)
        info('wardrobe',h)

