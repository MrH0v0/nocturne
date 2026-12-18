"""Bespoke scalar fields for the shader. No pixels from references or rendered images.
Channels R reflectance, G microroughness, B relief. Units are coordinates on an artist's mesh.
"""
from pathlib import Path
import cv2 as cv
import math,random
import numpy as np
root=Path(__file__).resolve().parents[1]
rs=random.Random(726949)
def craftmap():
    N=4096
    # symmetric fan / centreline. Detail is denser along the span.
    field=np.full((N,N,3),128,np.uint8)
    def P(pt):
        x,y=pt
        return round((x+.07)/8.2*N),round((8.-y)/16.0*N)
    def wire(pts,w,colour,loop=False):
        cv.polylines(field,[np.array([P(pt) for pt in pts],np.int32)],loop,colour,w,cv.LINE_AA)
    def patch(pts,colour):
        cv.fillPoly(field,[np.array([P(pt) for pt in pts],np.int32)],colour,cv.LINE_AA)
    def bead(x,y,dim,colour):
        cv.ellipse(field,P((x,y)),(max(1,int(2*dim)),max(1,int(dim))),0.,0,360,colour,-1,cv.LINE_AA)
    def studs(a,b,gap=.049,sz=.94):
        n=round(math.dist(a,b)/gap)
        for i in range(1,n):
            x=a[0]+(b[0]-a[0])*i/n;y=a[1]+(b[1]-a[1])*i/n
            bead(x,y,sz+.57,(109,134,116));bead(x,y,sz,(156,91,111+rs.randint(-3,3)))
    def cut(pts,strength=.94,loop=False,edge=True):
        dark=max(42,round(129-71*strength))
        if edge:wire(pts,7,(124,105,125),loop)
        wire(pts,4,(143,123,142),loop)
        wire(pts,2,(84,159,82),loop)
        wire(pts,1,(64,162,dark),loop)
    def panel(pts,bias=0,gloss=None,finish=True):
        tint=rs.randint(116,142)+bias
        patch(pts,(rs.randint(123,134),rs.randint(93,167) if gloss is None else gloss,tint))
        if finish:cut(pts,.83,True)
    def port(x,y,w,h,k=.02,deep=False):
        w/=2;h/=2;k=min(k,w*.73,h*.73)
        out=[(x-w+k,y-h),(x-w,y-h+k),(x-w,y+h-k),(x-w+k,y+h),(x+w-k,y+h),(x+w,y+h-k),(x+w,y-h+k),(x+w-k,y-h)]
        panel(out,-23 if deep else 0,145 if deep else None)
        if w>.13:
            for i in [-1,1]:
                for j in [-1,1]:bead(x+i*(w-.026),y+j*(h-.021),1.41,(100,118,96))
    # broad faceted transitions at the chine and the leading rims
    panel([(-.02,8.),(.95,6.),(.676,5.889),(0,5.996),(-.02,5.996)],-12,152)
    seg=lambda x:7.72-1.958*min(2.78,x)-1.189*max(0.,x-2.78)
    trail=lambda x:-6.928+.38*max(0,x-1.42)
    for u in [.039,.159,.237]:
        path=[(0,seg(0)-u*1.4),(2.727,seg(2.727)-u*1.4),(2.85,seg(2.85)-u),(7.985,seg(7.985)-u)]
        cut(path,.54)
    for a,b in [(.984,1.709),(1.717,2.39),(2.4,2.74),(2.875,3.916),(3.93,5.196),(5.212,6.236),(6.25,7.178),(7.199,7.77)]:
        w=1.43 if a<2.8 else 1.
        path=[(a,seg(a)-.244*w),(b,seg(b)-.244*w),(b-.051,seg(b)-.319*w),(a+.04,seg(a)-.319*w)]
        panel(path,-12,rs.randint(77,133))
        studs((a+.036,seg(a+.036)-.361*w),(b-.053,seg(b-.053)-.361*w),.054)
    for q in [ [(0,5.743),(.229,5.743),(.537,5.493),(.771,4.972),(.912,4.85),(.912,4.519),(1.072,4.32),(1.084,2.853),(.927,2.551),(.574,2.109),(.374,2.06),(0,2.06)],
             [(0,1.937),(.547,1.937),(.768,1.799),(.769,.846),(.69,.768),(0,.768)],
             [(.828,1.65),(.918,1.74),(1.193,1.76),(1.276,1.66),(1.28,.24),(1.17,.05),(.956,-.064),(.806,.101)],
             [(.048,.676),(.634,.676),(.73,.461),(.729,-.06),(.661,-.306),(.046,-.284)],
             [(.05,-.391),(.665,-.398),(.748,-.748),(.696,-2.31),(.492,-2.67),(.049,-2.67)],
             [(.855,-.57),(1.067,-.232),(1.347,-.436),(1.41,-1.995),(1.32,-2.171),(1.,-2.211),(.853,-2.11)]]:
        panel(q)
    for a,b in [(1.45,1.901),(1.951,2.67),(2.718,3.55),(3.61,4.768),(4.806,5.877),(5.903,6.86),(6.906,7.67)]:
        tip=seg(a)-.44 if a>2.78 else seg(a)-.64
        mid=seg(b)-.475
        base=trail(a)+1.077
        if mid<base+.073:continue
        y0=base+.432*(mid-base)
        x=(a+b)*.5
        panel([(a+.046,tip),(b,mid),(b,y0+.12),(b-.104,y0),(x,y0),(a+.009,y0+.183),(a,tip-.18)])
        panel([(a+.03,y0+.089),(x,y0-.077),(b-.119,y0-.068),(b,y0-.18),(b,trail(b)+1.036),(a+.08,base),(a+.008,base+.12)])
        if b-a>.61:
            studs((a+.086,tip-.21),(a+.086,y0+.28),.067)
            cut([(a+.146,tip-.159),(a+.224,tip-.367),(a+.225,y0+.334),(a+.158,y0+.18)],.43,edge=False)
        if mid>y0+.26:port(b-.18,mid-.261,.14,.226,.026)
        for t in [base-.087,base-.167]:
            wire([(a+.1,t),(b-.09,t+(b-a-.19)*.38)],1,(112,137,94))
    for a,b in [(0.,.878),(.90,1.74),(1.777,2.88),(2.93,3.765),(3.82,4.739),(4.766,5.631),(5.678,6.46),(6.503,7.18),(7.217,7.88)]:
        k=min(.84,seg(b)-trail(b)-.395)
        if k<.1:continue
        poly=[(a,trail(a)+.129),(b,trail(b)+.129),(b,trail(b)+k-.051),(b-.09,trail(b-.09)+k),(a+.07,trail(a+.07)+k),(a,trail(a)+k-.086)]
        panel(poly,-7,127)
        for s in [.192,k-.081]: studs((a+.035,trail(a)+s),(b-.054,trail(b)+s),.074,1.25)
        for d in [.092,b-a-.126]:
            x=a+d
            port(x,trail(x)+k*.61,.073,.135,.009,True)
    for a,b in [(-2.59,-3.29),(-3.31,-4.2),(-4.24,-5.889)]:
        for x,w in [(-.027,.381),(.393,.421),(.877,.579)]:
            panel([(x,a),(x+w-.05,a),(x+w,a-.095),(x+w,b),(x+.04,b),(x,b+.061)],-15,130)
            studs((x+.046,a-.042),(x+.046,b+.081),.071,1.21)
    for x,y,w,h0 in [(.25,5.511,.247,.141),(.411,5.272,.19,.191),(.864,4.173,.158,.391),(.833,3.531,.21,.353),(.79,3.11,.142,.164),(1.173,2.209,.361,.17),(1.194,2.57,.167,.241),(.443,1.546,.39,.317),(.236,.213,.128,.27),(1.036,.52,.212,.28),(.359,-1.916,.34,.147),(.287,-2.97,.211,.253),(.999,-3.013,.191,.093),(1.762,-2.86,.26,.224),(2.256,-.664,.316,.284),(2.347,-3.485,.49,.592),(3.294,-2.388,.187,.126),(4.292,-2.133,.276,.194),(5.522,-3.587,.282,.235),(6.62,-3.37,.131,.097)]:
        port(x,y,w,h0,.041)
    for d in [(.1,.65,5.86),(.689,.734,4.812),(.613,.781,2.617),(1.2,1.4,2.146),(.069,.167,1.794),(2.1,2.42,-1.021),(2.46,2.705,-2.79),(3.38,3.62,-.223),(4.11,4.41,-3.06),(5.312,5.732,-2.883)]:
        x,x1,y=d
        for i in range(3):wire([(x,y-i*.021),(x+(x1-x)*rs.uniform(.48,1.),y-i*.021)],2,(130,75,194))
    # Hairline disturbances and dust scratches confined to the enamel.
    for i in range(9800):
        x=rs.uniform(0,7.98);y=rs.uniform(trail(x),seg(x));w=rs.uniform(.002,.016)
        wire([(x,y),(x+rs.uniform(-.009,.009),y-w*rs.uniform(1,8))],1,(rs.randint(109,158),rs.randint(83,184),rs.randint(99,156)))
    path=root/'assets'/'airframe_fields.png'
    ok,data=cv.imencode('.png',field,[cv.IMWRITE_PNG_COMPRESSION,7])
    if not ok: raise RuntimeError('atlas export')
    path.write_bytes(data.tobytes())
    print('relief, gloss, reflectance',path.stat().st_size)
if __name__=='__main__':craftmap()

