export IP6_RUNTIME=/home/ec2-user/astrid/ip6-runtime
export IP6_AGENT=/home/ec2-user/astrid/ip6-agent
export IP6_SCRATCH=/home/ec2-user/astrid/ip6-proof/scratch
export PY=/home/ec2-user/astrid/astrid-agent.env/venv/bin/python
export PYTHONPATH="$IP6_RUNTIME:$IP6_AGENT"
conn() { python3 -c "import json;print(json.load(open('$IP6_SCRATCH/connection.json'))['$1'])"; }
export ASTRID_TIMELINE_EVAL_ENDPOINT="$(conn endpoint)"
export ASTRID_TIMELINE_EVAL_CREDENTIAL="$(conn credential_file)"
export ASTRID_TIMELINE_EVAL_REALM_ID="$(conn realm_id)"
export ASTRID_TIMELINE_EVAL_ACTOR_ID="owner"
export PROJ=807309772396449a9e0861beede47ab3
