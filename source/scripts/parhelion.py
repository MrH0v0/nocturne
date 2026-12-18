"""NOCTURNE   /   Last echo.

An optional variation on shot two. The phosphor cage is a reflected set, not
a composited graphic. Its depth, size and movement come from the pilot's
curved visor. Blender traces it only on glossy paths originating at the glass.
The apparatus is a fictional stage prop. No readouts or real flight data.

Run with --background --factory-startup --disable-autoexec --python-exit-code 3
--python parhelion.py -- --root <unpacked Studio> --write Nocturne_Echo.blend
"""
from pathlib import Path
import argparse, sys
parser=argparse.ArgumentParser()
parser.add_argument('--root',type=Path,required=True)
parser.add_argument('--source',default='Nocturne_Cinema.blend')
parser.add_argument('--write',required=True)
parser.add_argument('--brightness',type=float,default=20.)
parser.add_argument('--radius',type=float,default=.851)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
root=args.root.resolve()
src=(root/args.source).resolve()
dst=(root/args.write).resolve()
if src.parent!=root or not src.is_file() or dst.parent!=root or dst.suffix!='.blend' or dst.exists():
    raise FileExistsError(dst)
sys.path.insert(0,str(root/'source'/'scripts'))
from raccord import capture
from edit import *
from passage import lightset
from reflex import projected,film_point
PREFIX='Parhelion   /   '

def reflection_path(S,mount,platform):
    # Fit a three-dimensional lighting prop at several frames. Keep the prop
    # attached to the seat between poses so the moving head, lens curvature
    # and the camera decide the motion of the reflection.
    rig=anchor(PREFIX+'optical bench',platform)
    rig.rotation_mode='QUATERNION'
    glass=[]
    prev=None
    marks=[(217,.435,.614,2.),(230,.412,.597,-3.),(245,.382,.567,-8.),
           (262,.338,.502,-15.),(280,.285,.434,-22.),(300,.243,.319,-28.)]
    for f,x,y,tilt in marks:
        S.frame_set(f)
        cam=S.camera
        pose=capture(cam)
        W=mount.matrix_world.copy()
        relative=platform.matrix_world.inverted()@W
        def place(a,u):
            pt,ray=projected(cam,mount,a,u)
            return relative@(pt+ray*.248),pose.screen(W@pt),W@pt
        def solve(px,py):
            a,u=.858,.046
            for _ in range(12):
                stage,screen,center=place(a,u)
                dist=V((px,py))-screen
                if dist.length<.000009:break
                da=(place(a+.00055,u)[1]-screen)/.00055
                du=(place(a,u+.00055)[1]-screen)/.00055
                delta=Matrix((da,du)).transposed().inverted()@dist
                a+=clamp(delta.x,-.144,.144)
                u+=clamp(delta.y,-.215,.215)
            if dist.length>.015 or abs(a)>1.31 or abs(u)>1.05:
                raise ValueError((f,a,u,dist,px,py))
            return stage,center,a,u
        pos,focus,a,u=solve(x,y)
        Dx=solve(x+.0105,y)[0]-solve(x-.0105,y)[0]
        Dy=solve(x,y+.0105/.45)[0]-solve(x,y-.0105/.45)[0]
        ex=Dx.normalized();ez=ex.cross(Dy).normalized();ey=ez.cross(ex)
        q=Matrix((ex,ey,ez)).transposed().to_quaternion()@Euler((R(-6.),R(14.),R(tilt))).to_quaternion()
        if prev and prev.dot(q)<0:q.negate()
        prev=q.copy()
        R0=clamp((Dx.length*Dy.length)**.5/.021*.074,.063,.165)*args.radius
        key(rig,'location',f,pos)
        key(rig,'rotation_quaternion',f,q)
        key(rig,'scale',f,(R0*.936,R0*1.082,R0))
        glass.append((f,focus))
        print(f,'surface',round(a,3),round(u,3),'radius',round(R0,3),'offset',tuple(round(z,3)for z in pos),flush=True)
    return rig,glass

