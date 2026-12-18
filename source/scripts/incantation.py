from edit import *
def setup(S,hunter,b,d,p,info):
    active('20   CAMERA    |    Long cut')
    # A cut to the reflection in the first pilot's visor. This remains below
    # the invader, watching the same ceiling of cloud.
    turn=cam([
        (540,(.563,1.626,1.786),(.012,.613,1.304),82,3.5,1.045),
        (559,(.391,1.529,1.866),(.015,.626,1.284),82,7.3,.931),
        (588,(.195,1.489,1.938),(.008,.639,1.277),88.,13.4,.877),
        (606,(.118,1.39,1.944),(.003,.622,1.27),93.,15.,.814)],
        'F   /   The reflection',hunter,7.1)
    # Track the organic face without breaking the upward line of sight.
    pos=(.054,1.597,1.033)
    views=[]
    for f,x,y,z,mm,roll in [(683,-.281,3.961,1.21,34.3,-5.),(707,-.177,4.238,1.391,42.8,1.),
                           (731,.138,4.78,1.251,48.3,6.),(745,.212,4.988,1.399,53.1,9.)]:
        S.frame_set(f)
        aim=p.matrix_world@V((x,y,z))
        views.append((f,pos,aim,mm,roll,(aim-V(pos)).length-.71))
    vow=cam(views,'H   /   The vow',None,4.6,(-.936,.353,0))
    return b,turn,b,vow,b

