"""Regrid the JangaFX CC0 volumes for the three shot scales.
Illum is a second *3D* scalar channel. The original fluid density stays independent.
"""
import numpy as np,openvdb as vdb
def cook(W,info):
    for i in (1,2,3,8,10):
        dst=W/'assets'/('cumulo_%02d.vdb'%i)
        src=W/'cache'/('cloud_%02d_variant_0000.vdb'%i)
        grid=vdb.read(str(src),'density')
        lo,hi=grid.evalActiveVoxelBoundingBox()
        shape=tuple(int(b-a+1) for a,b in zip(lo,hi))
        dat=np.zeros(shape,'f');grid.copyToArray(dat,ijk=lo)
        # Local X laterally spans the view, Z points to the summit.
        D=np.ascontiguousarray(dat.transpose(1,0,2)[:,::-1,:])
        del dat
        D=np.minimum(D*1.46,1.)
        info(i,D.shape,np.percentile(D[D>0],[1,25,50,75,99]),np.percentile(D.sum(axis=1),[40,60,75,99]))
        def optical(axis,sign,dx=0,dy=0):
            v=np.moveaxis(D,axis,0)
            out=np.zeros_like(v)
            flat=np.zeros_like(out[0])
            fac=np.sqrt(1+dx*dx+dy*dy)
            for k in range(len(v)):
                pt=len(v)-1-k if sign>0 else k
                d1=round((k+1)*dx)-round(k*dx)
                d2=round((k+1)*dy)-round(k*dy)
                if d1 or d2:flat=np.roll(flat,(-d1,-d2),axis=(0,1))
                flat[:1,:]=0;flat[-1:,:]=0;flat[:,:1]=0;flat[:,-1:]=0
                out[pt]=flat+.5*fac*v[pt]
                flat+=fac*v[pt]
            return np.moveaxis(out,0,axis)
        b=optical(1,1,-.61,.73)
        lit=3.91*np.exp(-b*.127)+.76*np.exp(-b*.026)
        del b
        b=optical(2,1,-.17,.06)
        lit+=.434*np.exp(-b*.025)+.57*np.exp(-b*.11)
        del b
        b=optical(0,-1,.52,.33)
        lit+=.87*np.exp(-b*.083)
        del b
        lit+=.08+.083*np.linspace(0,1,D.shape[2],dtype='f')[None,None,:]
        lit[D<=0]=0
        grids=[]
        for name,ar in [('density',D),('illum',lit)]:
            ob=vdb.FloatGrid();ob.name=name;ob.copyFromArray(np.require(ar,dtype='f',requirements=['C']))
            ob.gridClass=vdb.GridClass.FOG_VOLUME
            xf=vdb.createLinearTransform(voxelSize=2/D.shape[0])
            xf.postTranslate(tuple(-a/D.shape[0] for a in D.shape))
            ob.transform=xf
            if hasattr(ob,'saveFloatAsHalf'): ob.saveFloatAsHalf=True
            grids.append(ob)
        vdb.write(str(dst),grids=grids)
        info('Saved',dst.name,dst.stat().st_size, np.percentile(lit[D>.001],[3,25,50,75,98]))
        del grids,D,lit

