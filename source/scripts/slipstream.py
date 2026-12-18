"""NOCTURNE   /   The remaining arc.

Fictional VFX rig. Shed three-dimensional, backlit wisps from the moving
wing tips. Evaluate previous positions in the scene, with an independent
advecting noise field. Every pose is stored in the file as editable geometry.
The optical bench used in the reverse shot is optional.
"""
from pathlib import Path
import sys,argparse
P=argparse.ArgumentParser()
P.add_argument('--root',type=Path,required=True)
P.add_argument('--source',default='Nocturne_Cinema.blend')
P.add_argument('--write',required=True)
P.add_argument('--vapour',type=float,default=.865)
P.add_argument('--tip',type=float,default=1.126)
P.add_argument('--mist',type=float,default=.419)
P.add_argument('--span',type=float,default=1.362)
opt=P.parse_args(sys.argv[sys.argv.index('--')+1:])
root=opt.root.resolve()
src=(root/opt.source).resolve()
dst=(root/opt.write).resolve()
if src.parent!=root or not src.is_file() or dst.parent!=root or dst.suffix!='.blend' or dst.exists():
    raise FileExistsError(dst)
sys.path.insert(0,str(root/'source'/'scripts'))
from edit import *
from lead import vtx
from finish import mapped,op,connect,calc
from atmos import no_reflect
from raccord import capture
PREFIX='Halation   /   '

def tint(t,o,opacity,h,bright):
    sky=node(t,'ShaderNodeEmission',-120,-300,Color=col('c8def7'))
    keys(sky.inputs['Color'],'default_value',[(f,col(rgb)) for f,rgb in (
        [(883,'ccdffa'),(909,'deebff'),(927,'ffebce'),(940,'fff1dc'),(958,'fce9cf'),(977,'e4eeff'),(1004,'fff1df'),(1037,'e1eeff')]
        if h>0 else [(883,'d6e5ff'),(917,'c9e1ff'),(939,'e7f2ff'),(974,'d4e7ff'),(1002,'e4edff'),(1026,'ffdcc4'),(1043,'ffefd9')])])
    keys(sky.inputs['Strength'],'default_value',[(f,g*bright) for f,g in
        [(884,.713),(907,.818),(919,.941),(929,1.58 if h>0 else .931),(945,1.086),(959,1.318),
         (983,.894),(996,1.032),(1005,.911),(1027,.939),(1037,1.06),(1049,.978)]])
    clear=node(t,'ShaderNodeBsdfTransparent',-120,-159)
    q=node(t,'ShaderNodeMixShader',206,76)
    connect(t,opacity,q,0);plug(t,clear,0,q,1);plug(t,sky,0,q,2);plug(t,q,0,o,0)

def vapor(name,h,density,wind,shade,variation,light):
    mat,t,o=newmat(PREFIX+name)
    if hasattr(mat.cycles,'emission_sampling'):mat.cycles.emission_sampling='NONE'
    n=node(t,'ShaderNodeTexCoord',-2569,296)
    scale=(3.06,.718,2.536) if not wind else (2.732,.356,3.017)
    axis=mapped(t,n.outputs['Object'],scale,(0.,.0,.0),-2254,291)
    # Scene space turns over independently of the aircraft.
    def position(f):
        w=f-955.
        return (.0088*w+h*.88, (.157 if not wind else .201)*w, .0086*w+1.393)
    keys(axis.node.inputs['Location'],'default_value',[(f,position(f))for f in (875,920,963,1002,1063)])
    n1=node(t,'ShaderNodeTexNoise',-1926,521,Scale=1.197,Detail=5.47,Roughness=.592,Distortion=.896)
    n2=node(t,'ShaderNodeTexNoise',-1926,-13,Scale=4.014,Detail=4.815,Roughness=.511,Distortion=.657)
    connect(t,axis,n1,0);connect(t,axis,n2,0)
    f=op(t,calc(t,n1.outputs[0],.67,.0,-1631,497),calc(t,n2.outputs[0],.33,.0,-1631,-42),'ADD',-1372,432)
    vr=node(t,'ShaderNodeMapRange',-1148,499,From_Min=.342,From_Max=.637,To_Min=variation,To_Max=1.)
    vr.interpolation_type='SMOOTHERSTEP'
    connect(t,f,vr,0)
    weight=node(t,'ShaderNodeAttribute',-1128,70);weight.attribute_name='Feather'
    gate=op(t,vr.outputs[0],weight.outputs['Fac'],'MULTIPLY',-851,395)
    if shade:
        v=node(t,'ShaderNodeLayerWeight',-1225,-381,Blend=.5)
        angle=calc(t,v.outputs['Facing'],-.948,1.,-869,-312)
        gate=op(t,gate,angle,'MULTIPLY',-649,372)
    energy=node(t,'ShaderNodeValue',-660,32)
    keys(energy.outputs[0],'default_value',density)
    tau0=op(t,gate,energy.outputs[0],'MULTIPLY',-390,283)
    tint(t,o,tau0,h,light)
    return mat

