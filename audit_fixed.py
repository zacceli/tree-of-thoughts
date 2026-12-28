import csv,json,collections,hashlib
from unittest.mock import patch
import luna_tot as tot, luna_client
tot.print=lambda *a:None
nums={r['Rank']:list(map(int,r['Puzzles'].split())) for r in csv.DictReader(open('data/test.csv'))}
logs={r['id']:r for r in map(json.loads,open('results/luna94_fixed/calls.jsonl'))}
def req(model, contents, proposal=False):
 global i
 r=logs[key+'.'+str(i)];i+=1
 assert r['hash']==hashlib.sha256(contents.encode()).hexdigest()
 return r['text'] if r['status']=='completed' else ''
luna_client.handler=req
orig=tot.select_best_states
from fractions import Fraction
def possible(nums):
 if len(nums)==2:return tot.evaluate_two_numbers(*nums)==20
 for i,a in enumerate(nums):
  for j,b in enumerate(nums):
   if i==j:continue
   c=nums[3-i-j]
   for x in [a+b,a-b,a*b]+([Fraction(a)/b] if b else []):
    if tot.evaluate_two_numbers(x,c)==20:return True
 return False
def select(states,b,hybrid=False):
 sel=orig(states,b,hybrid)
 if True:
  for group in [states,sel]:
   trace.append(any(possible(s["numbers"]) for s in group))
 return sel
tot.select_best_states=select
cnt=collections.Counter()
rows=list(csv.DictReader(open('results/luna94_fixed/scores.csv')))
print(len(rows),collections.Counter(r['method'] for r in rows if r['valid']=='True'))
for r in rows:
 m=r['method']
 if m.startswith('io') or m=='cot5' or r['valid']=='True': continue
 key='_'.join([r['rank'],r['repeat'],m])
 i=0;trace=[]
 assert not tot.solve_tot(nums[r['rank']],int(m[-1]),m=='hybrid5')
 cnt[m, next((label for j,label in enumerate(['no opening','opening pruned','no pair','pair pruned']) if len(trace)<=j or not trace[j]),'final missed')]+=1
 if m=='tot5' and trace and not trace[0] and cnt[m,'no opening']==1:
  print(key,nums[r['rank']],logs[key+'.0']['text'],[a['answer'] for a in rows if a['rank']==r['rank'] and a['valid']=='True'][:2])
print(cnt)

# Verify the report's failure table against the saved search trajectories.
from pathlib import Path
import re
report = Path("report.md").read_text()
table = report.split("| First point of failure |")[1].split("\n\n")[0]
reported = [[int(n) for n in re.findall(r"\d+", line)]
            for line in table.splitlines()[2:]]
methods = ["tot1", "tot5", "hybrid5"]
stages = ["no opening", "opening pruned", "no pair", "pair pruned", "final missed"]
actual = [[cnt[m,stage] for m in methods] for stage in stages]
actual.append([sum(r["method"] == m and r["valid"] == "False" for r in rows)
               for m in methods])
assert reported == actual, (reported, actual)
print("Failure table verified", actual[-1])
