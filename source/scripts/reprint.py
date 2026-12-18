"""Render or list a frame range from the locked takes or the edited main file."""
from pathlib import Path
from itertools import groupby
import argparse,json,sys,subprocess,os,shutil,hashlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
COUNT=1056
def validate(root):
    raw=(root/'SHA256SUMS').read_text(encoding='utf-8').splitlines()
    seen=set()
    for row in raw:
        code,rel=row.split('  ',1)
        name=(root/rel).resolve()
        if root not in name.parents or rel in seen:raise ValueError(rel)
        with name.open('rb') as stream:actual=hashlib.file_digest(stream,'sha256').hexdigest()
        if code!=actual:raise ValueError('Modified file: '+rel)
        seen.add(rel)
    required={'Nocturne.blend','Plate.blend','takes.json','source/scripts/director.py','source/scripts/reprint.py','sound/Nocturne_source.wav'}
    edit=json.loads((root/'takes.json').read_text(encoding='utf8')).get('edit_scene')
    if edit:
        required.update({edit,'Nocturne_Final.blend','sound/Last_blink.wav','source/scripts/raccord.py'})
        if edit in {'Nocturne_Online.blend','Nocturne_Reel.blend','Nocturne_Mirror.blend','Nocturne_Cinema.blend','Nocturne_Echo.blend','Nocturne_Reprise.blend'}:
            required.update({'Nocturne_Online.blend','source/scripts/matchcut.py','source/scripts/reliquary.py'})
        if edit in {'Nocturne_Reel.blend','Nocturne_Mirror.blend','Nocturne_Cinema.blend','Nocturne_Echo.blend','Nocturne_Reprise.blend'}:
            required.update({'Nocturne_Reel.blend','source/scripts/recognition.py'})
        if edit in {'Nocturne_Mirror.blend','Nocturne_Cinema.blend','Nocturne_Echo.blend','Nocturne_Reprise.blend'}:
            required.update({'Nocturne_Mirror.blend','source/scripts/limen.py','source/scripts/spill.py','source/scripts/roots_test.py','qa/brows.json'})
        if edit in {'Nocturne_Cinema.blend','Nocturne_Echo.blend','Nocturne_Reprise.blend'}:
            required.update({'Nocturne_Cinema.blend','source/scripts/moult.py','source/scripts/wing_test.py','qa/wings.json',
                             'Portraits.blend','qa/master.json','qa/main_scene.json','qa/palms.json','source/scripts/originals.py',
                             'source/scripts/flight_sound.py','sound/Nocturne.wav','sound/Nocturne_Reprise.wav','qa/mix.json','qa/timeline.json',
                             'Nocturne_Cut.blend','Nocturne_Reprise.mp4','source/scripts/cutting_room.py','source/scripts/check_timeline.py'})
        if edit=='Nocturne_Reprise.blend':
            required.update({'Nocturne_Echo.blend','source/scripts/parhelion.py','source/scripts/echoes.py',
                             'source/scripts/print_mix.py','qa/optics.json','qa/frame_log.csv','qa/edition.json',
                             'Nocturne_Reprise.edl','qa/theatre.json','source/scripts/theatre.py',
                             'sound/space/Nocturne_51.wav','sound/space/Nocturne_Headphones.wav'})
            plan=json.loads((root/'takes.json').read_text(encoding='utf8'))
            if plan['version']>=8:required.add('source/scripts/slipstream.py')
            required.update(r['scene'] for r in plan['ranges'])
    if not required<=seen:raise ValueError(required-seen)
    print('OK',len(seen),'files')
def select(spec):
    valid=set()
    for v in spec.split(','):
        pieces=v.strip().split('-')
        if not 1<=len(pieces)<=2:raise ValueError(spec)
        left,right=int(pieces[0]),int(pieces[-1])
        if not 1<=left<=right<=COUNT:raise ValueError('Frame '+v)
        valid.update(range(left,right+1))
    return sorted(valid)