def shade(mesh,v):
    data=mesh.data.attributes.new('Feather','FLOAT','POINT')
    assert len(mesh.data.vertices)==len(v)
    data.data.foreach_set('value',np.asarray(v,dtype=np.float32))
    mesh.visible_volume_scatter=False
    no_reflect(mesh);vis2(mesh,888,1056)

def velocity(profile,amount):
    return [(f,v*amount) for f,v in profile]

def packets(scene,body,h):
    # History of the actual banking model, in the moving shot coordinate system.
    # These are art-directed wisps. The two sides drift differently in crosslight.
    trail=[]
    for f in range(824,1057):
        scene.frame_set(f)
        mat=body.matrix_world.copy()
        p=mat@V(vtx(h*7.931,.924,1.,.006))
        offset=mat.to_3x3()@V((h,0,0))
        normal=mat.to_3x3()@V((0,0,1))
        trail.append(np.array([tuple(p),tuple(offset),tuple(normal)],dtype='f8'))
    return np.array(trail)

def eddies(history,h,frames):
    # Continuous core, soft surrounding tube, two torn strands far enough
    # apart in depth for the near wing to occlude portions during the pass.
    beams=[
        (0,.0,1.,.023,.063,.0,.0,9,87,44.),
        (1,.23,.302,.077,.40,.014,.011,9,74,46.),
        (2,.82,.433,.017,.064,.056,.217,7,74,34.),
        (3,3.98,.371,.024,.091,.217,.248,7,72,29.)]
    faces=[];shapes=[];groups=[]
    for mode,phase,density,initial,spread,drift,br,steps,sections,duration in beams:
        offset=len(groups)
        U=np.linspace(.0,1.,sections)[None,:,None]
        age=U**1.22*duration
        t=np.array(frames)[:,None,None]-age
        idx=np.clip(t-824,0,len(history)-1.00001)
        id0=np.int32(np.floor(idx));fac=idx-id0
        data=history[id0[:,:,0]]*(1.-fac[:,:,:,None])+history[id0[:,:,0]+1]*fac[:,:,:,None]
        position,side,up=(data[:,:,i,:] for i in range(3))
        trans=age*1.
        motion=np.concatenate((.0166*trans,-.329*trans,-.0013*trans**1.488),axis=-1)
        freq=(t-901.)*.131+U**1.172*11.43+h*.821
        base=U**1.214*(.217*np.sin(freq)+.117*np.sin(freq*1.723+.6))+.127*U
        wave=U**1.316*(.23*np.cos(freq*1.36)-.096*np.cos(freq*3.09))
        fall=1.-np.exp(-age*.23)
        theta=freq*.219+phase*1.27+U*(2.25+.47*mode)+.173*np.sin(1.81*freq+phase)
        spiral=(drift+br*U**1.12)*(.24+.86*fall)
        # Slight turn, not a perfect corkscrew.
        center=position+motion+side*(base+spiral*np.cos(theta)-drift*(1.-fall)*1.46)+up*(wave+spiral*np.sin(theta))
        # Orthogonal frame transported along the cinematic curve.
        def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-7)
        direction=unit(np.gradient(center,axis=1))
        top=unit(np.cross(direction,side))*h
        ortho=unit(np.cross(top,direction))*h
        v=np.linspace(.0,2.*pi,steps,endpoint=False)[None,None,:]
        phi=v+theta*.221
        loose=(1.+(.031+.176*U)*np.cos(3.*v+freq*1.74+phase)+.117*np.sin(5.4*v+freq*2.263)*U)
        size=(initial+spread*U**1.174)*opt.span*loose*(.556+.444*fall)
        vert=(center[:,:,None,:]+
              (size*np.cos(phi))[:,:,:,None]*ortho[:,:,None,:]+
              (size*np.sin(phi)*(.837+.135*np.cos(.53*freq)))[:,:,:,None]*top[:,:,None,:])
        shapes.append(vert.reshape(len(frames),sections*steps,3))
        for j,w in enumerate(U[0,:,0]):
            weight=density*ease((w+.019)/.098)*(1.-ease((w-.187)/.813))**1.03*(1.-.074*sin(w*13.4+phase))
            for k in range(steps):
                groups.append(weight)
                if j+1<sections:
                    a=offset+j*steps+k
                    b=offset+j*steps+(k+1)%steps
                    faces.append((a,b,b+steps,a+steps))
    return np.concatenate(shapes,axis=1).astype('f'),faces,groups