def phosphor(label,tint,energy,glass,cues):
    mat,t,out=newmat(PREFIX+label)
    if hasattr(mat.cycles,'emission_sampling'):mat.cycles.emission_sampling='NONE'
    mat.diffuse_color=col(tint)
    # Use the previous vertex of the light path to mask the outside
    # canopy. The screen may be seen only in the pilot's visor.
    geom=node(t,'ShaderNodeNewGeometry',-1607,191)
    rays=node(t,'ShaderNodeLightPath',-1607,-360)
    scale=node(t,'ShaderNodeVectorMath',-1368,116);scale.operation='SCALE'
    plug(t,geom,'Incoming',scale,0);plug(t,rays,'Ray Length',scale,'Scale')
    prev=node(t,'ShaderNodeVectorMath',-1160,198);prev.operation='ADD'
    plug(t,geom,'Position',prev,0);plug(t,scale,0,prev,1)
    d=node(t,'ShaderNodeVectorMath',-918,127);d.operation='DISTANCE'
    plug(t,prev,0,d,0);keys(d.inputs[1],'default_value',glass)
    fade=node(t,'ShaderNodeMapRange',-647,134,From_Min=.072,From_Max=.106,To_Min=1.,To_Max=.0)
    fade.interpolation_type='SMOOTHERSTEP'
    plug(t,d,'Value',fade,0)
    glow=node(t,'ShaderNodeEmission',-202,-53,Color=col(tint))
    keys(glow.inputs['Strength'],'default_value',[(f,g*min(32.,energy*args.brightness))for f,g in cues])
    clear=node(t,'ShaderNodeBsdfTransparent',-197,191)
    # Reflect the luminous trace without blocking the practical light
    # behind it when the phosphor decays.
    bright=node(t,'ShaderNodeAddShader',32,75)
    plug(t,clear,0,bright,0);plug(t,glow,0,bright,1)
    q=node(t,'ShaderNodeMixShader',305,202)
    plug(t,fade,0,q,0);plug(t,clear,0,q,1);plug(t,bright,0,q,2);plug(t,q,0,out,0)
    return mat

def sculpt(S,rig,glass):
    field=[(216,.89),(219,1.02),(230,.77),(242,.936),(250,1.059),(256,1.139),(265,1.217),
           (275,.981),(282,.535),(294,.068),(300,.0)]
    signal=[(216,.61),(219,.96),(222,.72),(228,.436),(233,.512),(239,.943),(242,.721),
            (245,.246),(250,.04),(253,.0),(301,.0)]
    north=phosphor('green glass','76dac8',.326,glass,field)
    haze=phosphor('afterlight','80e5e0',.191,glass,field)
    ticks=phosphor('scale divisions','b1fff2',.606,glass,field)
    reed=phosphor('observation','a4ffe3',.772,glass,field)
    trace=phosphor('fading trace','77d5c5',.218,glass,field)
    gold=phosphor('one echo','ff9d53',1.21,glass,signal)
    amber=phosphor('old returns','ff9e5c',.659,glass,signal)
    def pt(r,a,z=0):
        return (r*cos(R(a)),r*sin(R(a)),z)
    def arc(r,lo,hi,z=0):
        return [pt(r,a,z)for a in np.linspace(lo,hi,1+int(max(4.,(hi-lo)*.71)))]
    def wire(label,strokes,radius,m,p=rig):
        o=chain(PREFIX+label,strokes,radius,m,p,2)
        o.visible_shadow=False;o.visible_camera=False;o.visible_glossy=True
        o.visible_diffuse=False;o.visible_transmission=False;o.visible_volume_scatter=False
        o.display_type='WIRE'
        vis2(o,217,300)
        return o
    wire('segmented rim',[arc(1.,q*90+3.3,q*90+86.7,.0)for q in range(4)],.0097,north)
    wire('echoes of the rim',[arc(1.049,q*90+9.4,q*90+80.6,-.014)for q in range(4)],.0047,haze)
    wire('concentric rings',[arc(r,j*90+6,j*90+84,-.019)for r in [.34,.68] for j in range(4)],.0081,haze)
    wire('radial dashes',[[pt(r0,a,.0),pt(r1,a,.0)]for a in range(0,360,45)
                          for r0,r1 in [(.107,.218),(.276,.309),(.361,.493),(.535,.63),(.716,.803),(.847,.914)]],.0063,haze)
    wire('broken graduation',[[pt(.951,a),pt(1.033 if a%45 else 1.099,a)]for a in range(0,360,15)],.0106,ticks)
    wire('small graduation',[[pt(.96,a),pt(1.,a)]for a in range(0,360,5)if a%15],.0068,north)
    wire('gaps in the light',[arc(1.014,a-8,a-3,.019)for a in (0,45,90,135,218,272,315)],.0125,ticks)
    wire('parked center',[[(-.049,-.041,.0),(0.,.048,.0),(.049,-.041,.0)]],.0098,ticks)
    # Small spill vents are at a different depth from the indicator.
    wire('louvers',[[(-1.118+i*.004,.489-i*.071,-.039),(-1.007-i*.008,.489-i*.071,-.039)] for i in range(6)],.0091,north)
    wire('index',[[(-.244,-1.062,.017),(-.17,-1.136,.017),(-.035,-1.136,.017)],
                 [(.035,-1.136,.017),(.17,-1.136,.017),(.244,-1.062,.017)]],.009,north)
    # Moving needle and the falloff behind it share the same pivot.
    rotor=anchor(PREFIX+'sweep',rig)
    wire('sweep line',[[pt(.065,0,.039),pt(.976,0,.039)]],.0106,reed,rotor)
    wire('phosphor persistence',[[(*pt(.132,j*2.5,.04),.18),(*pt(.958,j*2.5,.04),1.29-.115*j)]
                                 for j in range(1,11)],.0187,trace,rotor)
    keys(rotor,'rotation_euler',[(f,(0.,0.,R(41.-(f-219)*8.47)))for f in range(210,310,10)])
    for fc in curves(rotor):
        for k in fc.keyframe_points:k.interpolation='LINEAR'
    hit=anchor(PREFIX+'last return',rig)
    wire('one bright return',[[(-.052,.0,.0),(.052,.0,.0)]],.061,gold,hit)
    wire('resolving',[[(-.067,.092,.0),(-.116,.092,.0),(-.116,-.021,.0)],
                      [(.067,-.092,.0),(.116,-.092,.0),(.116,.021,.0)]],.022,amber,hit)
    wire('memory',[[(-.12-i*.074,-.008-i*.034,.01),(-.089-i*.079,-.004-i*.034,.01)] for i in range(3)],.012,amber,hit)
    keys(hit,'location',[(217,(.282,.246,.074)),(222,(.358,.281,.074)),(235,(.607,.327,.074)),
                         (242,(.727,.372,.074)),(249,(.829,.411,.074)),(253,(.858,.426,.074))])

