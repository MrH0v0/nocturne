"""Attach the new, sample-accurate stereo mix to a copy of the editable scene.
Run from Blender background mode. --source and --write must be separate,
top-level .blend files inside --root. No images are rendered in this step.
"""
import bpy,hashlib,sys,argparse
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--root',required=True,type=Path)
p.add_argument('--source',required=True)
p.add_argument('--write',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
root=a.root.resolve()
src=(root/a.source).resolve()
dst=(root/a.write).resolve()
wav=(root/'sound'/'Nocturne_Reprise.wav').resolve()
if src.parent!=root or dst.parent!=root or dst.suffix!='.blend' or src.suffix!='.blend':
    raise ValueError('Use two top-level scene names.')
if not src.is_file() or not wav.is_file():raise FileNotFoundError(str(src)+' or '+str(wav))
if dst.exists() or dst.is_symlink():raise FileExistsError(dst)
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
sc=bpy.context.scene
assert sc['Echo'].startswith('217') and sc.render.fps==24 and sc.frame_end==1056
assert 'New print' not in sc and sc['Print mix']=='Nocturne.wav'
seq=sc.sequence_editor
clips=list(seq.strips)
assert len(clips)==1 and clips[0].type=='SOUND' and not sc.render.use_sequencer
prior=clips[0].sound
seq.strips.remove(clips[0])
if prior.users==0:bpy.data.sounds.remove(prior)
clip=seq.strips.new_sound('NOCTURNE   /   Last return',str(wav),channel=1,frame_start=1)
clip.sound.pack()
clip.sound.filepath='//sound/'+wav.name
assert clip.duration==1056 and (clip.frame_final_start,clip.frame_final_end)==(1,1057)
assert clip.sound.packed_file.size==wav.stat().st_size
digest=hashlib.sha256(clip.sound.packed_file.data).hexdigest()
assert digest==hashlib.sha256(wav.read_bytes()).hexdigest()
sc['Print mix']=wav.name
sc['New print']='The last echo   /   44 s   +   48 kHz'
sc['Source variant']=src.name
sc['WAV SHA256']=digest
sc.name='NOCTURNE   /   Reprise'
sc.frame_set(1002)
sc.render.use_persistent_data=False
sc.render.use_sequencer=False
sc.render.filepath='//renders/Nocturne_Reprise_'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
assert dst.stat().st_size>1e8
print('SAVED',dst.name,dst.stat().st_size,digest,flush=True)
