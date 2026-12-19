"""Read-only lane planning across releases."""
import json

from records import lane_brief_files, lane_proposals


def run(root, args):
    rows = []
    for item in [*lane_brief_files(root).values(), *lane_proposals(root)]:
        if args.target_release is not None and args.target_release not in item["target_releases"]:
            continue
        if args.release is not None and args.release not in item["releases"]:
            continue
        rows.append({
            "lane": item["lane"],
            "state": item["state"],
            "target_releases": item["target_releases"],
            "releases": item["releases"],
            "path": item["path"],
        })
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        print("| Lane | State | Target releases | Assigned releases |")
        print("| --- | --- | --- | --- |")
        for row in rows:
            targets = ", ".join(map(str, row["target_releases"])) or "—"
            assigned = ", ".join(map(str, row["releases"])) or "—"
            print(f"| [{row['lane']}]({row['path']}) | {row['state']} | {targets} | {assigned} |")
    return 0
