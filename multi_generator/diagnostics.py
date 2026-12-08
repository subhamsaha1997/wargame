"""Frozen-policy learning and deviation diagnostics (experiment 66)."""
from math import exp
from random_stream import RNG, argmax, mean
from benchmark import cycle


def diagnostics(N=100,seed=20261208):
    A=[20,25,30,35,40]; n=len(A); m=n*n
    U=[[50*min(20,l,30*l/(l+s))-12*(l-20) for s in A] for l in A]
    configs=[('memoryless',False,.95,50000,N,False),('memory_one_myopic',True,0,50000,N,False),('memory_one',True,.95,50000,N,False),('memory_one_long',True,.95,200000,min(50,N),False),('memoryless_sample_average',False,0,50000,N,True)]
    rows=[]
    for method,memory,gamma,T,R,sample in configs:
        schedule=[.02+.98*exp(-t/(T/5)) for t in range(T)]
        for rep in range(R):
            r=RNG(seed+rep*1009+71011); Q=[[[0.]*n for _ in range(m)] for _ in range(2)]; counts=[[[0]*n for _ in range(m)] for _ in range(2)]; st=0
            for e in schedule:
                s=st if memory else 0
                a=int(r()*n) if r()<e else argmax(Q[0][s],1e-12)
                b=int(r()*n) if r()<e else argmax(Q[1][s],1e-12)
                ns=a*n+b; nt=ns if memory else 0
                va=U[a][b]/1000+gamma*Q[0][nt][argmax(Q[0][nt],1e-12)]
                vb=U[b][a]/1000+gamma*Q[1][nt][argmax(Q[1][nt],1e-12)]
                counts[0][s][a]+=1; counts[1][s][b]+=1
                Q[0][s][a]+=(1/counts[0][s][a] if sample else .1)*(va-Q[0][s][a])
                Q[1][s][b]+=(1/counts[1][s][b] if sample else .1)*(vb-Q[1][s][b]); st=ns
            p=[[argmax(Q[i][s if memory else 0],1e-12) for s in range(m)] for i in range(2)]
            def f(s): return p[0][s]*n+p[1][s]
            c=cycle(f,0)[1]; means=[mean([U[p[i][s]][p[1-i][s]] for s in c]) for i in range(2)]; gap=all_gap=one=0.
            for i in range(2):
                v=[0.]*m; w=[0.]*m
                opp=p[1-i]; own=p[i]
                nexts=[[j*n+b if i==0 else b*n+j for j in range(n)] for b in opp]
                for _ in range(700):
                    vv=[U[own[s]][opp[s]]+gamma*v[nexts[s][own[s]]] for s in range(m)]
                    ww=[max(U[j][opp[s]]+gamma*w[nexts[s][j]] for j in range(n)) for s in range(m)]
                    err=max(max(abs(vv[s]-v[s]),abs(ww[s]-w[s])) for s in range(m)); v,w=vv,ww
                    if err<1e-8: break
                all_gap=max(all_gap,max((1-gamma)*(w[s]-v[s]) for s in range(m)))
                for s in c:
                    gap=max(gap,(1-gamma)*(w[s]-v[s])); one=max(one,(1-gamma)*(max(U[j][opp[s]]+gamma*v[nexts[s][j]] for j in range(n))-v[s]))
            rows.append(dict(method=method,seed=rep,period=len(c),joint=means[0]+means[1],both_above=all(x>630+1e-8 for x in means),on_path_gap=gap,all_state_gap=all_gap,one_step_gap=one,nash=all(f(s)==12 for s in c),min_visits=min(x for i in range(2) for row in counts[i][:m if memory else 1] for x in row)))
    summary=[]
    for method,*_ in configs:
        r=[x for x in rows if x['method']==method]
        summary.append(dict(method=method,runs=len(r),meanJoint=mean([x['joint'] for x in r]),fixed=sum(x['period']==1 for x in r),nash=sum(x['nash'] for x in r),bothAbove=sum(x['both_above'] for x in r),onPathCandidate=sum(x['both_above'] and x['on_path_gap']<=1 for x in r),allStateCandidate=sum(x['both_above'] and x['all_state_gap']<=1 for x in r),meanAllGap=mean([x['all_state_gap'] for x in r]),meanOnGap=mean([x['on_path_gap'] for x in r]),meanOneStepGap=mean([x['one_step_gap'] for x in r]),minVisitsMedian=sorted(x['min_visits'] for x in r)[len(r)//2]))
    return dict(rows=rows,summary=summary)
