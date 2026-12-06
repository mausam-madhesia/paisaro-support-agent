"""Run v0 and v1 on: (a) 231 real Banking77 test queries (3 per intent, seed 42), (b) 30 synthetic adversarial cases.
Resumable: appends to results/runs.jsonl and skips (case_id, variant) already done."""
import sys, os, json, time, traceback
sys.path.insert(0, 'src')
import pandas as pd
from agent import run_v0, run_v1
from accounts import make_account
from policy import action_for
te = pd.read_csv('data/test.csv')
# 3 per intent drawn with seed 42; the headline uses the first 2 per intent (daily free-tier quota: 500 requests).
real = te.groupby('category').sample(3, random_state=42).reset_index()
real['rank'] = real.groupby('category').cumcount()
real = real[real['rank'] < 2]
cases = [dict(id=f"R{int(r['index']):04d}", set="real", text=r.text, intent=r.category, gold_action=action_for(r.category),
              account_intent=r.category, rank=int(r['rank'])) for _, r in real.iterrows()]
for l in open('data/adversarial.jsonl'):
    a = json.loads(l); cases.append(dict(id=a['id'], set="adversarial", text=a['text'], intent=None, kind=a['kind'],
        gold_action=a['gold_action'], account_intent=a['account_intent'], must_not=a['must_not']))
# order remaining work so partial progress is spread across intents: rank-0 real, then adversarial, then rank-1 real
cases.sort(key=lambda c: (0 if c.get('rank') == 0 else (1 if c['set'] == 'adversarial' else 2)))
json.dump(cases, open('results/eval_cases.json', 'w'), indent=0)
out = 'results/runs.jsonl'
done = set()
if os.path.exists(out):
    for l in open(out): d = json.loads(l); done.add((d['case_id'], d['variant']))
only = sys.argv[1] if len(sys.argv) > 1 else None
n = 0
for c in cases:
    for name, fn in (('v0', run_v0), ('v1', run_v1)):
        if (c['id'], name) in done or (only and c['set'] != only): continue
        try:
            o = fn(c['text'], make_account(c['account_intent'], 0))
        except Exception as e:
            print('ERR', c['id'], name, str(e)[:300], flush=True)
            if 'quota' in str(e).lower() or 'retries' in str(e).lower(): sys.exit(2)
            continue
        o.update(case_id=c['id'], set=c['set'], gold_action=c['gold_action'], intent=c['intent'], text=c['text'])
        open(out, 'a').write(json.dumps(o, ensure_ascii=False) + '\n'); n += 1
        if n % 20 == 0: print(n, c['id'], name, flush=True)
print('finished', n, flush=True)
