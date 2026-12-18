"""Nocturne / V5. Background Blender project builder and image renderer.
Blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python run.py -- --frames 18,57,87,136
"""
import bpy, sys, time, os, argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
W=HERE.parent
D=W.parent
sys.path.insert(0,str(HERE))
parser=argparse.ArgumentParser()
parser.add_argument('--frames',default='')
parser.add_argument('--name',default='pilot')
parser.add_argument('--mode',default='draft',choices=['probe','draft','test','final','reopen','animate','inspect','cinema'])
parser.add_argument('--cpu',type=int,default=0)
parser.add_argument('--samples',default=0,type=int)
parser.add_argument('--width',default=0,type=int)
parser.add_argument('--rate',default=0,type=float)
parser.add_argument('--crop',default='')
parser.add_argument('--no-denoise',action='store_true')
parser.add_argument('--save',action='store_true')
parser.add_argument('--open',type=Path)
parser.add_argument('--audit',action='store_true')
parser.add_argument('--shutter',type=float,default=None)
parser.add_argument('--threshold',type=float,default=0.)
parser.add_argument('--minimum',type=int,default=0)
parser.add_argument('--dest',type=Path)
parser.add_argument('--no-blur',action='store_true')
parser.add_argument('--preserve',action='store_true')
parser.add_argument('--volume-bounces',type=int,default=-1)
parser.add_argument('--fx',default='all')
parser.add_argument('--look',default='AgX - Medium High Contrast')
parser.add_argument('--exposure',default=0,type=float)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
(W/'log').mkdir(exist_ok=True)
(W/'lookdev').mkdir(exist_ok=True)
(W/'assets').mkdir(exist_ok=True)
start=time.time()
def info(*words):
    msg='%7.2f '%(time.time()-start)+' '.join(str(x) for x in words)
    print(msg,flush=True)
    with (W/'log'/(args.name+'.log')).open('a',encoding='utf-8') as log: log.write(msg+'\n')
def init():
    if args.cpu:
        if os.name=='nt':
            import ctypes
            api=ctypes.windll.kernel32
            api.GetCurrentProcess.restype=ctypes.c_void_p
            api.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
            if not api.SetPriorityClass(api.GetCurrentProcess(),0x4000):
                info('Could not set background CPU priority')
        info(bpy.app.version_string,'CPU',args.cpu)
        return
    (W/'optix').mkdir(exist_ok=True)
    os.environ.setdefault('OPTIX_CACHE_PATH',str(W/'optix'))
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX'
    p.refresh_devices()
    for dev in p.devices: dev.use=(dev.type=='OPTIX')
    vend=[(x.type,x.name) for x in p.devices if x.use]
    if not vend: raise RuntimeError('No OptiX GPU')
    info(bpy.app.version_string,vend)
def volume():
    import openvdb as vdb
    import numpy as np
    for k in range(2):
        f=W/'assets'/('thunder_%d.vdb'%k)
        if not f.exists():
            vol=np.load(str(W/'cache'/('thunder_%d.npy'%k)))
            grid=vdb.FloatGrid()
            grid.name='density'
            grid.copyFromArray(vol)
            grid.gridClass=vdb.GridClass.FOG_VOLUME
            grid.transform=vdb.createLinearTransform(voxelSize=2/vol.shape[0])
            xf=grid.transform
            xf.postTranslate(tuple(-s/vol.shape[0] for s in vol.shape))
            grid.transform=xf
            if hasattr(grid,'saveFloatAsHalf'): grid.saveFloatAsHalf=True
            vdb.write(str(f),grids=[grid])
            info(f,grid.activeVoxelCount(),f.stat().st_size)
def inspect():
    S=bpy.context.scene
    info('cycles', [k for k in S.cycles.bl_rna.properties.keys() if 'volume' in k or 'denois' in k or 'bounces' in k or 'filter' in k])
    info('compositor', [k for k in S.bl_rna.properties.keys() if 'composit' in k or 'node' in k])
    info('looks', [e.name for e in S.view_settings.bl_rna.properties['look'].enum_items])
    mat=bpy.data.materials.new('probe'); mat.use_nodes=True
    for k in ['ShaderNodeBsdfPrincipled','ShaderNodeTexNoise','ShaderNodeVolumePrincipled','ShaderNodeBsdfAnisotropic']:
        n=mat.node_tree.nodes.new(k)
        info(k,[x.name for x in n.inputs])
    g=bpy.data.node_groups.new('probe','CompositorNodeTree')
    for n in ['CompositorNodeGlare','CompositorNodeLensdist','CompositorNodeRLayers','CompositorNodeColorBalance']:
        q=g.nodes.new(n);info(n,[x.name for x in q.inputs],[x.name for x in q.outputs][:20])
    S.render.engine='CYCLES'
    S.cycles.device='GPU'
    S.cycles.samples=3
    S.render.resolution_x=400; S.render.resolution_y=180; S.render.resolution_percentage=100
    S.render.filepath=str(W/'lookdev'/'optix.png')
    bpy.ops.render.render(write_still=True)
    info('OptiX test render done')
def main():
    init()
    if args.mode=='inspect' and args.fx=='costume':
        from costume import review
        review(args,info)
        return
    if args.mode=='inspect' and args.fx=='janga':
        from bake_banks import cook
        cook(W,info)
        return
    if args.mode=='inspect':
        raise ValueError('Select --fx costume or --fx janga for inspection')
    if args.mode=='probe':
        volume()
        inspect()
        return
    import build
    build.execute(args,info)
main()

