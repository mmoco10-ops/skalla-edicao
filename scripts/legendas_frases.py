#!/usr/bin/env python3
"""Reparte as legendas sem deixar palavras fracas (de, a, que…) penduradas no fim. Uso: legendas_frases.py <pasta _CLAUDE>"""
import json,sys,functools
F=sys.argv[1]+'/'; C=json.load(open(F+'final/cfg.json')); SEG=C['seg']
FR=set("de a o os as que e em no na nas nos da do das dos um uma sua seu com para ao nem ou é já sobre durante cada não sem dia 30 onde nós basta criar nenhuma num saibam".split())
def out(x):
    o=0
    for a,b in SEG:
        if x<a/30: return o/30
        if x<b/30: return o/30+x-a/30
        o+=b-a
    return o/30
MAR=[12,35.2,37,41,51,55.5,66.7,79.45,86.7,88.3]; PED=[17.8,21.2,26.6,33.3,44.8,59.3,71.5,82,91,95.4]
marc=sorted([(x,1262) for x in MAR]+[(x,722) for x in PED]); xs=lambda t:[x for a,x in marc if t>=a-.05][-1]
SUP=[(20.3,21.1),(25.0,26.5),(33.2,35.1),(66.6,71.5),(95,98)]
ps=[];cur=[]
for g in json.load(open(F+'transcricao.json'))['segmentos']:
    if g['inicio']<17.8: continue
    for p in g['palavras']:
        cur.append(p)
        if p['p'][-1] in ',.?!': ps.append(cur);cur=[]
L=[l for l in json.load(open(F+'amostra/leg.json')) if l['a']<16.8]; N=[]
for w in ps:
    w=[p for p in w if not any(u<=p['i']<v for u,v in SUP)]
    @functools.lru_cache(None)
    def f(i):
        if i==len(w): return (0,())
        m=(1e9,())
        for n in range(1,5):
            if i+n>len(w): break
            t=' '.join(q['p'] for q in w[i:i+n]); c=1+max(0,len(t)-24)*1.0+(2 if n==1 and i+n<len(w) else 1 if n==1 else 0)+(2.2 if i+n<len(w) and w[i+n-1]['p'].lower() in FR else 0)
            r=f(i+n)
            if c+r[0]<m[0]: m=(c+r[0],(n,)+r[1])
        return m
    i=0
    for n in f(0)[1]:
        N.append((w[i]['i'],w[i+n-1]['f'],' '.join(q['p'] for q in w[i:i+n]).rstrip(',.')));i+=n
for k,(x,y,t) in enumerate(N):
    a=out(x-.04);b=out(y)+.3
    if k+1<len(N): b=min(b,out(N[k+1][0]-.04))
    o=0
    for u,v in SEG:
        o+=v-u
        if a<o/30-.02<b: b=o/30
    L.append(dict(a=round(a,3),b=round(b,3),txt=t,x=xs(x)))
C['legendas']=L; json.dump(C,open(F+'final/cfg.json','w'),ensure_ascii=False)
print(' | '.join(l['txt'] for l in L if l['a']>16)); print('min',min(l['b']-l['a'] for l in L),'larg',max(len(l['txt']) for l in L))
