#!/usr/bin/env bash
# Plan 80 IP-6 — Linux ext4 half, one ordered pass over a fresh store.
# Prereq: stack_up.py running (RUNTIME_MAX_OBJECT_BYTES=200000, authoring_profile=astrid, door open).
set -u
cd /home/ec2-user/astrid/ip6-proof
EV=/home/ec2-user/astrid/astrid-dev/plans/80-use-media-in-place/evidence/2026-12-29-ip6-linux-ext4
RAW=$EV/raw
rm -rf "$RAW"; mkdir -p "$RAW"

conn() { python3 -c "import json;print(json.load(open('scratch/connection.json'))['$1'])"; }
export IP6_RUNTIME=/home/ec2-user/astrid/ip6-runtime
export IP6_AGENT=/home/ec2-user/astrid/ip6-agent
export IP6_SCRATCH=/home/ec2-user/astrid/ip6-proof/scratch
export PY=/home/ec2-user/astrid/astrid-agent.env/venv/bin/python
export PYTHONPATH="$IP6_RUNTIME:$IP6_AGENT"
export ASTRID_TIMELINE_EVAL_ENDPOINT="$(conn endpoint)"
export ASTRID_TIMELINE_EVAL_CREDENTIAL="$(conn credential_file)"
export ASTRID_TIMELINE_EVAL_REALM_ID="$(conn realm_id)"
export ASTRID_TIMELINE_EVAL_ACTOR_ID="owner"
CAS=scratch/realm/cas
alloc() { [ -d "$CAS" ] && du -s --block-size=1 "$CAS" | cut -f1 || echo 0; }
snapshot() { find media -type f -print0 | sort -z | xargs -0 sha256sum; find media -type f -printf '%T@ %p\n' | sort -k2; }

# --- 00 revisions -----------------------------------------------------------
{
  echo "\$ git -C $IP6_RUNTIME rev-parse HEAD"; git -C "$IP6_RUNTIME" rev-parse HEAD
  echo "\$ git -C $IP6_AGENT rev-parse HEAD";  git -C "$IP6_AGENT" rev-parse HEAD
  echo "\$ df -T /"; df -T / | tail -1
  echo "# RUNTIME_MAX_OBJECT_BYTES=200000 (lowered for this proof)"
  echo; cat scratch/connection.json
} > "$RAW/00-revisions.txt" 2>&1

# --- 01 project -------------------------------------------------------------
$PY -m astrid projects create ip6-linux --name "IP-6 Linux ext4 proof" --select --json > "$RAW/01-project-create.json" 2>&1
PROJ=$(python3 -c "import json;print(json.load(open('$RAW/01-project-create.json'))['data']['project']['project_id'])")
export PROJ
echo "project_id=$PROJ" > "$RAW/02-project-id.txt"

# --- fixtures --------------------------------------------------------------
{
  echo "\$ find media -type f -printf '%s %p\\n' | sort -k2"
  find media -type f -printf '%s %p\n' | sort -k2
} > "$RAW/03-fixtures.txt" 2>&1
snapshot > "$RAW/04-fixtures-before.txt" 2>&1

# --- CASE 1: one folder, one pass ------------------------------------------
{ echo "store_allocated_before_bytes=$(alloc)"; echo "store_apparent_before_bytes=$(du -s --apparent-size --block-size=1 "$CAS" 2>/dev/null | cut -f1)"; } > "$RAW/05-import-store.txt"
S=$(date +%s.%N)
$PY -m astrid media import media --project "$PROJ" --json > "$RAW/06-import-folder.json" 2> "$RAW/06-import-folder.err"
RC=$?; E=$(date +%s.%N)
{ echo "rc=$RC"; echo "elapsed_seconds=$(echo "$E-$S" | bc)"
  echo "store_allocated_after_bytes=$(alloc)"
  echo "store_apparent_after_bytes=$(du -s --apparent-size --block-size=1 "$CAS" 2>/dev/null | cut -f1)"; } >> "$RAW/05-import-store.txt"

