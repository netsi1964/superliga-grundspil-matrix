import json, sys
from ortools.sat.python import cp_model
ORDER=['FCM','FCK','VFF','FCN','BIF','OB','ACH','AGF','SIF','RFC','LBK','SJF']
FIX={16:'SJF-BIF RFC-ACH LBK-VFF FCK-FCM SIF-AGF OB-FCN',17:'AGF-RFC FCM-SIF FCN-LBK BIF-OB ACH-FCK VFF-SJF',
18:'SJF-AGF FCK-VFF LBK-BIF FCM-OB SIF-RFC FCN-ACH',19:'OB-LBK RFC-SJF BIF-FCN VFF-SIF AGF-FCK ACH-FCM',
20:'OB-AGF FCK-RFC LBK-ACH FCM-VFF SIF-BIF FCN-SJF',21:'SJF-LBK FCK-SIF RFC-FCM VFF-BIF AGF-FCN ACH-OB',
22:'OB-RFC LBK-FCK FCM-AGF BIF-ACH SIF-SJF FCN-VFF'}
def run(pts, played, done):
    idx={a:i for i,a in enumerate(ORDER)}
    ms=[tuple(idx[x] for x in s.split('-')) for r in range(played+1,23) for s in FIX[r].split() if s not in done]
    p=[pts[a] for a in ORDER]; N=12
    def build(i,k):
        m=cp_model.CpModel(); g=[0]*N
        for (h,a) in ms:
            hw,aw,d=m.NewBoolVar(''),m.NewBoolVar(''),m.NewBoolVar('')
            m.Add(hw+aw+d==1); g[h]=g[h]+3*hw+d; g[a]=g[a]+3*aw+d
        f=[m.NewIntVar(0,200,'') for _ in range(N)]
        for j in range(N): m.Add(f[j]==p[j]+g[j])
        gts=[];ges=[]
        for j in range(N):
            if j==i: continue
            gt,ge=m.NewBoolVar(''),m.NewBoolVar('')
            m.Add(f[j]>=f[i]+1).OnlyEnforceIf(gt); m.Add(f[j]<=f[i]).OnlyEnforceIf(gt.Not())
            m.Add(f[j]>=f[i]).OnlyEnforceIf(ge); m.Add(f[j]<=f[i]-1).OnlyEnforceIf(ge.Not())
            gts.append(gt);ges.append(ge)
        m.Add(sum(gts)<=k-1); m.Add(sum(ges)>=k-1)
        return m,f
    def opt(i,k,j,sense):
        m,f=build(i,k)
        (m.Minimize if sense==0 else m.Maximize)(f[j])
        s=cp_model.CpSolver(); s.parameters.num_workers=8; s.parameters.max_time_in_seconds=60
        st=s.Solve(m)
        if st==cp_model.OPTIMAL: return int(s.ObjectiveValue())
        if st==cp_model.INFEASIBLE: return None
        raise RuntimeError('ikke afgjort')
    out={}
    for i,a in enumerate(ORDER):
        out[a]={}
        for k in range(1,N+1):
            lo=opt(i,k,i,0)
            if lo is None: continue
            hi=opt(i,k,i,1); o=[]
            for j in range(N):
                o+= [lo,hi] if j==i else [opt(i,k,j,0),opt(i,k,j,1)]
            out[a][k]=[lo,hi,o]
    return out
if __name__=='__main__':
    d=json.load(sys.stdin); done=d.get('done',[])
    r=run(d['pts'],d['played'],done)
    print(json.dumps({'sig':str(d['played'])+'|'+','.join(sorted(done)),'order':ORDER,'cells':r},separators=(',',':')))
