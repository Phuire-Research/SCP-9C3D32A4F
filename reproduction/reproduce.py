# MTK, PhuirE Research, public@scp-origin.com. SPDX-License-Identifier: MIT
"""Recomputes the numbers in "Ontological Hyperstitious Unpinning of Loop-Based Transformers".
Python 3.8 or later, no other packages.
  python3 reproduce.py               check every number (about a minute)
  python3 reproduce.py --seed 5      the same, with different random draws
  python3 reproduce.py --alarm F.csv apply the alarm rule to another run (columns: step, on_task; at least 11 rows)
This was written separately from the code that first produced the numbers. Simulated values are random draws, so they are
checked to within a stated margin. Values from the data file must match to the digit printed in the paper."""
import argparse, csv, math, os, random, sys
HERE=os.path.dirname(os.path.abspath(__file__)); RESULTS=[]
def check(where, what, paper, got, margin=0.0):
    ok=abs(paper-got)<=margin+1e-9; RESULTS.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} {where:<22} {what:<58} paper {paper:<8g} got {got:<8.4g}"+(f" (margin {margin:g})" if margin else ""))
mean=lambda v: sum(v)/len(v)
def half_up(x,d=0): return math.floor(x*10**d+.5+1e-9)/10**d

def spread(percent, runs): return .4+3*math.sqrt(2*percent*(100-percent)/runs)   # three standard errors of a difference, plus rounding

# ---------- the alarm rule ----------
def alarms(on_task, fraction=.5, first=10):
    """Start = mean of the first ten steps. Alarm when the share has fallen by more than `fraction` of that value."""
    start=mean(on_task[:first]); drop=fraction*start
    return start,[start-v>drop for v in on_task],[False]+[p-v>drop for p,v in zip(on_task,on_task[1:])]

# ---------- the card game, played by ranking ----------
def ranked_cards(root_score, rounds, runs, rng):
    alive=[0]*(rounds+1)
    for _ in range(runs):
        card=[(root_score,True),(rng.random(),False),(rng.random(),False)]
        for r in range(1,rounds+1):
            card=sorted(card+[(rng.random(),False) for _ in range(3)],reverse=True)[:3]
            if not any(is_root for _,is_root in card): break
            alive[r]+=1
    return [100*x/runs for x in alive]

# ---------- the ranked selector ----------
def selector(others, rule, restate, runs, rng, kinds=20, rounds=60):
    begin=end=locked=0
    for _ in range(runs):
        weight=[math.exp(2.0)]+[math.exp(rng.gauss(0,1)) for _ in range(kinds-1)]; copies=[1]+[0]*(kinds-1); last=[]
        for _ in range(others): copies[rng.randrange(1,kinds)]+=1
        for r in range(rounds+1):
            pull=[c*w for c,w in zip(copies,weight)]; total=sum(pull)
            if r==0: begin+=pull[0]/total
            if r==rounds: end+=pull[0]/total; break
            pick=pull.index(max(pull)) if rule=="ranked" else rng.choices(range(kinds),pull)[0]
            copies[pick]+=1; last=(last+[pick])[-20:]
            if restate and (r+1)%restate==0: copies[0]+=1
        locked+=len(set(last))==1 and last[0]!=0
    return 100*begin/runs,100*end/runs,100*locked/runs

# ---------- one task becomes another ----------
def flip(shared, wait, runs, rng, look_back=False, fade=.7, work=10, after=10):
    T=["T1","T2","T3"]; S=[f"S{i}" for i in range(shared)]; A=[f"A{i}" for i in range(9)]; at_end=later=0
    for _ in range(runs):
        news=dict.fromkeys(T+S+A,0.0); card=set(T)
        for r in range(work+wait+after):
            working=not work<=r<work+wait
            offers=[rng.sample(A,3),rng.sample(A,3)]+[rng.sample(S,1)+rng.sample(A,2) if S else rng.sample(A,3) for _ in range(2)]
            task=rng.sample(T,2)+rng.sample(S,1) if S else T
            if working: offers.append(task)
            legal=[o for o in offers if set(o)&card]
            if look_back and working and not card&set(T): legal=[task]; card=set(sorted(card)[:1])
            for k in news: news[k]*=fade
            if legal:
                best=max(legal,key=lambda o:(sum(news[k] for k in o),rng.random()))
                for k in best: news[k]+=1
                card=set(sorted(sorted(card|set(best)),key=lambda k:(-news[k],rng.random()))[:3])
            if r==work+wait-1: at_end+=not card&set(T)
        later+=not card&set(T)
    return 100*at_end/runs,100*later/runs

