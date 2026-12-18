"""Offline turbulence fields, generated once. Physical grid scale set on import."""
from pathlib import Path
import numpy as np
from scipy import ndimage
import time
ROOT=Path(__file__).resolve().parents[1]
def tile(index, shape):
    rng=np.random.default_rng(4739021+index)
    x0,y0,z0=(np.linspace(-1,1,s, dtype='f') for s in shape)
    r=np.array(shape)
    def noi(n):
        r0=np.maximum(np.rint(r*n/max(r)).astype(int),3)
        tile=rng.standard_normal(r0, dtype=np.float32)
        return ndimage.zoom(tile,r/r0,order=1 if n>=100 else 3,prefilter=n<100)
    def warp():
        return .126*noi(6)+.064*noi(12)+.030*noi(25)+.017*noi(53)+.009*noi(106)
    x=x0[:,None,None]+warp()
    y=y0[None,:,None]+warp()
    z=z0[None,None,:]+warp()
    sdf=np.full(r,-2,dtype=np.float32)
    # Nested tower lobes then turbulent erosion and small wispy filaments.
    base=[(0,-.08,-.03,.55),(-.28,0,-.07,.43),(.28,.03,-.03,.43),(0,.12,.22,.37)]
    if index: base=[(-.32,-.07,0,.43),(.36,.09,-.12,.49),(-.04,0,-.17,.49),(-.19,.01,.27,.36),(.15,.12,.4,.28)]
    for px,py,pz,pr in base:
        for j in range(7):
            ax,ay,az,rad=px,py,pz,pr
            if j:
                vec=rng.normal(size=3); vec*=rng.uniform(.65,.94)*pr/np.linalg.norm(vec)
                ax+=vec[0];ay+=vec[1];az+=vec[2];rad*=rng.uniform(.34,.67)
            d=rad-np.sqrt((x-float(ax))**2+(y-float(ay))**2+(z-float(az))**2)
            np.maximum(sdf,d,out=sdf)
    t=np.abs(noi(13))*.055+np.abs(noi(28))*.027+np.abs(noi(62))*.018+np.abs(noi(132))*.009
    sc=np.maximum(np.maximum(np.abs(x0[:,None,None]),np.abs(y0[None,:,None])),np.abs(z0[None,None,:]))
    fall=np.clip((1-sc)*6.3,0,1)
    rho=np.clip((sdf+.157-t)*3.9,0,1)*fall
    rho=rho**1.8*np.clip(.81+.22*noi(8)+.09*noi(57),.08,1.1)
    rho[rho<.005]=0
    out=ROOT/'cache'/('thunder_%d.npy'%index)
    np.save(out,np.require(rho, dtype='f',requirements=['C']))
    print(out, shape,np.count_nonzero(rho),flush=True)
if __name__=='__main__':
    (ROOT/'cache').mkdir(exist_ok=True)
    tile(0,(212,186,190))
    tile(1,(180,162,175))

