"""Count the project's catalog rows through the generated client (Plan 80 IP-6).

The Linux ext4 half's ``scripts/catalog_counts.py`` with one change: the agent
checkout comes from ``IP6_AGENT`` instead of a hard-coded Linux path.
"""
import json, os, sys
sys.path.insert(0, os.environ["IP6_AGENT"])
from astrid.sdk.client import AstridClient
from astrid.sdk.pagination import paged_rows

project = os.environ["PROJ"]
with AstridClient.open_from_launcher(start_pack_host=False, client_name="ip6-count") as c:
    t = c._remote._transport
    objs, cursor = [], None
    while True:
        page, cursor = t.list_project_objects(project, cursor=cursor, limit=200)
        objs += page
        if not cursor:
            break
    gens = paged_rows(t.list_generations, project) or []
    variants = []
    for g in gens:
        variants += paged_rows(t.list_variants, g["generation_id"]) or []
print(json.dumps({
    "objects": len(objs),
    "generations": len(gens),
    "variants": len(variants),
    "object_ids": sorted(o.object_id if hasattr(o, "object_id") else o["object_id"] for o in objs),
}, indent=2))