def install(S):
    assert 'Echo' not in S
    active('46   OPTICS    |    Last echo')
    actor=get('Hunter · lead')
    mount=get('Helmet',actor.children_recursive)
    face=get('Pilot   ·   periorbital study',mount.children)
    bench,glass=reflection_path(S,mount,get('HUNTER  ·'))
    sculpt(S,bench,glass)
    lens=mat('Noctilucent   /   green to amber').node_tree.nodes.get('Principled BSDF')
    coat=lens.inputs['Coat Roughness']
    r0=coat.default_value
    keys(coat,'default_value',[(216,r0),(217,.051),(234,.049),(251,.052),(276,.06),(300,r0),(301,r0)])
    # Soften the horizontal practical when it crosses the last return.
    # The glow remains present on both sides of the cut.
    for name,gain in [('Cold sidelight',.71),('Shoulder silver',.65),('Gold in shadow',.80)]:
        lum=get('Reflection  /  '+name)
        fc=next(x for x in curves(lum.data) if x.data_path=='energy')
        for point in fc.keyframe_points:
            if 217<=point.co.x<=300:
                point.co.y*=gain
                point.handle_left.y*=gain
                point.handle_right.y*=gain
        fc.update()
    receiver=lightset('Echo under glass',[o for o in face.children_recursive if o.name.startswith(
        ('Performance  /  epidermis','Acting  /  wet','Limen   /   liquid','Performance  /  Iris','Performance  /  Cornea','Tear   /'))])
    lamp=light(PREFIX+'leakage',(.143,.276,-.05),(.024,.001,.005),0.,'88f5dc',.036,face,width=.061)
    lamp.light_linking.receiver_collection=receiver
    lamp.visible_shadow=False;lamp.visible_volume_scatter=False
    lamp.data.volume_factor=.0;lamp.data.use_custom_distance=True;lamp.data.cutoff_distance=.51
    keys(lamp.data,'energy',[(f,v*.013) for f,v in [(216,.04),(219,.531),(230,.312),(239,.436),
        (245,.177),(251,.074),(258,.243),(265,.377),(272,.193),(282,.064),(295,.0)]])
    vis2(lamp,217,300)
    S['Echo']='217–300   /   one fading amber echo, the next sweep finds nothing.'
    S.frame_set(1002)

bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
install(bpy.context.scene)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
assert dst.stat().st_size>1e7
print('SAVED',dst.name,dst.stat().st_size,flush=True)