def sculpt(S,body,h):
    profile=[(887,0.),(888,.0),(895,.206),(905,.656),(915,.836),(921,.729),(932,.944),
             (945,1.),(958,.853),(967,.938),(977,.737),(994,.792),(1003,.611),(1013,.568),(1023,.324),
             (1034,.27),(1040,.217),(1046,.135),(1050,.087),(1056,.0)]
    name=('port' if h<0 else 'starboard')
    m=vapor('spiralling ice, '+name,h,velocity(profile,.236*opt.tip),False,True,.254,1.237)
    track=packets(S,body,h)
    frames=tuple(range(886,1057,2))
    verts,faces,vals=eddies(track,h,frames)
    mesh=geo(PREFIX+'braided wake, '+name,verts[0].tolist(),faces,m)
    shade(mesh,vals)
    k=mesh.shape_key_add(name='Basis',from_mix=False)
    b=mesh.data.shape_keys;b.use_relative=False
    k.interpolation='KEY_CARDINAL'
    times=[k.frame]
    for f,row in zip(frames[1:],verts[1:]):
        k=mesh.shape_key_add(name='Wake %04d'%f,from_mix=False)
        k.interpolation='KEY_CARDINAL'
        k.data.foreach_set('co',row.ravel())
        times.append(k.frame)
    # Blender stores absolute shape times as float32 and accumulates
    # fractional units. Key to the actual time reported by every block.
    assert len(times)==len(frames) and len(b.key_blocks)==len(frames) and min(np.diff(times))>0
    keys(b,'eval_time',list(zip(frames,times)))
    path=next(fc for fc in curves(b) if fc.data_path=='eval_time')
    for k in path.keyframe_points:k.interpolation='LINEAR'
    path.update()
    assert all(abs(path.evaluate(f)-u)<1.e-6 for f,u in zip(frames,times))
    print(name,verts.shape,len(faces),'samples',times[-1],flush=True)

def shawl(body,h,layer):
    # Soft volumes already exist in the set. These very thin translucent
    # surfaces describe where torn banks peel off the rolling wing.
    fade=[(886,.0),(888,.0),(895,.147),(902,.463),(910,.693),(916,.426),(924,.478),
          (930,.917),(937,.854),(942,1.),(946,.951),(953,.677),(960,.487),(970,.285),
          (983,.157),(990,.231),(997,.312),(1006,.167),(1017,.105),(1023,.207),
          (1028,.322),(1034,.164),(1039,.06),(1044,.0),(1056,.0)]
    name='silver lining, %d'%layer
    opac=opt.vapour*[.183,.113,.093][layer]
    m=vapor(name,h,velocity(fade,opac),True,False,.0,1.05)
    rows=[];weights=[]
    for u in np.linspace(0.,1.,80):
        x=1.076+u*6.87
        row=[]
        for w in np.linspace(.0,1.,63):
            c=u*.704+.467*w+layer*.232
            leaf=sin(w*pi)**1.32*sin(u*pi)**.825
            shift=.029*sin(7.1*u+3.1*w+layer)+.056*u
            along=.059+.968*w+shift+.176*layer*w
            guard=min(1.,along)
            a=V(vtx(h*x,guard,1.,.015+.024*layer))
            a.z+=leaf*(.117+.103*sin(17.*c)+.129*layer+.066*cos(15.61*w+13.7*u+layer))
            a.y-=(along-guard)*(3.2+.561*x)
            a.x+=h*(along-guard)*(.84*sin(15*u+layer)-.139*w)
            a.z+=(along-guard)*(.77+.481*sin(18.8*u+layer+3.16*w))
            row.append(a)
            weights.append(leaf*(.314+.866*u)*(.73+.231*cos(17.*c)))
        rows.append(row)
    veil=grid(PREFIX+'vapor peeling from rim',rows,m,body,rev=h<0)
    shade(veil,weights)