def intervals(seq):
    for _,items in groupby(enumerate(seq),key=lambda i:i[1]-i[0]):
        values=[n for k,n in items]
        yield str(values[0]) if len(values)==1 else str(values[0])+'-'+str(values[-1])
def read_plan():
    plan=json.loads((ROOT/'takes.json').read_text(encoding='utf-8'))
    if plan['fps']!=24 or plan['total']!=COUNT:raise ValueError('Frame rate or duration mismatch')
    table={}
    for r in plan['ranges']:
        name=r['scene']
        if not name.endswith('.blend') or Path(name).name!=name or not (ROOT/name).is_file():raise ValueError(name)
        for j in range(r['first'],r['last']+1):
            if j in table:raise ValueError(j)
            table[j]=r
    if sorted(table)!=list(range(1,COUNT+1)):raise ValueError('Frame gap')
    edit_scene=plan.get('edit_scene','Nocturne.blend')
    if edit_scene not in {'Nocturne_Reprise.blend','Nocturne_Echo.blend','Nocturne_Cinema.blend','Nocturne_Mirror.blend','Nocturne_Reel.blend','Nocturne_Online.blend','Nocturne_Final.blend','Nocturne.blend'} or not (ROOT/edit_scene).is_file():raise ValueError(edit_scene)
    return table,edit_scene
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--blender',default=shutil.which('blender') or 'blender')
    p.add_argument('--out',type=Path)
    p.add_argument('--frames',default='1-1056')
    p.add_argument('--cpu',type=int,default=0)
    p.add_argument('--preview',action='store_true')
    p.add_argument('--edited',action='store_true',help='Render from the editable master, including for the exterior shot')
    p.add_argument('--execute',action='store_true',help='Run Blender. The default is to show the plan.')
    p.add_argument('--verify',action='store_true',help='Verify delivered files before editing.')
    p.add_argument('--resume',action='store_true',help='Keep existing valid files in this one render.')
    a=p.parse_args()
    if a.verify:
        validate(ROOT);return
    if a.cpu<0:raise ValueError('Thread count')
    sel=select(a.frames)
    tag=('edit' if a.edited else 'locked')+('_preview' if a.preview else '_full')
    base=(a.out.resolve() if a.out else ROOT/'renders')/tag
    shots,edit_scene=read_plan()
    grouped={}
    for frame in sel:
        job=shots[frame]
        scene=edit_scene if a.edited else job['scene']
        profile=[] if a.preview else ['--width','2880','--samples',str(job['samples']),'--threshold',str(job['threshold']),
                                    '--minimum',str(job['minimum']),'--rate',str(job['step']),'--volume-bounces',str(job['volume'])]
        if a.preview:profile=['--width','960','--samples','10']
        group=(scene,*profile)
        grouped.setdefault(group,[]).append(frame)
    if a.execute:
        existing=[i for i in sel if (base/('take_%04d.png'%i)).exists()]
        if existing and not a.resume:raise FileExistsError('Already printed: '+','.join(intervals(existing))+'  Choose an empty --out or --resume.')
    for (scene,*profile),numbers in grouped.items():
        spec=','.join(intervals(numbers))
        print(scene,spec,' '.join(profile),flush=True)
        if not a.execute:continue
        cmd=[a.blender,'--background','--factory-startup','--disable-autoexec','--python-exit-code','3','--python',str(HERE/'director.py'),'--',
             '--open',str(ROOT/scene),'--name','take','--frames',spec,'--dest',str(base),'--preset','proxy' if a.preview else 'print',*profile]
        if a.cpu:cmd+=['--cpu',str(a.cpu)]
        if a.resume:cmd.append('--resume')
        subprocess.run(cmd,check=True)
    if a.execute:
        missing=[i for i in sel if not (base/('take_%04d.png'%i)).is_file()]
        if missing:raise FileNotFoundError(missing)
        print('OK',len(sel),'frames written or resumed:',base)
    else:print('Plan for',len(sel),'frames. Add --execute to render.')
if __name__=='__main__':main()
