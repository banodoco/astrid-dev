import importlib.util,json,re
from pathlib import Path
P=Path('out'); spec=importlib.util.spec_from_file_location('baseline_diff','astrid-dev/env/baseline-diff.py'); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
runs={'candidate':46292327070,'r15':45534428426,'main':46205916937}; data={}; jobs={}; details={}
for label,rid in runs.items():
 data[label]={}; jobs[label]={}; details[label]={}
 for j in json.load(open(f'/tmp/q9-jobs-{rid}.json'))['jobs']:
  name=j['name']; jobs[label][name]=j; path=P/'logs'/f'{rid}-{j["id"]}.log'; d={}; finals=[]
  if path.exists():
   lines=[m._STAMP.sub('',x).strip() for x in path.read_text(errors='replace').splitlines()]; segments,problems=m._top_level_runs(lines); finals=[lines[x[2]] for x in segments]
   try: d=m.parse([str(path)])
   except m.TruncatedLog: pass
  details[label][name]=(d,finals)
  for n,v in d.items():
   if data[label].get(n)!='failed':data[label][n]=v
cand=data['candidate']; cf={n for n,v in cand.items() if v=='failed'}
ref=set(Path('astrid-dev/releases/16/evidence/reference-r15/runtime-r15-failing-ids.txt').read_text().splitlines()); rf={n for n,v in data['r15'].items() if v=='failed'}
assert rf==ref and len(ref)==507
for label in ('r15','main'):
 d=data[label]; fails={n for n,v in d.items() if v=='failed'}
 for kind,ids in [('new',cf-fails),('fixed',{n for n in fails if cand.get(n)=='passed'}),('inherited',cf&fails)]:
  (P/f'{kind}-vs-{label}.txt').write_text(''.join(x+'\n' for x in sorted(ids)))
missing=[]
for label in ('r15','main'):
 d=data[label]; missing.append(f'{label}: {len(d.keys()-cand.keys())} known unique IDs absent from candidate whole-run inventory')
 for name in sorted(jobs[label]):
  known=set(details[label][name][0]); absent=known-cand.keys(); missing.append(f'  {name}: {len(absent)} of {len(known)} known IDs absent from candidate whole-run inventory')
  missing.extend('    '+x for x in sorted(absent))
missing.append('\nLIMITATION: Only IDs exposed by -rA summary rows (plus failed subtests) are available; quiet pytest logs and skips/deselections do not expose full ID inventories. Zero known missing does not prove zero missing. See README.')
(P/'ids-missing-from-candidate.txt').write_text('\n'.join(missing)+'\n')
def counts(finals):
 if not finals:return 'NO-RESULT'
 totals=dict.fromkeys(['passed','failed','errors','skipped','xfailed','deselected'],0)
 for final in finals:
  for num,kind in re.findall(r'(\d+) (passed|failed|errors?|skipped|xfailed|deselected)\b',final):
   totals['errors' if kind in ('error','errors') else kind]+=int(num)
 return '/'.join(str(v) for v in totals.values())
lines=['| Job | R15: job ID, conclusion, counts | Candidate: job ID, conclusion, counts | Main: job ID, conclusion, counts |','|---|---|---|---|']
for name in sorted(set().union(*(x.keys() for x in jobs.values()))):
 cells=[]
 for label in ('r15','candidate','main'):
  j=jobs[label].get(name)
  if not j: cells.append('MISSING JOB');continue
  c=counts(details[label][name][1]);cells.append(f'{j["id"]}, {j["conclusion"]}, {c}')
 flag=' **CONCLUSION CHANGED vs R15**' if jobs['r15'].get(name,{}).get('conclusion')!=jobs['candidate'].get(name,{}).get('conclusion') else ''
 lines.append('| '+name+flag+' | '+' | '.join(cells)+' |')
(P/'per-job.md').write_text('Counts are passed/failed/errors/skipped/xfailed/deselected, summed over pytest final summaries in that job. NO-RESULT means no pytest final summary; skipped jobs likewise have no pytest result. Counts are executions, not unique IDs.\n\n'+'\n'.join(lines)+'\n')
for label,d in data.items():print(label,'known IDs',len(d),'failing',sum(v=='failed' for v in d.values()))
