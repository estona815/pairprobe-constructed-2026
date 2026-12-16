"""Unique first-check conflicts. Synthetic, no learner data. OpenAI Codex assisted."""
from fractions import Fraction
from functools import lru_cache
from itertools import product
from collections import Counter
from pathlib import Path
import json,subprocess
@lru_cache(None)
def predict(p):
    a,b=p
    def choice(f):
        return 'L' if f(a)>f(b) else 'R' if f(a)<f(b) else 'E'
    return [choice(f) for f in (lambda x:Fraction('0.'+x),len,int,lambda x:-len(x))]
def conflicts():
    bank='4/56 4/36 4/03 7/82 8/25 6/02 4/04'.split()
    for a,b in product('0123456789',range(100)):
        for first in [(a,f'{b:02}'),(f'{b:02}',a)]:
            for model in range(4):
                remain=list(range(4))
                pairs=[];record=[]
                q=first
                pool=[tuple(x.split('/')) for x in bank if set(x.split('/'))!=set(q)]
                while True:
                    pairs.append(q)
                    tap=predict(q)[model]
                    record.append(tap)
                    remain=[k for k in remain if predict(q)[k]==tap]
                    if len(remain)==1:break
                    q=min(pool,key=lambda p:max(Counter(predict(p)[k] for k in remain).values()))
                    pool.remove(q)
                x,y=['30','02','03','42'][model],['20','01','02','31'][model]
                check=('3',x) if not any(set(r)=={'3',x} for r in pairs) else ('2',y)
                pairs.append(check)
                for z in 'LRE':
                    if z==predict(check)[model]:continue
                    row=record+[z]
                    options=[]
                    for k in range(4):
                        diff=[dict(k=k,i=i,side=predict(p)[k]) for i,p in enumerate(pairs) if predict(p)[k]!=row[i]]
                        if len(diff)==1:options.extend(diff)
                    yield pairs,row,options
if __name__=='__main__':
    rows=list(conflicts())
    assert len(set((tuple(p),tuple(r)) for p,r,_ in rows))==len(rows)
    page=Path(__file__).with_name('index.html').read_text()
    js=page[page.index('const names='):page.index('const show=')]+page[page.index('function oneDifference'):page.index('function reviewConflict')]
    js+="const rows=JSON.parse(require('fs').readFileSync(0,'utf8'));console.log(JSON.stringify(rows.map(([p,r])=>oneDifference(p,r))))"
    result=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(rows).encode()))
    assert result==[opts for _,_,opts in rows]
    print('Distinct possible tap locations:',Counter(len(set(a['i'] for a in opts)) for opts in result))
