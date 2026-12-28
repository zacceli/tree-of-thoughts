from pathlib import Path
import csv,statistics,json
root=Path(__file__).resolve().parent
folder=root/'results/luna94_fixed'
rows=list(csv.DictReader((folder/'scores.csv').open()))
methods={'io0':'Zero-shot IO','io5':'Five-shot IO','cot5':'Five-shot CoT','tot1':'ToT (b = 1)','tot5':'ToT (b = 5)','hybrid5':'Hybrid ToT (b = 5)'}
assert len(rows)==1692 and {(int(r['rank']),int(r['repeat']),r['method']) for r in rows}=={(n,j,m) for m in methods for n in range(906,1000) for j in (1,2,3)}
lines=['# Game of 24 · GPT-6 Luna','', 'We tested ranks 906–999 three times each. The six methods used the same 94 puzzles. Each pass was a separate run without a fixed model seed. We excluded all development trials.','', '| Method | Pass 1 | Pass 2 | Pass 3 | Solved / 282 | Success | SD (pp) | Calls | Est. USD |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
extra=['## Answer availability for direct prompting and CoT','','| Method | Returned answer | Completion | Correct among returned answers |','|---|---:|---:|---:|']
for m,name in methods.items():
 a=[r for r in rows if r['method']==m]
 ns=[sum(r['valid']=='True' for r in a if int(r['repeat'])==j) for j in (1,2,3)]
 x=sum(ns)
 calls=sum(int(r['calls']) for r in a)
 cost=sum(float(r['usd']) for r in a)
 lines.append(f'| {name} | {ns[0]} | {ns[1]} | {ns[2]} | {x} | {x/282:.2%} | {statistics.stdev(ns)*100/94:.2f} | {calls} | {cost:.4f} |')
 if m in ('io0','io5','cot5'):
  n=sum(bool(r['answer']) for r in a)
  extra.append(f'| {name} | {n}/282 | {n/282:.2%} | {x}/{n} ({x/n:.2%}) |')
lines+=['','Pass columns count correct solutions out of 94. SD is the sample standard deviation of pass success rates in percentage points. A missing answer counts as a failure. Costs use standard uncached token prices.','']+extra+['','These conditional percentages exclude missing answers and may favour methods that complete only easier puzzles. The main comparison includes every trial. Search methods return an expression only after validation, so their return rates are not comparable to direct prompting.','','Each request allowed 1,024 output tokens. Move proposals used reasoning effort none. The other calls used the default setting. Search requested up to five moves toward 24. The hybrid method scored two-number states using exact arithmetic. Differences may reflect both search and reasoning settings.']
(folder/'RESULTS.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))

# Reproduce the completion comparison on matched puzzle and pass IDs.
import json
from collections import Counter
answers = {m: {(r['rank'], r['repeat']): r['valid']=='True'
               for r in rows if r['method']==m and r['answer']}
           for m in ('io0','cot5')}
paired = answers['io0'].keys() & answers['cot5'].keys()
print("Matched trials", len(paired), {m:sum(d[k] for k in paired) for m,d in answers.items()})
with (folder/'calls.jsonl').open() as stream:
    requests = list(map(json.loads,stream))
assert len(requests)==len(set(r['id'] for r in requests))==sum(int(r['calls']) for r in rows)
print("Calls",len(requests),"Input",sum(r['input'] for r in requests),
      "Output",sum(r['output'] for r in requests),"USD",sum(r['cost'] for r in requests)/1e7)
print("Incomplete calls by method and output length",
      Counter((r['id'].split('_')[2].split('.')[0],r['output']) for r in requests if r['status']!='completed'))