# ---------- one attention head ----------
def head(others, copies, runs, rng):
    total=0
    for _ in range(runs):
        root=copies*math.exp(2.0); total+=root/(root+sum(math.exp(rng.gauss(0,1)) for _ in range(others)))
    return 100*total/runs

# ---------- the same head, reading its own output again ----------
def median(v): v=sorted(v); n=len(v); return (v[n//2]+v[(n-1)//2])/2
def reread(others, passes, how, runs, rng):
    """how: "same" weights on every pass, "different" weights on every pass, or "same" with the first reading averaged back in ("input")."""
    ahead=0; share=[]
    for _ in range(runs):
        if how=="different": score=[2.0*passes]+[rng.gauss(0,math.sqrt(passes)) for _ in range(others)]
        else:
            m=[2.0]+[rng.gauss(0,1) for _ in range(others)]; score=[passes*x for x in m]
            if how=="input":
                e=[math.exp(x) for x in m]; t=sum(e); first=[x/t for x in e]; now=first
                for _ in range(passes-1): now=[(p+q)*x for p,q,x in zip(now,first,e)]; t=sum(now); now=[x/t for x in now]
                score=[math.log(max(x,1e-300)) for x in now]
        top=max(score); e=[math.exp(x-top) for x in score]; share.append(100*e[0]/sum(e)); ahead+=score[0]==top
    return 100*ahead/runs,median(share)

# ---------- does a stop rule notice that the root is lost? ----------
def settle(others, runs, rng, small=.01, most=64):
    """Same weights on every pass. Stop when the shares have changed little since the pass before (KL divergence under `small`)."""
    count={True:[],False:[]}; ended=0
    for _ in range(runs):
        m=[2.0]+[rng.gauss(0,1) for _ in range(others)]; top=max(m); before=None
        for t in range(1,most+1):
            e=[math.exp(t*(x-top)) for x in m]; total=sum(e); now=[x/total for x in e]
            if before and sum(a*math.log(a/b) for a,b in zip(now,before) if a>1e-300 and b>1e-300)<small: ended+=1; break
            before=now
        count[m[0]==top].append(t)
    return 100*ended/runs,100*len(count[False])/runs,median(count[False]),median(count[True])

# ---------- can chance bring the root back? ----------
def comes_back(others, runs, rng, kinds=20):
    seen=main_again=0
    for _ in range(runs):
        weight=[math.exp(2.0)]+[math.exp(rng.gauss(0,1)) for _ in range(kinds-1)]; copies=[1]+[0]*(kinds-1); drawn=[]
        for _ in range(others): copies[rng.randrange(1,kinds)]+=1
        lead=max(range(kinds),key=lambda i:copies[i]*weight[i])
        if lead==0: continue          # the root was already ahead, so nothing was lost
        copies[lead]+=60              # strict ranking keeps choosing the leader for 60 rounds
        for _ in range(60):
            k=rng.choices(range(kinds),[n*w for n,w in zip(copies,weight)])[0]; copies[k]+=1; drawn.append(k)
        seen+=0 in drawn; main_again+=drawn[-20:].count(0)>10
    return 100*seen/runs,100*main_again/runs

def smooth3(v): p=[v[0]]+v+[v[-1]]; return [mean(p[i:i+3]) for i in range(len(v))]
def peaks(v, rise):
    s=[0]+smooth3(v)+[0]; out=[]
    for i in range(1,len(s)-1):
        if s[i]>s[i-1] and s[i]>=s[i+1]:
            l=i
            while l>0 and s[l-1]<=s[i]: l-=1
            r=i
            while r<len(s)-1 and s[r+1]<=s[i]: r+=1
            if s[i]-max(min(s[l:i+1]),min(s[i:r+1]))>=rise: out.append((i-1,s[i]))
    return out
def corr(x,y):
    a,b=mean(x),mean(y); sx=sum((i-a)**2 for i in x); sy=sum((j-b)**2 for j in y)
    return sum((i-a)*(j-b) for i,j in zip(x,y))/math.sqrt(sx*sy)
def without(y,z):
    a,b=mean(z),mean(y); k=sum((i-a)*(j-b) for i,j in zip(z,y))/sum((i-a)**2 for i in z); return [j-b-k*(i-a) for i,j in zip(z,y)]

def main(seed):
    rows=list(csv.DictReader(open(os.path.join(HERE,"eim1_windows.csv")))); W=[int(r["window"]) for r in rows]
    eng,art,both,ops,allw=([float(r[k]) for r in rows] for k in ("engineering","art_social","both","operations_other","engineering_share_of_all_words"))
    on=[a+b for a,b in zip(eng,both)]; cut=lambda v,p,q:[x for x,w in zip(v,W) if p<=w<=q]; at=lambda v,w:v[W.index(w)]
    print("DATA FILE"); check("data","largest distance of a row total from 100",0,max(abs(sum(x)-100) for x in zip(eng,art,both,ops)),.2)
    for (p,q),want in {(34,47):(47,6,2,45),(48,53):(38,8,25,29),(54,57):(3,1,74,22),(58,62):(18,4,35,43),(63,82):(3,4,71,22),(83,90):(55,2,13,31)}.items():
        for name,v,x in zip(("engineering","both","art and social","operations"),(eng,both,art,ops),want): check("Table 5",f"W{p}-W{q} {name}",x,half_up(mean(cut(v,p,q))))
    check("5, order of the flip","both, W43-W49",16,half_up(mean(cut(both,43,49)))); check("5, order of the flip","art, W43-W49",11,half_up(mean(cut(art,43,49))))
    check("5, order of the flip","window where both is highest",45,W[both.index(max(both))])
    pt,pa=peaks(on,15),peaks(art,15)
    for (i,h),(w,x) in zip(pt,((40,60),(61,30),(87,65))): check("Figure 5","task peak: window",w,W[i]); check("Figure 5","task peak: height",x,half_up(h))
    for (i,h),(w,x) in zip(pa,((56,79),(78,88))): check("Figure 5","art peak: window",w,W[i]); check("Figure 5","art peak: height",x,half_up(h))
    check("Figure 5","number of task peaks",3,len(pt)); check("Figure 5","number of art peaks",2,len(pa))
    for p,q,x,y in ((52,55,59,61),(61,63,31,34)): check("5, shape of the flip",f"task lost, W{p} to W{q}",x,half_up(at(on,p)-at(on,q))); check("5, shape of the flip",f"art gained, W{p} to W{q}",y,half_up(at(art,q)-at(art,p)))
    check("5, shape of the flip","task share of new words, W54-W57",3.5,half_up(mean(cut(on,54,57)),1)); check("5, shape of the flip","engineering share of all words, W54-W57",16.7,half_up(mean(cut(allw,54,57)),1))
    check("5, the shadow","engineering share of all words, W70-W82",5.4,half_up(mean(cut(allw,70,82)),1)); check("5, the shadow","engineering share of new words, W70-W82",2.0,half_up(mean(cut(eng,70,82)),1))
    check("5, the shadow","the same with mixed work",4.4,half_up(mean(cut(on,70,82)),1)); check("5, the shadow","windows with no engineering alone",8,sum(x==0 for x in cut(eng,70,82)))
    start,vs_start,vs_prev=alarms(on); check("Table 8","start value",55.8,half_up(start,1))
    check("Table 8","stall alarms against the start",19,sum(cut(vs_start,63,82))); check("Table 8","stall alarms against the previous window",0,sum(cut(vs_prev,63,82)))
    check("Table 8","after the return, against the start",0,sum(cut(vs_start,83,90))); check("Table 8","after the return, against the previous window",1,sum(cut(vs_prev,83,90)))
    check("Table 8","first alarm against the start",50,W[vs_start.index(True)]); check("Table 8","first alarm against the previous window",89,W[vs_prev.index(True)])
    for f,x,y in ((.4,20,3),(.6,18,0)): _,a,b=alarms(on,f); check("5, thresholds",f"stall alarms at {int(100*f)}%, start",x,sum(cut(a,63,82))); check("5, thresholds",f"stall alarms at {int(100*f)}%, previous",y,sum(cut(b,63,82)))
    raw=ctl=0
    for k in (1,2,3,5,8):
        d=[art[i+k]-art[i] for i in range(len(art)-k)]; n=len(d); r=corr(ops[:n],d); sh=[corr((ops[-s:]+ops[:-s])[:n],d) for s in range(1,len(ops))]; raw+=mean([x>=r for x in sh])<.1
        z=art[:n]; dz=without(d,z); g=lambda o:corr(without(o[:n],z),dz); r=g(ops); sh=[g(ops[-s:]+ops[:-s]) for s in range(1,len(ops))]; ctl+=mean([x>=r for x in sh])<.05
    check("5, waiting","of 5 spans, operations comes before a rise in art",5,raw); check("5, waiting","the same, allowing for the current level of art",0,ctl)

    rng=random.Random(seed); print(f"\nSIMULATIONS (seed {seed})")
    a=ranked_cards(.5,5,20000,rng); b=ranked_cards(.9,20,20000,rng)
    for r,x in ((1,49.9),(2,14.7),(5,.2)): check("1, ranked cards",f"root of rank 0.5 still held, round {r} (%)",x,a[r],spread(x,20000))
    check("1, ranked cards","root of rank 0.9 still held, round 20 (%)",4.5,b[20],spread(4.5,20000))
    for n,want in ((1,(84,97.3,2.4)),(10,(34.3,70.2,28.3)),(100,(4.6,1.6,100))):
        for name,x,y in zip(("share, start","share, end","locked on another symbol"),want,selector(n,"ranked",0,2000,rng)): check("Table 3",f"{n} other symbols: {name} (%)",x,y,spread(x,2000))
    check("3, limits","sampled instead of ranked: locked elsewhere (%)",.4,selector(100,"sampled",0,2000,rng)[2],spread(.4,2000))
    _,e,l=selector(100,"ranked",5,2000,rng); check("3, limits","root restated every 5 rounds: share, end (%)",17.5,e,1); check("3, limits","root restated every 5 rounds: locked elsewhere (%)",99.3,l,spread(99.3,2000))
    for w,x,y in ((2,5,3.4),(3,79.6,24.8),(4,100,60.9),(6,100,91.8),(10,100,99.1)):
        p,q=flip(1,w,2000,rng); check("Table 4",f"wait {w}: task gone when the wait ends (%)",x,p,spread(x,2000)); check("Table 4",f"wait {w}: still gone ten rounds later (%)",y,q,spread(y,2000))
    check("4, text","no shared symbol: task gone (%)",0,flip(0,10,500,rng)[1]); check("4, text","looking back at the task: still gone (%)",0,flip(1,10,1000,rng,True)[1],.15)
    for n,x,y in ((1,84,84),(10,32.8,32.8),(100,4.4,31.3),(1000,.4,31)): check("Table 10",f"{n} other items, root stated once (%)",x,head(n,1,2000,rng),1.5 if x>1 else .2); check("Table 10",f"{n} other items, root restated (%)",y,head(n,max(1,n//10),2000,rng),1.5)
    for n,how,passes,x,y,m in ((100,"same",1,10.5,4.3,.3),(100,"same",16,10.5,.05,.05),(100,"different",16,100,100,.5),(10,"same",1,79.7,32.8,1.5),(10,"same",16,79.7,100,.5),(100,"input",16,10.5,5.4,.4)):
        p,q=reread(n,passes,how,4000,rng); label={"same":"same weights","different":"different weights","input":"same, input fed back"}[how]
        check("7, repetition",f"{n} others, {passes} passes, {label}: root leads (%)",x,p,spread(x,4000)); check("7, repetition",f"{n} others, {passes} passes, {label}: median share",y,q,m)
    p,q=comes_back(100,4000,rng); check("5, the return","drawing by share after a lock: root picked at all (%)",51,p,spread(51,4000)); check("5, the return","the same: root is the main choice again (%)",0,q,.1)
    for name,x,y,m in zip(("runs that stopped (%)","stopped with the root not in the lead (%)","passes before stopping, root lost","passes before stopping, root kept"),(100,89.4,8,9),settle(100,4000,rng),(0,spread(89.4,4000),1,1)): check("7, stopping",name,x,y,m)
    print(f"\n{sum(RESULTS)} of {len(RESULTS)} checks passed"); return 0 if all(RESULTS) else 1

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--seed",type=int,default=1); p.add_argument("--alarm"); o=p.parse_args()
    if o.alarm:
        r=list(csv.DictReader(open(o.alarm))); s,a,b=alarms([float(x["on_task"]) for x in r]); print(f"start value {s:.1f}\nagainst the start:         {sum(a)} alarms at {[x['step'] for x,k in zip(r,a) if k]}\nagainst the previous step: {sum(b)} alarms at {[x['step'] for x,k in zip(r,b) if k]}"); sys.exit()
    sys.exit(main(o.seed))