def condensed(body,h,dose):
    """Volumetric light caught by moisture above the exposed wing.

    The ellipsoid falls off inside the mesh on every side. Phase offsets
    distinguish the near and far wing. No transparent image planes are used.
    """
    name=PREFIX+('near' if h<0 else 'far')+' suspended ice'
    m,t,o=newmat(name)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    if hasattr(m.cycles,'volume_step_rate'):m.cycles.volume_step_rate=.846
    co=node(t,'ShaderNodeTexCoord',-2660,176)
    # Geometry is centered at (4.48*h, -4.555, .481) in the body rig.
    xyz=node(t,'ShaderNodeSeparateXYZ',-2412,440)
    plug(t,co,'Object',xyz,'Vector')
    # Fold the volume away from the wing root. Air pulls out along Y.
    x=calc(t,xyz.outputs[0],h,.0,-2174,719)
    u=calc(t,x,1./3.967,.0,-1923,831)
    dy=op(t,xyz.outputs[1],calc(t,x,.131,.051,-1936,579),'ADD',-1708,612)
    r=calc(t,x,-.348,3.924,-1696,386)
    y=op(t,dy,r,'DIVIDE',-1451,552)
    normal=op(t,xyz.outputs[2],calc(t,x,.078,.002,-1947,263),'ADD',-1679,142)
    z=op(t,normal,calc(t,x,-.0364,.397,-1701,-51),'DIVIDE',-1423,203)
    sphere=node(t,'ShaderNodeCombineXYZ',-1192,636)
    for k,w in enumerate([u,y,z]):connect(t,w,sphere,k)
    length=node(t,'ShaderNodeVectorMath',-970,621);length.operation='LENGTH'
    plug(t,sphere,'Vector',length,0)
    # Turbulence: eddies lean aft as a ridge of cold vapour passes.
    field=mapped(t,co.outputs['Object'],(2.179,.1742,2.883),(0.,0.,0.),-2370,-187)
    pos=field.node.inputs['Location']
    keys(pos,'default_value',[(f,(h*(.67-.0091*(f-940.)),.0588*(f-900.),-.0076*(f-922.)+.21*h))
                               for f in [877,927,981,1023,1066]])
    f1=node(t,'ShaderNodeTexNoise',-2136,-212,Scale=1.47,Detail=4.18,Roughness=.564,Distortion=.691)
    f2=node(t,'ShaderNodeTexNoise',-2136,-672,Scale=4.614,Detail=3.02,Roughness=.608,Distortion=.489)
    connect(t,field,f1,0);connect(t,field,f2,0)
    wisps=op(t,calc(t,f1.outputs[0],.758,.0,-1749,-427),calc(t,f2.outputs[0],.242,.0,-1751,-781),'ADD',-1483,-402)
    falloff=op(t,length.outputs['Value'],calc(t,wisps,-.751,.3755,-1168,-218),'ADD',-730,504)
    rim=node(t,'ShaderNodeMapRange',-517,497,From_Min=.078,From_Max=.968,To_Min=1.,To_Max=.0)
    rim.interpolation_type='SMOOTHERSTEP'
    connect(t,falloff,rim,0)
    turbulence=node(t,'ShaderNodeMapRange',-536,48,From_Min=.373,From_Max=.617,To_Min=.0,To_Max=.968)
    turbulence.interpolation_type='SMOOTHERSTEP'
    connect(t,wisps,turbulence,0)
    sample=op(t,rim.outputs[0],turbulence.outputs[0],'MULTIPLY',-226,368)
    peak=node(t,'ShaderNodeValue',-226,-63)
    peak.name='Condensation'
    profile=[(885,.0),(888,.0),(893,.284),(899,.723),(906,.772),(914,.45),(920,.695),
             (929,1.05),(935,.91),(941,1.09),(946,.826),(952,.71),(958,.28),(966,.119),
             (978,.03),(990,.0),(1002,.022),(1014,.0),(1021,.032),(1028,.129),
             (1033,.176),(1038,.131),(1044,.0),(1056,.0)]
    # The higher wing comes out of the bank first. A brief patch of mist
    # passes over the other wing four frames later and evaporates quickly.
    pulse=[(887,.0),(891,.23),(903,.83),(911,.449),(920,.731),(926,.36),
           (931,.21),(936,.81),(942,.491),(948,.792),(954,.359),(962,.081),
           (971,.013),(980,0.),(1012,0.),(1025,.06),(1034,.106),(1042,0.),(1056,0.)]
    keys(peak.outputs[0],'default_value',[(f,dose*g*(.846 if h<0 else 1.026))for f,g in (pulse if h>0 else profile)])
    rho=op(t,sample,peak.outputs[0],'MULTIPLY',44,204)
    # Thin, strongly forward-lit volume. Light from the sky and a warmer
    # radiance near the low sun share the same animated density.
    absorb=node(t,'ShaderNodeVolumeAbsorption',543,479,Color=col('03080c'))
    scatter=node(t,'ShaderNodeVolumeScatter',543,227,Color=col('dcebff'),Anisotropy=.43)
    source=node(t,'ShaderNodeEmission',540,-94,Color=col('e6efff'))
    connect(t,calc(t,rho,.607,0.,282,480),absorb,'Density')
    connect(t,calc(t,rho,.393,0.,271,178),scatter,'Density')
    value=node(t,'ShaderNodeValue',53,-188)
    value.name='Cloud luminance'
    keys(value.outputs[0],'default_value',[(f,g)for f,g in [(887,.441),(902,.576),(915,.603),(926,.762 if h>0 else .539),
        (939,.763 if h>0 else .46),(957,.701),(968,.77 if h>0 else .526),(984,.683),(1002,.813),(1028,.813),(1042,.786)]])
    keys(source.inputs[0],'default_value',[(f,col(w)) for f,w in [(888,'e0ebff'),(903,'e6effe'),(922,'ffecd8' if h>0 else 'daeaff'),
        (942,'f5f6ff'),(968,'ffe0cb' if h>0 else 'd6e6ff'),(999,'f5ece8'),(1029,'ffe6cd'),(1043,'f7f3ef')]])
    connect(t,op(t,rho,value.outputs[0],'MULTIPLY',270,-222),source,'Strength')
    dry=node(t,'ShaderNodeAddShader',852,422);wet=node(t,'ShaderNodeAddShader',1120,319)
    plug(t,absorb,0,dry,0);plug(t,scatter,0,dry,1);plug(t,dry,0,wet,0);plug(t,source,0,wet,1)
    plug(t,wet,0,o,'Volume');o.location=(1348,401)
    fog=box(name,(4.48*h,-4.555,.481),(8.437,12.143,2.15),m,body)
    fog.visible_glossy=False;fog.visible_diffuse=False;fog.visible_shadow=False
    fog.display_type='WIRE'
    vis2(fog,888,1044)
    return fog

