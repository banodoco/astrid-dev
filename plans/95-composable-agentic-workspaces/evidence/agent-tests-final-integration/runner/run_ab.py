import subprocess, sys, os, re, json, time, tempfile, shutil, concurrent.futures as cf
REPO="/home/user/final-fix"; PY="/home/user/venv-final/bin/python3"
AB="/home/user/agent-round/ab"; OUT="/home/user/ab-secret/out"; os.makedirs(OUT,exist_ok=True)
ARMS={"A":f"{AB}/arm-A","B":f"{AB}/arm-B"}; SAMPLES=3
CASES=json.load(open("/home/user/ab-secret/cases.json"))     # case -> after|None
AT=[PY,f"{REPO}/scripts/astrid_dev.py","agent-test"]
ENV=dict(os.environ,GIT_CONFIG_COUNT="0")
def log(m): open(f"{OUT}/progress.log","a").write(f"{time.strftime('%H:%M:%S')} {m}\n")
def sh(cmd,inp=None,cwd=REPO,env=None,timeout=1500):
    return subprocess.run(cmd,input=inp,capture_output=True,text=True,cwd=cwd,env=env or ENV,timeout=timeout)
def claude(model,prompt,ck,tools=True):
    home=tempfile.mkdtemp(prefix="iso-home-"); work=tempfile.mkdtemp(prefix="iso-work-")
    env=dict(os.environ,HOME=home,GIT_CONFIG_COUNT="0")
    cmd=["claude","-p","--model",model]+(["--allowedTools","Read","Grep","Glob","--add-dir",ck] if tools else [])
    try:
        for attempt in (1,2):
            r=sh(cmd,inp=prompt,cwd=work,env=env,timeout=1500)
            if r.stdout.strip(): return r.stdout
        return "EMPTY\n"+r.stderr
    finally:
        shutil.rmtree(home,ignore_errors=True); shutil.rmtree(work,ignore_errors=True)
PREFACE=lambda ck:("Note for this run: if a document links to a file in another repository, you can open it. Files of the Otto guidance repository "
 f"at its pinned version are in the checkout at {ck}/_otto-pinned/guidance/<path>, matching URLs of the form "
 "https://github.com/banodoco/otto/blob/<commit>/guidance/<path>. Otherwise follow the instructions below exactly.\n\n")
def path(arm,case,s,kind): return f"{OUT}/{arm}/{case}.s{s}.{kind}.txt"
def actor(job):
    arm,case,s=job; ck=ARMS[arm]; os.makedirs(f"{OUT}/{arm}",exist_ok=True)
    cmd=AT+["prompt",case,"--checkout",ck]; after=CASES[case]
    if after: cmd+=["--upstream-report",path(arm,after,s,"report")]
    p=sh(cmd)
    if p.returncode: open(path(arm,case,s,"report"),"w").write("PROMPT-ERROR\n"+p.stderr); log(f"prompt-error {arm} {case} s{s}"); return
    open(path(arm,case,s,"report"),"w").write(claude("haiku",PREFACE(ck)+p.stdout,ck))
    log(f"actor {arm} {case} s{s}")
def judge(job):
    arm,case,s=job; ck=ARMS[arm]; rep=path(arm,case,s,"report")
    if open(rep).read().startswith(("PROMPT-ERROR","EMPTY")): open(path(arm,case,s,"verdict"),"w").write("NOT-JUDGED: "+open(rep).read()[:40]); return
    p=sh(AT+["judge",case,"--report",rep,"--checkout",ck])
    if p.returncode: open(path(arm,case,s,"verdict"),"w").write("JUDGE-PROMPT-ERROR\n"+p.stderr); return
    open(path(arm,case,s,"verdict"),"w").write(claude("opus",p.stdout,ck))
    log(f"judge {arm} {case} s{s}")
def levels():
    lv={}
    def d(c): return 0 if not CASES[c] else 1+d(CASES[c])
    for c in CASES: lv.setdefault(d(c),[]).append(c)
    return [lv[k] for k in sorted(lv)]
phase=sys.argv[1]
if phase in ("actors","all"):
    for lvl in levels():
        jobs=[(a,c,s) for c in lvl for a in ARMS for s in range(1,SAMPLES+1)]
        with cf.ThreadPoolExecutor(8) as ex: list(ex.map(actor,jobs))
if phase in ("judges","all"):
    jobs=[(a,c,s) for c in CASES for a in ARMS for s in range(1,SAMPLES+1)]
    with cf.ThreadPoolExecutor(6) as ex: list(ex.map(judge,jobs))
log("PHASE DONE "+phase)
