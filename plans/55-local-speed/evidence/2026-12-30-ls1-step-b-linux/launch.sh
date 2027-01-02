#!/usr/bin/env bash
# LS-1 step (b) Linux launch chain, throwaway. Detached; survives this session.
#
# Hardened per LS-1(b): per-facet redirect files hit ENOSYS on this host, so all
# output appends to ONE log via `exec`. Re-hardened 2026-12-31T01:30Z after the
# 01:10Z chain died with "Modal compute credentials unavailable" on the facet
# steps (transient aws secretsmanager fetch failure inside omp-modal-python);
# each step now retries up to 3 times and the credential fetch is probed first.
set -u
cd /home/ec2-user/ls1b-scratch || exit 1
exec >>/home/ec2-user/ls1b-scratch/chain.log 2>&1

echo "=== chain start $(date -u +%FT%TZ) pid=$$ ==="

AWS_BIN=/home/ec2-user/.local/opt/omp-aws-cli/aws
[ -x "$AWS_BIN" ] || AWS_BIN=/snap/bin/aws

cred_probe() {
  local n=0
  while [ $n -lt 5 ]; do
    if "$AWS_BIN" secretsmanager get-secret-value --region us-east-1 \
         --secret-id omp/mycelial/providers --query SecretString --output text \
         >"$PWD/.cred-probe.out" 2>&1; then
      echo "--- credential probe ok (attempt $((n+1))) ---"; return 0
    fi
    n=$((n+1)); sleep 5
  done
  echo "--- credential probe EXHAUSTED ---"; return 1
}

run_step() {
  local name="$1"; shift
  local attempt rc
  for attempt in 1 2 3; do
    echo "--- step $name (attempt $attempt): $* ---"
    cred_probe || true
    "$@"
    rc=$?
    echo "--- step $name attempt=$attempt exit=$rc ---"
    [ $rc -eq 0 ] && return 0
    sleep 10
  done
  echo "--- step $name FAILED after 3 attempts ---"
  return 0
}

run_step preflight omp-modal-python modal-runner.py --preflight-only
# 20 warm jobs per cell: with the per-job seed fixed (as in the 2026-12-31 run) ComfyUI
# serves every job from its node cache in ~0.00 s, so the seed now varies per caller and
# each job is a real SD 1.5 generation (~7.7 s at 768x768 on a T4).
run_step image omp-modal-python modal-runner.py --facet image --out raw/image.json --jobs-per-cell 20
# The video facet's real job is ~310 s of T4 (ComfyUI: "Prompt executed in 306.35 seconds"),
# so 20 jobs/cell would be ~6.9 h (~USD 4.1) — over the ~USD 3 per-run sub-cap and the
# function's timeout. n=2 is what fits one container: warm-up 310 s + 4 cells x 2 x 310 s
# = 2 790 s of the 4 160 s driver deadline; n=20 needs a cheaper workflow or a bigger budget.
run_step video omp-modal-python modal-runner.py --facet video --out raw/video.json --jobs-per-cell 2
run_step image2 omp-modal-python modal-runner.py --facet image --out raw/image2.json --jobs-per-cell 20

echo "=== chain done $(date -u +%FT%TZ) ==="
