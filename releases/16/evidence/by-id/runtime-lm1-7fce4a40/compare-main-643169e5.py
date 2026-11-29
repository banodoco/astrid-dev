from pathlib import Path
source = Path('out/compare.py').read_text().split("cand=data['candidate']")[0].replace("'main':46205916937", "'main':46295979042")
exec(source)
ref=set(Path('astrid-dev/releases/16/evidence/reference-r15/runtime-r15-failing-ids.txt').read_text().splitlines())
assert {n for n,v in data['r15'].items() if v=='failed'}==ref and len(ref)==507
cand=data['candidate']; main=data['main']
cf={n for n,v in cand.items() if v=='failed'}; mf={n for n,v in main.items() if v=='failed'}
sets={'new':cf-mf,'fixed':{n for n in mf if cand.get(n)=='passed'},'inherited':cf&mf}
for kind,ids in sets.items(): (P/f'{kind}-vs-main-643169e5.txt').write_text(''.join(x+'\n' for x in sorted(ids)))
def counts(finals):
 if not finals:return 'NO-RESULT'
 totals=dict.fromkeys(['passed','failed','errors','skipped','xfailed','deselected'],0)
 for final in finals:
  for num,kind in re.findall(r'(\d+) (passed|failed|errors?|skipped|xfailed|deselected)\b',final): totals['errors' if kind in ('error','errors') else kind]+=int(num)
 return '/'.join(str(v) for v in totals.values())
lines=['| Job | Candidate: job ID, conclusion, counts | Main 643169e5: job ID, conclusion, counts |','|---|---|---|']
for name in sorted(set(jobs['candidate'])|set(jobs['main'])):
 cells=[]
 for label in ('candidate','main'):
  j=jobs[label].get(name)
  cells.append(f'{j["id"]}, {j["conclusion"]}, {counts(details[label][name][1])}' if j else 'MISSING JOB')
 lines.append('| '+name+' | '+' | '.join(cells)+' |')
print('known',len(cand),len(main),'failures',len(cf),len(mf),'sets', {k:len(v) for k,v in sets.items()})
print('new',sorted(sets['new']),'fixed',sorted(sets['fixed']))
for n in sorted(mf):
 if 'artifact_manifest' in n or 'watchdog' in n: print('MATCH',n)
Path('/tmp/q9-table').write_text('\n'.join(lines)+'\n')
