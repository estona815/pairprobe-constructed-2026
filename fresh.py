"""Can one fixed new question separate every ambiguous five-answer record?
Independent integer model. No browser or student data. Created with OpenAI Codex.
"""
from itertools import product
from collections import Counter
import json,sys
cards=[('3','30'),('3','03'),('7','07'),('5','50'),('7','70'),('5','05')]
names=['Place value','More digits','Whole numbers','Fewer digits','Reverse digits']
def scores(s):return [int(s.ljust(2,'0')),len(s),int(s),-len(s),int(s[::-1])]
def vote(a,b):return [0 if x>y else 1 if x<y else 2 for x,y in zip(scores(a),scores(b))]
scripts=list(zip(*(vote(*q) for q in cards)))
def tally():
 for h in range(6):
  for row in product(range(3),repeat=5):
   visible=row[:h]+(None,)+row[h:]
   remaining=[i for i,s in enumerate(scripts) if sum(x!=y for x,y in zip(s,visible) if y!=None)<=1]
   assert len(remaining)<=2
   yield h,visible,remaining
if __name__=='__main__':
 records=list(tally())
 ambiguous=[(h,v,r) for h,v,r in records if len(r)==2]
 groups=Counter(len(r) for _,_,r in records)
 performance={}
 for i in range(1000):
  q=(str(i//100),f'{i%100:02}')
  if q in cards:continue
  a=vote(*q)
  performance[q]=sum(a[u]!=a[v] for _,_,(u,v) in ambiguous)
 probes=[vote('4','40'),vote('4','04')]
 for h,v,(a,b) in ambiguous:
  assert sum(p[a]!=p[b] for p in probes)==1
  assert all(sum(i!=j for i,j in zip(scripts[k],v) if j!=None)==1 for k in [a,b])
 print('Distinct records by number of surviving rules',groups)
 print('Fixed questions',len(performance),'separated counts',Counter(performance.values()))
 print('Best',max(performance.values()),'adaptive',len(ambiguous))
