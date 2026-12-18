from edit import *
def inspect(S,info,args):
    from bpy_extras.object_utils import world_to_camera_view as w
    if args.name.startswith('audit'):
        def describe(target,data_path,mini,maxi,index=0):
            fc=next((o for o in curves(target) if o.data_path==data_path and o.array_index==index),None)
            if fc:
                info(target.name,data_path,' '.join('%g=%g'%(round(q.co.x,1),round(q.co.y,3)) for q in fc.keyframe_points if mini<=q.co.x<=maxi))
        for target in [get('Wyvern   |   shoulder'),get('Hunter · lead | cervical'),get('Hunter · second | cervical')]:
            describe(target,'rotation_euler',70,310,1 if 'Wyvern' in target.name else 0)
        describe(get('Distant rumbles').data,'energy',85,215)
        describe(get('02B   Tête-à-tête').data,'lens',391,551)
        describe(get('02B   Tête-à-tête').data,'dof.focus_distance',451,541)
        describe(get('Pilot   ·   reflected lightning',get('Hunter · lead').children_recursive).data,'energy',215,613)
        describe(get('Shedding · windblown'),'location',0,266)
        describe(get('Leader   ·   019'),'hide_render',1,266)
        return
    if args.name.startswith('m3') or args.name.startswith('portal'):
        import lead
        first=get('VESPER')
        face=get('Pilot   ·   periorbital study',get('Witness').children_recursive)
        d=get('02B   Tête-à-tête')
        def pos(pt):return tuple(round(v,4) for v in pt)
        for f in [489,504,512,521,531,540]:
            S.frame_set(f)
            local=first.matrix_world.inverted()
            mid=local@face.matrix_world@V((0,.012,.005))
            cp=local@d.matrix_world.translation
            z=lead.zbody(0.,mid.y)+.017+.499*(1.-((mid.y-3.64)/1.847)**2)**1.445
            footprint=mid+(cp-mid)*((z-mid.z)/(cp.z-mid.z))
            view=(face.matrix_world.inverted()@d.matrix_world.translation).normalized()
            info('eye',f,'at',pos(mid),'glass',pos(footprint),'lens',round(d.data.lens,1),'look',pos(view),'eye NDC',pos(w(S,d,first.matrix_world@mid)))
        return
    for f in [1,32,55,84,85,111,156,204,217,260,298,301,393,421,489,514,539,541,576,605,640,675,685,721,744,745,810,849,853,885,930,978,1020,1056]:
        S.frame_set(f)
        cam=S.camera
        def uv(obj):
            return [round(x,3) for x in w(S,cam,obj.matrix_world.translation)]
        info(f,cam.name[:3],*[uv(get(t)) for t in ['Hunter · lead','Last wyvern','Witness','MIRAGE']])
    for x in ['Leader','Rain   ·','Shedding','Visor wrap','Pilot   ·   sightline','Hand ','Votive arm','01   Last mark']:
        v=group(x);o=v[0]
        info(x,len(v),o.name,o.parent.name if o.parent else 'world',o.active_material.name if o.active_material else '-',
            [(s.data_path,s.array_index,len(s.keyframe_points)) for s in curves(o)][:5])

