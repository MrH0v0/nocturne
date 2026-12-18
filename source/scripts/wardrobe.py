"""Photograph the issued meshes in the saved production scene, from both sides.
No new decals are made here. The cheek paint and helmet fittings are shared
Blender mesh datablocks with the actual principals in the cockpit.
"""
from studio import *
import build

def photograph(scene,args,info):
    scene.frame_set(19)
    pilots=[next(o for o in scene.objects if 'costume' in o and o.name.startswith(s)) for s in
            ('Hunter · lead','Hunter · second','Witness')]
    mounts=[next(o for o in lead.children_recursive if o.type=='EMPTY' and o.name.startswith('Helmet')) for lead in pilots]
    poses=[(a,[(ob,a.matrix_world.inverted()@ob.matrix_world) for ob in a.children_recursive if ob.type in ('MESH','CURVE')]) for a in mounts]
    dest=(args.dest or (ROOT/'lookdev')).resolve()
    dest.mkdir(exist_ok=True,parents=True)
    for shot,h in enumerate((1,-1)):
        S=bpy.data.scenes.new('Insignia   /  '+str(shot+1))
        bpy.context.window.scene=S
        build.set_profile(S,args);S.render.use_motion_blur=False
        S.frame_set(19)
        coll=active('Wardrobe     ·     '+str(shot))
        for j,who in enumerate([shot,2]):
            a,parts=poses[who]
            tilt=-4.5 if not shot else 4.5
            mount=anchor(pilots[who].name+'   |   loupe',None,(.0,h*(j-.50)*.523-.018,-.0005),(R(-3),0,R(tilt)))
            badge_count=[]
            for ob,xform in parts:
                node=ob.copy()
                node.animation_data_clear();node.parent=mount
                node.matrix_parent_inverse=Matrix.Identity(4)
                node.matrix_basis=xform;node.hide_render=False;node.hide_viewport=False
                coll.objects.link(node)
                if ' • helmet • ' in ob.name:
                    assert node.data==ob.data
                    badge_count.append(ob.name)
            assert len(badge_count)==(14 if who==2 else 8)
            info(pilots[who]['costume'],len(parts),'optical masks',len(badge_count))
        S.world=bpy.data.worlds.new('Graphite')
        S.world.color=col('2a343e')[:3]
        S.camera=camera('Side light',(2.246*h,.021,.139),(0,-.015,-.016),72.8)
        S.camera.data.dof.use_dof=True
        S.camera.data.dof.focus_distance=2.056
        S.camera.data.dof.aperture_fstop=9.5
        S.camera.data.dof.aperture_blades=11
        keylight=light('Window',(1.17*h,-.816,1.2),(0.,.0,.034),63.1,'dce4f1',1.416,width=.713)
        keylight.data.shape='ELLIPSE'
        light('Horizon',(-.665*h,1.14,.602),(0.,.0,.03),52.3,'c1dcff',1.46,width=.094)
        light('Ambience',(.981*h,1.44,.011),(0,.0,.021),14.8,'dbe9f3',1.4,width=.65).data.shape='ELLIPSE'
        light('Grazing orange',(-.492*h,-.863,.486),(0,.0,-.08),12.1,'ecb887',.963,width=.141)
        light('Negative bounce',(1.294*h,.093,-.71),(0,.0,.031),6.15,'a2c4ff',1.29,width=.53).data.shape='ELLIPSE'
        fabric=surface('Neutral · chalk','29333a',0.,.832,0.,pattern=(4.,'202e37'),bump=(124,.14,.0002))
        geo('Screen',[(-1.049*h,-1.59,-.98),(-1.049*h,1.59,-.98),(-1.049*h,1.59,.98),(-1.049*h,-1.59,.98)],[(0,1,2,3)],fabric,None,False)
        S.render.filepath=str(dest/('%s_%d.png'%(args.name,shot)))
        bpy.ops.render.render(scene=S.name,write_still=True)
        info('Inspected',shot,S.render.filepath)
    bpy.context.window.scene=scene

