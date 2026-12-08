#!/usr/bin/env python3
"""Profile Astrid remote generation tasks from what the Runtime already records.

  prof.py table TASKS.txt [--json OUT]   one row per task: phase seconds (lines "name task_id")
  prof.py requests TASK_ID               HTTP requests to the pod per phase (count, seconds, top endpoints)
  prof.py summary ROWS.json              warm/cold medians and p90 per phase

Needs the Astrid env (. install/env.sh) so `run-astrid` resolves; set ASTRID_HOME to the install folder.
Phases come from data.result.machine.timing (stamps + pod_phases). Pod phases are stamped at the
controller's polls, so each pod phase boundary can be a few seconds late.
"""
import collections, datetime as dt, json, os, re, statistics as st, subprocess, sys

HOME = os.environ.get("ASTRID_HOME", "/home/user/work/recast/install-8")
RUN = os.path.join(HOME, "program/run-astrid")
LOG = os.path.join(HOME, "xdg-state/astrid-runtime/logs/service-pack-host.log")
PHASES = ["admit", "prep", "handoff", "pod_start", "pod_prepare", "align", "run", "finalize",
          "done_to_end", "to_collect", "collect", "release", "tail", "total"]

def show(tid):
    out = subprocess.run([RUN, "tasks", "show", tid, "--json"], capture_output=True, text=True,
                         stdin=subprocess.DEVNULL, timeout=180).stdout
    return json.loads(out)["data"]

def phases(d):
    t = ((d.get("result") or {}).get("machine") or {}).get("timing") or {}
    s, pp = t.get("stamps") or {}, {p["phase"]: p["at"] for p in t.get("pod_phases", [])}
    if not s:
        return None
    c = dt.datetime.fromisoformat(d["created_at"]).timestamp()
    u = dt.datetime.fromisoformat(d["updated_at"]).timestamp()
    g = lambda a, b: round(b - a, 1) if a and b else None
    marks = dict(created=c, claimed=s.get("claimed_at"), prep0=s.get("preparation_started_at"),
                 prep1=s.get("preparation_ended_at"), job0=s.get("job_started_at"),
                 prepare=pp.get("prepare"), align=pp.get("align"), run=pp.get("run"),
                 finalize=pp.get("finalize"), done=pp.get("done"), job1=s.get("job_ended_at"),
                 coll0=s.get("collection_started_at"), coll1=s.get("collection_ended_at"),
                 rel0=s.get("release_started_at"), rel1=s.get("released_at"), updated=u)
    m = marks
    row = dict(admit=g(m["created"], m["claimed"]), prep=g(m["prep0"], m["prep1"]),
               handoff=g(m["prep1"], m["job0"]), pod_start=g(m["job0"], m["prepare"]),
               pod_prepare=g(m["prepare"], m["align"]), align=g(m["align"], m["run"]),
               run=g(m["run"], m["finalize"]), finalize=g(m["finalize"], m["done"]),
               done_to_end=g(m["done"], m["job1"]), to_collect=g(m["job1"], m["coll0"]),
               collect=g(m["coll0"], m["coll1"]), release=g(m["rel0"], m["rel1"]),
               tail=g(m["rel1"], m["updated"]), total=g(m["created"], m["updated"]))
    return row, marks

def table(path, out=None):
    rows = []
    for line in open(path):
        if not line.strip():
            continue
        name, tid = line.split()[:2]
        try:
            d = show(tid)
        except Exception as e:  # noqa: BLE001
            print(f"{name}: unreadable ({e})", file=sys.stderr); continue
        p = phases(d)
        if not p:
            print(f"{name}: {d.get('state')}, no machine timing", file=sys.stderr); continue
        rows.append(dict(name=name, task=tid, state=d["state"], **p[0]))
    print(f"{'name':22}{'state':10}" + "".join(f"{k[:9]:>10}" for k in PHASES))
    for r in rows:
        print(f"{r['name'][:21]:22}{r['state'][:9]:10}" +
              "".join(f"{r[k]:10.0f}" if r[k] is not None else f"{'-':>10}" for k in PHASES))
    if out:
        json.dump(rows, open(out, "w"), indent=1)
    return rows

def summary(path):
    rows = [r for r in json.load(open(path)) if r["state"] == "succeeded"]
    groups = {"warm": [r for r in rows if (r["prep"] or 0) < 60], "cold": [r for r in rows if (r["prep"] or 0) >= 60]}
    print(f"{len(rows)} succeeded: {len(groups['warm'])} warm, {len(groups['cold'])} cold (prep >= 60 s)")
    for k in PHASES:
        cells = []
        for g, rs in groups.items():
            v = sorted(r[k] for r in rs if r[k] is not None)
            cells.append(f"{g} median {st.median(v):6.0f} p90 {v[int(.9 * (len(v) - 1))]:6.0f}" if v else f"{g} -")
        print(f"{k:12} " + "   ".join(cells))
    w = groups["warm"]
    if w:
        print("warm, excluding queue wait: median", round(st.median(r["total"] - r["admit"] for r in w)),
              "s; sampling share", round(st.median(r["run"] / (r["total"] - r["admit"]) for r in w), 2))

STAMP = re.compile(r"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d,\d{3}) HTTP Request: (\w+) (\S+)")

def requests(tid):
    d = show(tid)
    p = phases(d)
    if not p:
        sys.exit("no machine timing for this task")
    _, m = p
    order = [("admit+prep", "created", "prep1"), ("handoff", "prep1", "job0"), ("pod job", "job0", "job1"),
             ("collect", "coll0", "coll1"), ("release", "rel0", "rel1")]
    reqs = []
    for line in open(LOG, errors="replace"):
        x = STAMP.search(line)
        if x:
            at = dt.datetime.strptime(x[1], "%Y-%m-%d %H:%M:%S,%f").replace(tzinfo=dt.timezone.utc).timestamp()
            if m["created"] - 5 <= at <= m["updated"] + 5:
                reqs.append((at, x[2], re.sub(r"^https?://[^/]+", "", x[3]).split("?")[0]))
    for label, a, b in order:
        if not (m.get(a) and m.get(b)):
            continue
        inside = [r for r in reqs if m[a] <= r[0] < m[b]]
        ends = collections.Counter(re.sub(r"/[0-9a-f]{16,}", "/<id>", f"{r[1]} {r[2]}") for r in inside)
        print(f"{label:11} {m[b] - m[a]:7.1f} s  {len(inside):4} requests  " +
              ", ".join(f"{n}x {e}" for e, n in ends.most_common(4)))

if __name__ == "__main__":
    cmd, arg = sys.argv[1], sys.argv[2]
    if cmd == "table":
        table(arg, sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None)
    elif cmd == "summary":
        summary(arg)
    elif cmd == "requests":
        requests(arg)
