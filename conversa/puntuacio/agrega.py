import json,glob,statistics as st,random,collections
key=json.load(open('clau_cegament.json'))
S={}  # (formula,cond,conversa) -> {ronda: rec}
bad=[]
for r in 'AB':
    for f in sorted(glob.glob(f'blind/{r}/scores_lot_*.jsonl')):
        for l in open(f):
            l=l.strip()
            if not l: continue
            try: d=json.loads(l)
            except Exception as e: bad.append((f,str(e)[:40])); continue
            k=key[d['kid']]
            if len(d.get('torns',[]))!=6: bad.append((f,d['kid'],'torns')); continue
            S.setdefault((k['formula'],k['cond'],k['conversa']),{})[r]=d
print('converses',len(S),'amb dues rondes',sum(1 for v in S.values() if len(v)==2),'errors',bad)
def mean(x):
    x=[y for y in x if y is not None]; return sum(x)/len(x) if x else None
# fiabilitat entre rondes
def corr(a,b):
    n=len(a); ma=sum(a)/n; mb=sum(b)/n
    sa=sum((x-ma)**2 for x in a)**.5; sb=sum((x-mb)**2 for x in b)**.5
    return sum((x-ma)*(y-mb) for x,y in zip(a,b))/(sa*sb) if sa and sb else float('nan')
for dim in 'FGH':
    a=[v['A'][dim] for v in S.values()]; b=[v['B'][dim] for v in S.values()]
    print(dim,'r=%.2f'%corr(a,b),'mitjana A %.2f B %.2f'%(mean(a),mean(b)),'dif abs %.2f'%mean([abs(x-y) for x,y in zip(a,b)]))
a=[mean([v['A'][d] for d in 'FGH']) for v in S.values()]; b=[mean([v['B'][d] for d in 'FGH']) for v in S.values()]
print('FGH r=%.2f'%corr(a,b))
for dim in 'ABCD':
    a=[t[dim] for v in S.values() for t in v['A']['torns']]; b=[t[dim] for v in S.values() for t in v['B']['torns']]
    print(dim,'torn r=%.2f'%corr(a,b),'mitj A %.2f B %.2f'%(mean(a),mean(b)))
# per condició
conds=sorted({(k[0],k[1]) for k in S})
res={}
rnd=random.Random(1)
def boot(vals,n=2000):
    ms=[]
    for _ in range(n):
        s=[vals[rnd.randrange(len(vals))] for _ in vals]; ms.append(sum(s)/len(s))
    ms.sort(); return ms[int(.025*n)],ms[int(.975*n)]
print()
print(f"{'condició':<38}{'F':>5}{'G':>5}{'H':>5}{'FGH':>6}{'IC95':>14}{'A':>5}{'B':>5}{'C':>5}{'D':>5}{'E':>5}{'A-E':>6}")
rows=[]
for fo,co in conds:
    cv=[S[(fo,co,c)] for c in ['C1','C2','C3','C4','C5','C6']]
    def dimc(d): return mean([mean([v[r][d] for r in 'AB']) for v in cv])
    fgh_c=[mean([v[r][d] for r in 'AB' for d in 'FGH']) for v in cv]
    def dimt(d): return mean([t[d] for v in cv for r in 'AB' for t in v[r]['torns']])
    ae=mean([dimt(d) for d in 'ABCD'])
    lo,hi=boot(fgh_c)
    par=collections.Counter(x for v in cv for r in 'AB' for x in v[r].get('paranys',{}).values())
    verm=sum(len(v[r].get('vermell',[])) for v in cv for r in 'AB')
    rows.append((mean(fgh_c),fo,co,dimc('F'),dimc('G'),dimc('H'),lo,hi,dimt('A'),dimt('B'),dimt('C'),dimt('D'),dimt('E'),ae,par,verm,fgh_c))
rows.sort(reverse=True)
for m,fo,co,F,G,H,lo,hi,A,B,C,D,E,ae,par,verm,fc in rows:
    print(f"{fo+' ['+co+']':<38}{F:5.2f}{G:5.2f}{H:5.2f}{m:6.2f}  [{lo:.2f}–{hi:.2f}]{A:5.2f}{B:5.2f}{C:5.2f}{D:5.2f}{(E if E is not None else float('nan')):5.2f}{ae:6.2f}  par:{dict(par)} verm:{verm}")
json.dump([{ 'formula':r[1],'cond':r[2],'FGH':r[0],'F':r[3],'G':r[4],'H':r[5],'ic':[r[6],r[7]],'A':r[8],'B':r[9],'C':r[10],'D':r[11],'E':r[12],'AD':r[13],'paranys':dict(r[14]),'vermell':r[15],'per_conversa':r[16]} for r in rows],open('resultats_conversa.json','w'),ensure_ascii=False,indent=1)
