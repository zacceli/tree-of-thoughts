"""Verify the revised OpenAI experiment from saved calls without network access."""
import csv,json,hashlib,collections,re
from pathlib import Path
import luna_tot as tot,luna_client,luna_io_baseline as io,luna_cot_baseline as cot
from validator import validate_answer
tot.print=lambda *a:None
root=Path(__file__).resolve().parent
folder=root/'results/luna94_fixed'
data={r['Rank']:list(map(int,r['Puzzles'].split())) for r in csv.DictReader((root/'data/test.csv').open())}
rows=list(csv.DictReader((folder/'scores.csv').open()))
logs={}
for line in (folder/'calls.jsonl').open():
    if line.endswith('\n'):
        record=json.loads(line)
        assert record['model']=='gpt-6-luna'
        logs[record['id']]=record
def replay(model, contents, proposal=False):
    global i
    rec=logs[f'{job}.{i}']
    assert rec['hash']==hashlib.sha256(contents.encode()).hexdigest() and model==rec['model']
    i+=1
    return rec['text'] if rec['status']=='completed' else ''
luna_client.handler=replay
seen=set()
counts=collections.Counter()
for r in rows:
    m=r['method']
    job='_'.join([r['rank'],r['repeat'],m])
    assert job not in seen
    seen.add(job)
    i=0
    n=data[r['rank']]
    if m in ('io0','io5','cot5'):
        ans=(cot.solve_cot(n) if m=='cot5' else io.solve_io(n,m=='io5'))[1]
    else:
        result=tot.solve_tot(n,int(m[-1]),m=='hybrid5')
        ans=result['expressions'][0] if result else ''
    valid=bool(re.fullmatch(r'[0-9+*/() \t-]+',ans)) and validate_answer(n,ans)
    assert ans==r['answer'] and str(valid)==r['valid'] and i==int(r['calls']),job
    counts[m]+=int(valid)
print(len(rows),'verified',counts)
