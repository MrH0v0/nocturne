"""Read decoded picture only. Compare local movement and lighting across the cut."""
import argparse, json, subprocess, math
from pathlib import Path
import cv2 as cv
import numpy as np
cv.setNumThreads(1)
cv.setRNGSeed(76297)
W,H=640,288
def pairs(a,b,f):
    out={'frame':f}
    A=a.astype('f');B=b.astype('f')
    out['delta']=round(float(np.abs(B-A).mean()),4)
    out['prev_mean']=round(float(A.mean()),3)
    out['mean']=round(float(B.mean()),3)
    out['luma_step']=round(float(B.mean()-A.mean()),4)
    # The low-resolution motion fit is a diagnostic; it never retimes the movie.
    qa=(A[::3,::3]-A.mean()).ravel()
    qb=(B[::3,::3]-B.mean()).ravel()
    out['corr']=round(float(np.dot(qa,qb)/(np.linalg.norm(qa)*np.linalg.norm(qb)+1.e-7)),5)
    pa=cv.goodFeaturesToTrack(a,maxCorners=178,qualityLevel=.009,minDistance=8,blockSize=5)
    if pa is None or len(pa)<9:
        out['visible_points']=0
        return out
    pb,st,_=cv.calcOpticalFlowPyrLK(a,b,pa,None,winSize=(19,19),maxLevel=3)
    pd,back,_=cv.calcOpticalFlowPyrLK(b,a,pb,None,winSize=(19,19),maxLevel=3)
    cond=(st.ravel()==1)&(back.ravel()==1)&(np.linalg.norm((pd-pa).reshape(-1,2),axis=1)<.9)
    out['visible_points']=len(pa)
    out['tracked']=int(cond.sum())
    if cond.sum()<8:return out
    p,q=pa[cond].reshape(-1,2),pb[cond].reshape(-1,2)
    mat,valid=cv.estimateAffinePartial2D(p,q,method=cv.RANSAC,ransacReprojThreshold=1.24,maxIters=450,confidence=.996)
    if mat is None:return out
    dv=q-p
    u,v=mat[0,0],mat[1,0]
    out['fit_points']=int(valid.sum())
    out['flow_median_px']=round(float(np.median(np.linalg.norm(dv,axis=1))),4)
    out['roll_deg']=round(math.degrees(math.atan2(v,u)),4)
    out['scale']=round(math.hypot(u,v),6)
    return out

def run(video,dest):
    p=subprocess.Popen(['ffmpeg','-nostdin','-threads','3','-v','error','-xerror','-i',str(video),
        '-filter_threads','1','-vf',f'scale={W}:{H}:flags=area,format=gray','-an','-f','rawvideo','-'],stdout=subprocess.PIPE)
    n=0;previous=None;rows={}
    with p:
        while True:
            data=p.stdout.read(W*H)
            if not data:break
            n+=1
            frame=np.frombuffer(data,dtype=np.uint8).reshape((H,W))
            if previous is not None:rows[n]=pairs(previous,frame,n)
            previous=frame
        assert p.wait()==0
    assert n==1056
    print(video.name,n)
    report={'name':video.name,'probe_dimensions':[W,H],'frames':n,'seams':{},'picks':{}}
    for i in (57,61,85,134,176,217,219,239,251,261,281,301,421,445,541,605,641,685,745,780,821,853,873,885,888,901,910,921,932,970,1002,1004,1035,1045,1048):
        background=[rows[j]['delta'] for j in range(i-6,i+7) if j!=i]
        item=rows[i].copy()
        k=item['delta']/max(.01,np.median(background))
        item['neighbour_delta_ratio']=round(float(k),3)
        report['seams'][i]=item
        print(i,'diff %.2f x%.2f'%(item['delta'],k),'track',item.get('tracked',0),'/',item['visible_points'],
              'vs',item.get('scale','-'),'dY %.1f'%item['luma_step'])
    for name in ('delta','luma_step'):
        picks=sorted(rows.values(),key=lambda v:-abs(v[name]))[:30]
        report['picks'][name]=[item['frame'] for item in picks]
        print(name,report['picks'][name][:20])
    report['pairs']=list(rows.values())
    dest.write_text(json.dumps(report,ensure_ascii=False,allow_nan=False),encoding='utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('video',type=Path)
    p.add_argument('destination',type=Path)
    q=p.parse_args()
    run(q.video,q.destination)