def install(S):
    assert 'Halation' not in S
    active('47   WEATHER    |    The turning wake')
    body=get('Airframe',get('VESPER').children)
    old=[o for o in group('Wake') if o.type=='CURVE']
    assert len(old)==6
    for o in old:
        # Fade the old stream into the new one across twelve frames.
        t=o.active_material.node_tree
        q=next(n for n in t.nodes if n.type=='MIX_SHADER')
        fr=node(t,'ShaderNodeValue',-319,426)
        keys(fr.outputs[0],'default_value',[(887,1.),(889,1.),(896,.559),(901,.0),(1056,.0)])
        masked=op(t,fr.outputs[0],q.inputs[0].links[0].from_socket,'MULTIPLY',-112,509)
        connect(t,masked,q,0)
        for path in ('hide_render','hide_viewport'):
            key(o,path,902,True)
    for h in (-1.,1.):
        sculpt(S,body,h)
        for layer in range(3):shawl(body,h,layer)
        if opt.mist>0.:condensed(body,h,opt.mist)
    S['Halation']='888–1056   /   wingtip ice, illuminated mist and turbulent ribbons'
    S.frame_set(1002)

bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
install(bpy.context.scene)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
assert dst.stat().st_size>1e7
print('SAVED',dst.name,dst.stat().st_size,flush=True)