{ echo "# CAS objects: apparent and allocated (st_blocks*512) bytes"
  for f in $(find "$CAS" -type f | sort); do
    printf '%s apparent=%s allocated=%s\n' "$(basename "$f")" "$(stat -c '%s' "$f")" "$(( $(stat -c '%b' "$f") * 512 ))"
  done
  echo "total_allocated_bytes=$(alloc)" ; } > "$RAW/07-store-objects.txt" 2>&1

snapshot > "$RAW/08-fixtures-after-import.txt" 2>&1

# --- clone refusal (typed) --------------------------------------------------
IP6_SOURCE=media/a/clip.mp4 $PY clone_probe.py > "$RAW/09-clone-refusal.json" 2>&1

# --- catalogue after import -------------------------------------------------
$PY catalog_counts.py > "$RAW/10-catalog-after-import.json" 2>&1

# --- CASE 2: place the returned ids in one commit ---------------------------
VA=$(python3 -c "import json;print([r['variant_id'] for r in json.load(open('$RAW/06-import-folder.json'))['data'] if r.get('path')=='a/clip.mp4'][0])")
VB=$(python3 -c "import json;print([r['variant_id'] for r in json.load(open('$RAW/06-import-folder.json'))['data'] if r.get('path')=='b/clip.mp4'][0])")
{ echo "variant_a=$VA"; echo "variant_b=$VB"; } > "$RAW/11-variant-handles.txt"
$PY -m astrid timelines create --project "$PROJ" --name "IP-6 proof film" --json > "$RAW/12-timeline-create.json" 2>&1
TL=$(python3 -c "import json;print(json.load(open('$RAW/12-timeline-create.json'))['data']['timeline_id'])")
echo "timeline_id=$TL" >> "$RAW/11-variant-handles.txt"
cat > ops.json <<EOF
{"operations":[
 {"op":"add","source":"variant:$VA","at":0,"hold":2,"track":"V1","id":"a"},
 {"op":"add","source":"variant:$VB","at":2,"hold":2,"track":"V1","id":"b"}
]}
EOF
cp ops.json "$RAW/13-operations.json"
$PY catalog_counts.py > "$RAW/14-catalog-before-placement.json" 2>&1
{ echo "store_allocated_before_placement_bytes=$(alloc)"
  echo "# staging trees before placement"; find scratch/realm/staging -type f | sort
  echo "# media (source) tree before placement"; find media -type f | sort; } > "$RAW/15-before-placement.txt" 2>&1
S=$(date +%s.%N)
$PY -m astrid timelines edit "$TL" --project "$PROJ" --operations ops.json --json > "$RAW/16-place.json" 2> "$RAW/16-place.err"
RC=$?; E=$(date +%s.%N)
{ echo "rc=$RC"; echo "elapsed_seconds=$(echo "$E-$S" | bc)"
  echo "store_allocated_after_placement_bytes=$(alloc)"; } > "$RAW/16-place.time.txt"
$PY catalog_counts.py > "$RAW/17-catalog-after-placement.json" 2>&1
{ echo "store_allocated_after_placement_bytes=$(alloc)"
  echo "# staging trees after placement"; find scratch/realm/staging -type f | sort
  echo "# media (source) tree after placement"; find media -type f | sort; } > "$RAW/18-after-placement.txt" 2>&1

# --- reopen and play --------------------------------------------------------
$PY -m astrid timelines show "$TL" --project "$PROJ" --json > "$RAW/19-reopen-show.json" 2> "$RAW/19-reopen-show.err"
python3 - "$RAW/19-reopen-show.json" "$CAS" > "$RAW/20-play-decode.txt" 2>&1 <<'PY'
import json, subprocess, sys
from pathlib import Path
show = json.load(open(sys.argv[1]))["data"]; cas = Path(sys.argv[2])
print("# clips the reopened timeline holds")
for clip in show.get("clips", []):
    f = clip.get("authored_fields") or {}
    print(json.dumps({"clip_id": f.get("id"), "track": f.get("track"), "at": f.get("at"),
                      "hold": f.get("hold"), "asset_id": clip.get("asset_id"),
                      "source_object_id": clip.get("source_object_id")}))
