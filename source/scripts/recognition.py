"""A measured approach to the opposite visor. Preserve the negative's first bearing."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from raccord import *

def interior_lighting(s,actor,head):
    active('04   PORTRAIT    |    Across the glass')
    # A patch from the other canopy, broken by its bow. It starts as a cold
    # reflection in two eyes and takes on the rust colour of the moving hand.
    for i,(src,tgt,size,wide,tint,strength) in enumerate([
        ((.073,.081,.095),(.018,.013,.007),.013,.0031,'e3f5ff',.0057),
        ((.052,.082,.097),(-.029,.013,.005),.005,.0024,'a1ccf7',.0027),
        ((-.081,.093,-.029),(-.017,.021,.003),.043,.016,'ffb170',.047)]):
        l=light('Witness   /   reflected canopy',src,tgt,0.,tint,size,head,width=wide)
        l.data.volume_factor=0.
        l.data.use_custom_distance=True;l.data.cutoff_distance=.263
        l.data.diffuse_factor=.083 if i<2 else .72
        l.visible_shadow=False
        l.visible_glossy=i<2
        l.visible_transmission=False
        l.rotation_mode='QUATERNION'
        for f,sd in [(445,-.023),(471,-.019),(499,-.006),(516,.013),(539,.026)]:
            loc=V(src)+V((sd,0.,-sd*.23))
            q=(V(tgt)-loc).to_track_quat('-Z','Y')@Euler((0.,0.,-.48)).to_quaternion()
            key(l,'location',f,loc);key(l,'rotation_quaternion',f,q)
        course=([(445,0.),(455,.01),(470,.42),(482,1.122),(486,.641),(494,.383),(501,.923),
                 (506,1.19),(509,.913),(514,.817),(521,.218),(531,0.)] if i<2 else
                [(445,0.),(470,.05),(491,.313),(501,.475),(509,.871),(515,1.07),(518,.86),(525,.23),(540,0.)])
        keys(l.data,'energy',[(f,e*strength) for f,e in course])
        vis2(l,445,540)

def reflection(s,head,eyes):
    # A compact angular environment used only at the clear corneal interface.
    # Evaluate the view and real surface normal at each shaded point.
    # No points, sprites or screen-space texture are placed over the eyes.
    s.frame_set(505)
    view=s.camera.matrix_world.translation.copy()
    graph=bpy.context.evaluated_depsgraph_get()
    batch=[]
    for eye in eyes:
        surf=eye.evaluated_get(graph)
        v=min([v for v in surf.data.vertices if v.co.y>.022],
              key=lambda v:(v.co.x+.00425)**2+(v.co.z+.00325)**2)
        point=surf.matrix_world@v.co
        normal=(surf.matrix_world.to_quaternion()@v.normal).normalized()
        ray=(view-point).normalized()
        sky=(-ray+2.*normal.dot(ray)*normal).normalized()
        batch.append((eye,head.matrix_world.to_quaternion().inverted()@sky))
    for idx,(eye,glints) in enumerate(batch):
        cap=eye.active_material.copy()
        cap.name='Optical   /   moving horizon '+str(idx+1)
        eye.active_material=cap
        tree=cap.node_tree
        out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
        old=out.inputs[0].links[0].from_socket
        polish=next(n.inputs['Roughness'] for n in tree.nodes if n.bl_idname=='ShaderNodeBsdfAnisotropic')
        gloss=polish.default_value
        keys(polish,'default_value',[(444,gloss),(468,.042),(490,.029),(518,.032),(540,gloss)])
        tc=node(tree,'ShaderNodeTexCoord',-1206,-860)
        plane=node(tree,'ShaderNodeVectorMath',-981,-710);plane.operation='MULTIPLY'
        setin(plane,1,(1.,.0,1.));plug(tree,tc,'Object',plane,0)
        radius=node(tree,'ShaderNodeVectorMath',-751,-1426);radius.operation='LENGTH'
        plug(tree,plane,0,radius,0)
        taper=node(tree,'ShaderNodeMapRange',-482,-1466,From_Min=.0072,From_Max=.0127,To_Min=1.,To_Max=.046)
        plug(tree,radius,'Value',taper,0)
        cg=node(tree,'ShaderNodeNewGeometry',-1206,-240)
        re=node(tree,'ShaderNodeVectorMath',-985,-200)
        re.operation='REFLECT';plug(tree,cg,'Incoming',re,0);plug(tree,cg,'Normal',re,1)
        for j,(d,size,y,r,gain) in enumerate([
                  ((0.,0.,0.),.008,-210,'ecf8ff',3.43),
                  ((.195,.057,-.021),.0024,-610,'ffdfad',1.37),
                  ((-.034,-.014,-.028),.045,-1010,'85c0ef',.187)]):
            dot=node(tree,'ShaderNodeVectorMath',-741,y)
            dot.operation='DOT_PRODUCT'
            plug(tree,re,0,dot,0)
            for f in (445,466,478,487,495,505,512,519,526,540):
                s.frame_set(f)
                drag=V((.0013*(f-505),0.,-.00061*(f-505)))
                incident=(head.matrix_world.to_quaternion()@(glints+V(d)+drag)).normalized()
                key(dot.inputs[1],'default_value',f,-incident)
            spread=node(tree,'ShaderNodeMapRange',-451,y,From_Min=1.-size,From_Max=1.-size*.05,To_Min=0.,To_Max=1.)
            spread.interpolation_type='SMOOTHERSTEP'
            plug(tree,dot,'Value',spread,0)
            amp=node(tree,'ShaderNodeMath',-227,y);amp.operation='MULTIPLY'
            edge=node(tree,'ShaderNodeMath',-233,y-119);edge.operation='MULTIPLY'
            plug(tree,spread,0,edge,0);plug(tree,taper,0,edge,1);plug(tree,edge,0,amp,0)
            levels=[(444,0.),(459,.08),(478,.61),(482,1.19),(491,.63),(498,.49),(502,.87),(506,1.12),(515,.96),(519,.48),(526,0.)]
            keys(amp.inputs[1],'default_value',[(f,gain*h) for f,h in levels])
            glow=node(tree,'ShaderNodeEmission',84,y,Color=col(r))
            plug(tree,amp,0,glow,1)
            add=node(tree,'ShaderNodeAddShader',492+239*j,202-j*179)
            tree.links.new(old,add.inputs[0]);plug(tree,glow,0,add,1)
            old=add.outputs[0]
        out.location=(1221,94)
        tree.links.new(old,out.inputs[0])
        print('Corneal environment',idx,list(glints),flush=True)
    s.frame_set(505)
    
def in_the_glass(s):
    s.frame_set(505)
    cam=s.camera
    assert cam.name.startswith('02   /   A line of sight') and not cam.parent
    visitor=next(o for o in s.objects if o.get('costume')=='CN')
    head=get('Pilot   ·   periorbital study',visitor.children_recursive)
    eyes=group('Performance  /  Cornea',head.children_recursive)
    assert len(eyes)==2
    # Lens and position are keyed independently. Only the speed of the
    # last section of the continuous push changes.
    samples={}
    for f in range(443,542):
        s.frame_set(f)
        v=capture(cam)
        pts=[center(o) for o in eyes]
        mid=(pts[0]+pts[1])*.5
        samples[f]=(v,mid,(v.screen(pts[0])-v.screen(pts[1])).length)
    start=samples[444][0].mm
    start_slope=start-samples[443][0].mm
    for f,(v,mid,gap) in samples.items():
        if f<445:continue
        mm=zoom([(444,start,start_slope),(458,99.6,4.136),(474,190.43,6.89),(486,264.,5.17),
                 (497,313.,3.21),(509,341.4,1.644),(520,355.,.93),(533,364.,.48),(541,367.,.3)],f)
        base=(mid-v.o).normalized()
        k=ease((f-450.)/58.)
        moved=v.o+base*(1.61*k+.224*ease((f-508.)/33.))
        depth=-(v.q.inverted()@(mid-moved)).z
        t=ease((f-448.)/29.)
        focus=mix(v.depth-(moved-v.o).length,depth,t)
        # After the glance the focus follows the hand, with no return to
        # the face between two consecutive fingers.
        focus-=hermite([(444,0.,0.),(510,0.,0.),(515,.032,.026),(520,.313,.058),(524,.402,.0),
                        (530,.391,-.002),(534,.396,-.007),(541,.341,-.006)],f)
        stop=mix(v.stop,16.4,ease((f-446.)/38.))+4.11*ease((f-505.)/19.)
        p=replace(v,o=moved,mm=mm,depth=focus,stop=stop)
        if f in (445,458,467,474,482,491,499,505,513,519,524,530,535,540):
            print('Near',f,*(round(x,4) for x in (v.mm,p.mm,v.depth,depth,focus,gap,*p.screen(mid))),flush=True)
        key(cam,'location',f,p.o);key(cam.data,'lens',f,p.mm)
        key(cam.data.dof,'focus_distance',f,p.depth)
        key(cam.data.dof,'aperture_fstop',f,p.stop)
    interior_lighting(s,visitor,head)
    reflection(s,head,eyes)
    s['Opposite visor']='445 - 540'
    s.frame_set(1002)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',required=True)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    dest=(ROOT/args.write).resolve()
    if dest.parent!=ROOT or dest.suffix!='.blend' or dest.exists():raise FileExistsError(dest)
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Nocturne_Online.blend'),use_scripts=False,load_ui=False)
    in_the_glass(bpy.context.scene)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    print('SAVED',dest.name,dest.stat().st_size,flush=True)
