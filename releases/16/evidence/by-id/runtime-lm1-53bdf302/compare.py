from pathlib import Path
source=Path('out/compare.py').read_text().split("cand=data['candidate']")[0].replace('46292327070','46305163874').replace('46205916937','46295979042')
exec(source)
P=Path('out/lm1-53bdf302')
ref=set(Path('astrid-dev/releases/16/evidence/reference-r15/runtime-r15-failing-ids.txt').read_text().splitlines())
rf={n for n,v in data['r15'].items() if v=='failed'}
assert rf==ref and len(ref)==507
cand=data['candidate']; cf={n for n,v in cand.items() if v=='failed'}
for label in ('r15','main'):
 fails={n for n,v in data[label].items() if v=='failed'}
 for kind,ids in [('new',cf-fails),('fixed',{n for n in fails if cand.get(n)=='passed'}),('inherited',cf&fails)]:
  (P/f'{kind}-vs-{label}.txt').write_text(''.join(x+'\n' for x in sorted(ids)))
  print(label,kind,len(ids),sorted(ids) if kind=='new' else '')
missing=[]
for label in ('r15','main'):
 d=data[label]; missing.append(f'{label}: {len(d.keys()-cand.keys())} known unique IDs absent from candidate whole-run inventory')
 for name in sorted(jobs[label]):
  known=set(details[label][name][0]); absent=known-cand.keys(); missing.append(f'  {name}: {len(absent)} of {len(known)} known IDs absent from candidate whole-run inventory')
  missing.extend('    '+x for x in sorted(absent))
missing.append('\nLower bound only: logs do not expose full collected inventories; quiet jobs, skips and deselections obscure IDs.')
(P/'ids-missing-from-candidate.txt').write_text('\n'.join(missing)+'\n')
def counts(finals):
 if not finals:return 'NO-RESULT'
 totals=dict.fromkeys(['passed','failed','errors','skipped','xfailed','deselected'],0)
 for final in finals:
  for num,kind in re.findall(r'(\d+) (passed|failed|errors?|skipped|xfailed|deselected)\b',final): totals['errors' if kind in ('error','errors') else kind]+=int(num)
 return '/'.join(str(v) for v in totals.values())
lines=['| Job | R15 | Candidate | Main | Conclusion differences |','|---|---|---|---|---|']
for name in sorted(set().union(*(x.keys() for x in jobs.values()))):
 cells=[]
 for label in ('r15','candidate','main'):
  j=jobs[label].get(name); cells.append(f'{j["id"]}, {j["conclusion"]}, {counts(details[label][name][1])}' if j else 'MISSING JOB')
 changed=[label for label in ('r15','main') if jobs[label].get(name,{}).get('conclusion')!=jobs['candidate'].get(name,{}).get('conclusion')]
 lines.append('| '+name+' | '+' | '.join(cells)+' | '+(', '.join(changed) if changed else '—')+' |')
 if changed:
  for label in ('r15','candidate','main'):
   f=sorted(n for n,v in details[label].get(name,({},[]))[0].items() if v=='failed')
   lines.append('| ↳ '+label+' failing IDs | '+('<br>'.join(f) if f else 'none observed')+' | | | |')
(P/'per-job.md').write_text('Counts are passed/failed/errors/skipped/xfailed/deselected, summed over pytest final summaries; execution counts, not unique IDs. NO-RESULT means no pytest final summary. Failing IDs are included for jobs with changed conclusions.\n\n'+'\n'.join(lines)+'\n')
for label,d in data.items():print(label,'known',len(d),'fails',sum(v=='failed' for v in d.values()))
for label in data:
 for name in jobs[label]:
  for n,v in details[label][name][0].items():
   if 'test_committed_artifact_manifest_is_current' in n or 'test_live_watchdog_uses_real_handler' in n or 'test_real_custody_spawn_launches' in n: print('SPECIAL',label,name,v,n)
