import subprocess, sys, os, re, json, time, concurrent.futures as cf
REPO="/home/user/final-851"; CK="/home/user/agent-round/checkout-links"; OUT="/home/user/agent-round/out-links"
PY="/home/user/venv-final/bin/python3"; AT=[PY,f"{REPO}/scripts/astrid_dev.py","agent-test"]
os.makedirs(OUT,exist_ok=True)
CASES=json.load(open("/home/user/agent-round/cases-links.json"))   # {case: after|None}
def sh(cmd,inp=None,cwd=REPO,timeout=900):
    return subprocess.run(cmd,input=inp,capture_output=True,text=True,cwd=cwd,timeout=timeout)
def log(m):
    open(f"{OUT}/progress.log","a").write(f"{time.strftime('%H:%M:%S')} {m}\n")
PREFACE=("Note for this run: the documents link to the Otto guidance repository, at URLs of the form "
 "https://github.com/banodoco/otto/blob/bbe784cb4bbfe2d482dd6fb349e39f7d01c3b82e/guidance/<path>. You can open those links. "
 "The pinned files are in the checkout at "+CK+"/_otto-pinned/guidance/<path>; read them whenever a document links to one. "
 "Otherwise follow the instructions below exactly.\n\n")
def actor(case):
    after=CASES[case]; cmd=AT+["prompt",case,"--checkout",CK]
    if after: cmd+=["--upstream-report",f"{OUT}/{after}.report.md"]
    p=sh(cmd)
    if p.returncode: open(f"{OUT}/{case}.report.md","w").write("PROMPT-ERROR\n"+p.stderr); return
    open(f"{OUT}/{case}.prompt.txt","w").write(p.stdout)
    r=sh(["claude","-p","--model","haiku","--allowedTools","Read","Grep","Glob","--add-dir",CK],inp=PREFACE+p.stdout,cwd="/home/user/agent-round",timeout=1200)
    open(f"{OUT}/{case}.report.md","w").write(r.stdout if r.stdout.strip() else "EMPTY\n"+r.stderr)
    log(f"actor done {case}")
def judge(case):
    rep=f"{OUT}/{case}.report.md"
    p=sh(AT+["judge",case,"--report",rep,"--checkout",CK])
    if p.returncode: open(f"{OUT}/{case}.verdict.md","w").write("JUDGE-PROMPT-ERROR\n"+p.stderr); return
    r=sh(["claude","-p","--model","opus"],inp=p.stdout,cwd="/home/user/agent-round",timeout=1200)
    open(f"{OUT}/{case}.verdict.md","w").write(r.stdout if r.stdout.strip() else "EMPTY\n"+r.stderr)
    log(f"judge done {case}")
done=set()
def ready(c): return CASES[c] is None or CASES[c] in done
phase=sys.argv[1] if len(sys.argv)>1 else "all"
if phase in ("all","actors"):
    pending=set(CASES); 
    with cf.ThreadPoolExecutor(6) as ex:
        futs={}
        while pending or futs:
            for c in [c for c in sorted(pending) if ready(c)]:
                pending.discard(c); futs[ex.submit(actor,c)]=c
            if not futs: break
            d,_=cf.wait(list(futs),return_when=cf.FIRST_COMPLETED)
            for f in d: done.add(futs.pop(f))
if phase in ("all","judges"):
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(judge,sorted(CASES)))
log("ROUND COMPLETE")
