"""Budgeted OpenAI experiment. Use replay_luna.py for offline verification."""
import csv, time, threading, json, hashlib, random, re, sys, fcntl
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

from openai import OpenAI
from dotenv import dotenv_values
import luna_tot as tot, luna_io_baseline as io_baseline, luna_cot_baseline as cot_baseline, luna_client
from validator import validate_answer
root=Path(__file__).resolve().parent
out=root/'results/luna94_fixed'
out.mkdir(exist_ok=True)
lockfile=(out/'lock').open('a')
fcntl.flock(lockfile,fcntl.LOCK_EX|fcntl.LOCK_NB)
live='--live' in sys.argv
if not live: raise SystemExit('Use replay_luna.py for offline verification or --live to resume.')
if live: client=OpenAI(api_key=dotenv_values(root/'.env')['OPENAI_API_KEY'],max_retries=0,timeout=65)
with (root/'data/test.csv').open() as f:
    data=[(int(r['Rank']),list(map(int,r['Puzzles'].split()))) for r in csv.DictReader(f) if 906<=int(r['Rank'])<=999]
examples={tuple(sorted(map(int,re.findall(r'\d+',s)))) for m in (io_baseline,cot_baseline) for s in m.examples.splitlines() if s.startswith('Input numbers:')}
assert len(data)==len({tuple(sorted(n)) for _,n in data}-examples)==94
random.Random(5103).shuffle(data)
methods=dict(io0=io_baseline.solve_io,io5=lambda n:io_baseline.solve_io(n,True),cot5=cot_baseline.solve_cot,tot1=lambda n:tot.solve_tot(n,1),tot5=lambda n:tot.solve_tot(n,5),hybrid5=lambda n:tot.solve_tot(n,5,True))
tot.print=lambda *a,**kw:None
tls=threading.local()
lock=threading.Lock()
stop=threading.Event()
ledger=out/'calls.jsonl'
cache={}
spent=0
if ledger.exists():
    for line in ledger.open():
        rec=json.loads(line)
        cache[rec['id']]=rec
        spent+=rec['cost']
# Estimate in units of $0.0000001. Leave a margin for unresolved requests.
limit=24000000
reserve=7500
held=0
next_start=0
class End(Exception):pass
def request(*,model, contents, proposal=False):
    global spent,held,next_start
    key=f'{tls.job}.{len(tls.calls)}'
    digest=hashlib.sha256(contents.encode()).hexdigest()
    if key in cache:
        r=cache[key]
        assert r['hash']==digest
    else:
        if not live or stop.is_set():raise End
        with lock:
            if spent+held+reserve>limit:
                stop.set()
                raise End
            held+=reserve
            start=max(next_start,time.monotonic())
            next_start=start+0.025
        time.sleep(max(0,start-time.monotonic()))
        t=time.monotonic()
        try:
            res = luna_client.ask_openai(client, contents, proposal)
        except Exception as exc:
            with lock:
                print('API error',type(exc).__name__,getattr(exc,'status_code',None),key,flush=True)
                stop.set()
            raise End
        u=res.usage
        r=dict(id=key,hash=digest,text=res.output_text or '',model=res.model,status=res.status,seconds=time.monotonic()-t,input=u.input_tokens,output=u.output_tokens,cost=u.input_tokens+5*u.output_tokens)
        with lock:
            with ledger.open('a') as f:print(json.dumps(r),file=f)
            spent+=r['cost']
            held-=reserve
            cache[key]=r
            if len(cache)%500==0:print('calls',len(cache),'USD',spent/1e7,flush=True)
    tls.calls.append(r)
    return r['text'] if r['status']=='completed' else ''
luna_client.handler=request
def solve(item):
    rank,n,rep,name=item
    tls.job=f'{rank}_{rep}_{name}'
    tls.calls=[]
    try:result=methods[name](n.copy())
    except End:return None
    answer=(result['expressions'][0] if result else '') if name.startswith(('tot','hybrid')) else result[1]
    valid=bool(re.fullmatch(r'[0-9+*/() \t-]+',answer)) and validate_answer(n,answer)
    return [rank,rep,name,answer,valid,len(tls.calls),sum(c['cost'] for c in tls.calls)/1e7,sum(c['seconds'] for c in tls.calls),sum(c['status']!='completed' or not c['text'] for c in tls.calls)]
rows=[]
with ThreadPoolExecutor(max_workers=80) as pool:
    for rep in range(1,4):
        for i in range(0,len(data),47):
            jobs=[(rank,n,rep,m) for rank,n in data[i:i+47] for m in methods]
            rows.extend(x for x in pool.map(solve,jobs) if x)
            tmp=out/'scores.tmp'
            with tmp.open('w') as f:
                w=csv.writer(f)
                w.writerow(['rank','repeat','method','answer','valid','calls','usd','seconds','incomplete'])
                w.writerows(rows)
            tmp.replace(out/'scores.csv')
            print('trials',len(rows),'calls',len(cache),'USD',spent/1e7,flush=True)
            if '--pilot' in sys.argv:break
            if stop.is_set() or (out/'STOP').exists():break
        if stop.is_set() or '--pilot' in sys.argv or (out/'STOP').exists():break
