"""Final, independent orbicularis closure for the near eye of the observer."""
from edit import *
def close(S):
    mount=get('Helmet',get('Hunter · lead').children_recursive)
    face=get('Pilot   ·   periorbital study',mount.children)
    for e in face.children_recursive:
        if e.type not in ('MESH','CURVE') or e.hide_render and not e.animation_data:continue
        if not e.name.startswith(('Performance  /  epidermis','Acting  /  tapered lashes','Acting  /  wet margin')):continue
        if not e.data.shape_keys:continue
        blocks=e.data.shape_keys.key_blocks
        blink=blocks.get('Lids · compression') or blocks.get('Closing')
        if blink is None or 'Tarsal closure' in blocks:continue
        targets=e.shape_key_add(name='Tarsal closure',from_mix=False)
        # The existing expression and lid shear stay untouched. Only the outer
        # corner, where the cornea curves away, needs additional travel.
        for j,(k,b,q) in enumerate(zip(blocks[0].data,blink.data,targets.data)):
            pos=k.co.xyz
            x,y,z=abs(pos.x),pos.y,pos.z
            if not (.055<x<.094 and -.011<z<.027):continue
            eff=math.exp(-((x-.0762)/.00678)**2)
            if e.type=='MESH':
                eff*=ease((z+.0063)/.004)*ease((.019-z)/.014)*ease((y-.009)/.0069)
            q.co.z=k.co.z-.00997*eff
            q.co.y=k.co.y+.00183*eff
        keys(targets,'value',[(1,.0),(247,.0),(248,.165),(249,.671),(250,1.),(251,.746),(252,.31),(253,.067),(254,.0),(550,.0),
                       (551,.177),(553,.763),(554,.613),(556,.0)])