print()
for obj in sorted({(c.get("source_object_id") or c.get("content_digest")) for c in show.get("clips", [])}):
    d = obj.split(":")[1]; path = cas / "sha256" / d[:2] / d[2:]
    print(f"# play check: {obj}  file={path}  exists={path.is_file()}")
    print("  " + subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,codec_name,width,height",
        "-of","json",str(path)],capture_output=True,text=True).stdout.strip().replace("\n","\n  "))
    dec = subprocess.run(["ffmpeg","-v","error","-i",str(path),"-frames:v","1","-f","null","-"],capture_output=True,text=True)
    print(f"  decode_frames_rc={dec.returncode} stderr={dec.stderr.strip()[:200]}\n")
PY

# --- reimport: no new catalog rows -----------------------------------------
$PY catalog_counts.py > "$RAW/21-catalog-before-reimport.json" 2>&1
S=$(date +%s.%N)
$PY -m astrid media import media --project "$PROJ" --json > "$RAW/22-reimport.json" 2> "$RAW/22-reimport.err"
RC=$?; E=$(date +%s.%N)
{ echo "rc=$RC"; echo "elapsed_seconds=$(echo "$E-$S" | bc)"; echo "store_allocated_after_reimport_bytes=$(alloc)"; } > "$RAW/22-reimport.time.txt"
$PY catalog_counts.py > "$RAW/23-catalog-after-reimport.json" 2>&1

# --- CASE 6: single-file fields, import_file, non-placeable ----------------
S=$(date +%s.%N)
$PY -m astrid media import media/sub/clip.mp4 --project "$PROJ" --json > "$RAW/24-single-file.json" 2> "$RAW/24-single-file.err"
RC=$?; E=$(date +%s.%N)
{ echo "rc=$RC"; echo "elapsed_seconds=$(echo "$E-$S" | bc)"; } > "$RAW/24-single-file.time.txt"
$PY -m astrid media import media/notes.txt --project "$PROJ" --json > "$RAW/25-single-nonmedia.json" 2> "$RAW/25-single-nonmedia.err"
$PY - > "$RAW/26-import-file.txt" 2>&1 <<'PY'
import json, os, sys
from pathlib import Path
sys.path.insert(0, "/home/ec2-user/astrid/ip6-agent")
from astrid.sdk.client import AstridClient
with AstridClient.open_from_launcher(start_pack_host=False, client_name="ip6-import-file") as c:
    r = c.media.import_file(project=os.environ["PROJ"], path=Path("media/b/clip.mp4"))
    print("# RemoteMedia.import_file(media/b/clip.mp4) — today's object import, unchanged")
    print(json.dumps({"ok": r.ok, "data": dict(r.data) if r.data else None,
                      "error": r.error.as_dict() if r.error else None}, indent=2, default=str))
PY

# --- CASE 7: Windows copy-path quotes --------------------------------------
ABS="$PWD/media/b/clip.mp4"
echo "\$ astrid media import '\"$ABS\"' --project $PROJ --json   (quotes are the Windows Copy-as-path pair)" > "$RAW/27-windows-quotes.cmd.txt"
$PY -m astrid media import "\"$ABS\"" --project "$PROJ" --json > "$RAW/27-windows-quotes.json" 2> "$RAW/27-windows-quotes.err"

# --- door refusal -----------------------------------------------------------
DOOR=$(conn door_endpoint)
{
  echo "\$ curl -X POST $DOOR/api/runtime/v1/projects/$PROJ/media-imports/clones  (Origin: https://astrid.haus)"
  curl -s -w '\nHTTP %{http_code}\n' -X POST "$DOOR/api/runtime/v1/projects/$PROJ/media-imports/clones" \
    -H "Origin: https://astrid.haus" -H 'Content-Type: application/json' \
    -d '{"path":"'"$PWD"'/media/a/clip.mp4","identity":{"dev":1,"ino":1,"size":69763,"mtime_ns":1},"media_type":"video/mp4"}'
  echo "\$ curl $DOOR/api/runtime/v1/realm  (an allowed route, same door)"
  curl -s -w '\nHTTP %{http_code}\n' "$DOOR/api/runtime/v1/realm" -H "Origin: https://astrid.haus" | head -c 400
} > "$RAW/28-door-refusal.txt" 2>&1

echo "run_all: project=$PROJ timeline=$TL"
