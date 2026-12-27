import json, glob, sys
sys.path.insert(0, '.')
from astrid.core.generation import templates as T
TAG=T._TAG
def rf(spec,opt=False):
    o=set()
    if isinstance(spec,dict):
        if 'field' in spec: return set() if opt else {spec['field']}
        for k,v in spec.items(): o|=rf(v, opt or (isinstance(v,dict) and v.get('optional') is True))
    elif isinstance(spec,list):
        for v in spec: o|=rf(v,opt)
    return o
def build(doc):
    groups={}; tf={}
    for h in doc['template']['holes']:
        s=h.get('source',{})
        if set(s)=={'shot'}:
            m=TAG.fullmatch(s['shot'])
            if m:
                tags=tuple(sorted(m.group(1).split('|'))); fixed=int(m.group(3)) if m.group(3) is not None else None
                key=(tags,m.group(2),fixed)
                groups[key]=max(groups.get(key,1), int(m.group(5)) if m.group(5) else 1)
        if isinstance(h.get('tag_items'),dict):
            for t,sp in h['tag_items'].items(): tf.setdefault(t,set()).update(rf(sp))
    rows=[]
    for (tags,target,fixed),n in groups.items():
        for k in range(n):
            tag=tags[0]; at=fixed if fixed is not None else k
            row={"use":tag,"media":f"sha256:{'-'.join(tags)}{k}","note":"donor","range":[float(k),float(k)+1.0],"at":at}
            if target is not None: row["for"]=target
            for f in tf.get(tag,()):
                row.setdefault(f, [float(k),float(k)+1.0] if f=="range" else (at if f=="at" else ("guide" if f=="for" else f"x{k}")))
            rows.append(row)
    return rows
def sa(doc):
    a=[]
    for h in doc['template']['holes']:
        if h.get('source')=={'set':h['name']}:
            v={"string":'x',"number":1.0,"integer":1,"boolean":True,"object":{},"array":[]}[h['type']]
            a.append(f"{h['name']}={json.dumps(v)}")
    return a
res={}
for p in sorted(glob.glob('astrid/packs/h3_av/docs/recipes/*.json')):
    d=T.read(p); name='h3:'+d['template']['name']; a=sa(d)
    don={"occurrence":{"shot_id":"synthetic-donor","media":"sha256:occ","range":[0.0,2.0]},"shot":{"inputs":build(d),"line":"donor line"}}
    r={"n_donor_inputs":len(build(d))}
    try: T.fill(d,a,shot=don); r['tagged_donor']='FILLED'
    except Exception as e: r['tagged_donor']=f'REFUSED: {e}'
    try: T.fill(d,a,shot={"occurrence":{"shot_id":"minkhole@05977c5"},"shot":{"inputs":[]}}); r['untagged_donor']='FILLED'
    except Exception as e: r['untagged_donor']=f'REFUSED: {e}'
    res[name]=r
filled=[k for k,v in res.items() if v['tagged_donor']=='FILLED']
ref=[k for k,v in res.items() if v['untagged_donor']!='FILLED']
out={"summary":{"base":"astrid-agent release/19/plan-126 0c00e8ff","recipes":len(res),
   "tagged_donor_filled":len(filled),"tagged_donor_refused":[k for k in res if k not in filled],
   "untagged_donor_filled":[k for k,v in res.items() if v['untagged_donor']=='FILLED'],
   "untagged_donor_refused_count":len(ref),
   "untagged_donor_all_name_tag":all('missing tagged input' in res[k]['untagged_donor'] for k in ref)},
   "per_recipe":res}
open('/tmp/r18tags_out.json','w').write(json.dumps(out,indent=1))
print(json.dumps(out['summary'],indent=1))
for k,v in res.items():
    if v['tagged_donor']!='FILLED': print('  ',k,v['tagged_donor'])
