import itertools, json, sys
from ortools.sat.python import cp_model
ORDER=['FCM','FCK','VFF','FCN','BIF','OB','ACH','AGF','SIF','RFC','LBK','SJF']
FIX={16:'SJF-BIF RFC-ACH LBK-VFF FCK-FCM SIF-AGF OB-FCN',17:'AGF-RFC FCM-SIF FCN-LBK BIF-OB ACH-FCK VFF-SJF',
 18:'SJF-AGF FCK-VFF LBK-BIF FCM-OB SIF-RFC FCN-ACH',19:'OB-LBK RFC-SJF BIF-FCN VFF-SIF AGF-FCK ACH-FCM',
 20:'OB-AGF FCK-RFC LBK-ACH FCM-VFF SIF-BIF FCN-SJF',21:'SJF-LBK FCK-SIF RFC-FCM VFF-BIF AGF-FCN ACH-OB',
 22:'OB-RFC LBK-FCK FCM-AGF BIF-ACH SIF-SJF FCN-VFF'}
B36='0123456789abcdefghijklmnopqrstuvwxyz'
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
def paths(pts, played, done):
    """Bedste og dårligste slutplacering for hver udfaldssekvens af et holds egne kampe.

    Returnerer {hold: streng}. Strengen har to base36-tegn pr. sekvens (bedste, dårligste
    placering, 1-12 = 1-c). Sekvenserne tælles i kampprogramorden: runde for runde, og
    inden for runden i FIX-rækkefølgen; 0=holdets sejr, 1=uafgjort, 2=holdets tab (uanset
    om holdet er hjemme eller ude). Første kamp er det mest betydende ciffer, som
    itertools.product tæller. Reglerne er præcis som i run(): 3/1/0 point, kun de faktiske
    resterende kampe, og ved pointlighed tæller både det bedste og det dårligste udfald.
    """
    idx={a:i for i,a in enumerate(ORDER)}
    ms=[(r,idx[s.split('-')[0]],idx[s.split('-')[1]]) for r in range(played+1,23) for s in FIX[r].split() if s not in done]
    p=[pts[a] for a in ORDER]; N=12
    def build(i,sense):
        m=cp_model.CpModel(); g=[0]*N; v={}
        for key in ms:
            h,a=key[1],key[2]
            hw,aw,d=m.NewBoolVar(''),m.NewBoolVar(''),m.NewBoolVar('')
            m.Add(hw+aw+d==1); v[key]=(hw,aw,d); g[h]=g[h]+3*hw+d; g[a]=g[a]+3*aw+d
        f=[m.NewIntVar(0,200,'') for _ in range(N)]
        for j in range(N): m.Add(f[j]==p[j]+g[j])
        gts=[];ges=[]
        for j in range(N):
            if j==i: continue
            gt,ge=m.NewBoolVar(''),m.NewBoolVar('')
            m.Add(f[j]>=f[i]+1).OnlyEnforceIf(gt); m.Add(f[j]<=f[i]).OnlyEnforceIf(gt.Not())
            m.Add(f[j]>=f[i]).OnlyEnforceIf(ge); m.Add(f[j]<=f[i]-1).OnlyEnforceIf(ge.Not())
            gts.append(gt);ges.append(ge)
        (m.Minimize if sense==0 else m.Maximize)(sum(gts) if sense==0 else sum(ges))
        return m,v
    out={}
    for i,a in enumerate(ORDER):
        own=[key for key in ms if i in (key[1],key[2])]
        mm,vm=build(i,0); mx,vx=build(i,1)
        s=cp_model.CpSolver(); s.parameters.num_workers=1; s.parameters.max_time_in_seconds=60
        tegn=[]
        for seq in itertools.product((0,1,2),repeat=len(own)):
            res=[]
            for m,v in ((mm,vm),(mx,vx)):
                for key,o in zip(own,seq):
                    hw,aw,d=v[key]; hjemme=key[1]==i
                    m.AddAssumption(d if o==1 else (hw if (o==0)==hjemme else aw))
                st=s.Solve(m); m.ClearAssumptions()
                if st != cp_model.OPTIMAL:
                    # kun et bevist optimum må gemmes: ellers kan bladets interval blive for snævert
                    raise RuntimeError('PATHS: ikke bevist optimal (%s)' % s.StatusName(st))
                res.append(int(s.ObjectiveValue())+1)   # begge er placeringer: 1 + antal hold over / på eller over holdet
            tegn.append(B36[res[0]]+B36[res[1]])
        out[a]=''.join(tegn)
    return out
if __name__=='__main__':
    d=json.load(sys.stdin); done=d.get('done',[])
    r=run(d['pts'],d['played'],done)
    print(json.dumps({'sig':str(d['played'])+'|'+','.join(sorted(done)),'order':ORDER,'cells':r},separators=(',',':')))
