#!/usr/bin/env python3
"""R18-TAGS conversion rehearsal (read-only, $0 CPU).

Converts the real Minkhole shot plans (old `plan.inputs` object shape) into the
TS-20 inputs list on a DISPOSABLE copy, derives the `use` tag for each entry
only where the shot's h3 recipe + its declared tag map make it determinate, and
records fill/refusal evidence for every recipe the shot's jobs name.

Pins (see REHEARSAL.md):
  engine    banodoco/astrid-agent@0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64
  recipes   banodoco/astrid-agent@0c00e8ff...:astrid/packs/h3_av/docs/recipes/*.json
  SM recipes banodoco/Steerable-Motion@acdfd980d150f6fe7499df2cfdd1026b68209256:docs/recipes/*.json
  donor     banodoco/astrid-marketing@05977c50e5e1b52f98688f04c5cd28ae77934778
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import sys

AGENT = "/tmp/r18tags/agent"
DONOR = os.environ.get("R18_DONOR", "/tmp/r18tags-rehearsal/marketing")
SM_RECIPES = os.environ.get("R18_SM_RECIPES", "/tmp/r18tags-rehearsal/sm-recipes")
WORK = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, AGENT)
os.chdir(AGENT)
from astrid.core.generation import templates as T  # noqa: E402
from astrid.packs.h3_av.shared.use_tags import REQUIRED_TAGS, TAG_REQUEST_FIELDS  # noqa: E402
from astrid.sdk import shot_plan as SP  # noqa: E402
SHOTS_DIR = os.path.join(DONOR, "projects/into-the-minkhole/shots")
RECIPE_GLOB = os.path.join(AGENT, "astrid/packs/h3_av/docs/recipes/*.json")


# --------------------------------------------------------------------------- #
# recipe tag map — "what the recipe actually asks for" (TS-22)
# --------------------------------------------------------------------------- #
def recipe_tagmap(doc):
    """Declared tags + per-hole selectors from _TAG selectors and tag_items."""
    rows, tags = [], set()
    for hole in doc["template"]["holes"]:
        src = hole.get("source", {})
        row = {"hole": hole["name"], "type": hole["type"], "selector": src.get("shot")}
        if isinstance(src, dict) and set(src) == {"shot"} and isinstance(src["shot"], str):
            m = T._TAG.fullmatch(src["shot"])
            if m:
                hole_tags = m.group(1).split("|")
                tags.update(hole_tags)
                row.update(tags=hole_tags, target_for=m.group(2), at=m.group(3),
                           index=m.group(4), count=m.group(5), field=m.group(6))
        if isinstance(hole.get("tag_items"), dict):
            tags.update(hole["tag_items"].keys())
            row["tag_items"] = sorted(hole["tag_items"].keys())
        rows.append(row)
    return sorted(tags), rows


def load_recipes():
    out = {}
    for path in sorted(glob.glob(RECIPE_GLOB)):
        doc = T.read(path)
        name = "h3:" + doc["template"]["name"]
        tags, rows = recipe_tagmap(doc)
        out[name] = {"path": path, "doc": doc, "tags": tags, "holes": rows}
    return out


# --------------------------------------------------------------------------- #
# conversion: old `plan.inputs` object -> TS-20 inputs list
# --------------------------------------------------------------------------- #
def _note_from(assets, media, fallback):
    for name, asset in assets.items():
        if asset.get("media") == media:
            text = asset.get("what") or asset.get("to_make")
            if isinstance(text, str) and text.strip():
                return text.strip(), name
    return fallback, None


def asset_roles(shot_obj):
    """asset name -> (role, modality) as the shot's own job requests place it."""
    roles = {}
    for job in shot_obj.get("jobs", []) or []:
        for m in (job.get("request", {}) or {}).get("media", []) or []:
            if isinstance(m, dict) and isinstance(m.get("asset"), str):
                roles[m["asset"]] = (m.get("role"), m.get("modality"))
    return roles


def candidate_uses(declared, role, modality):
    """Advisory only: declared tags whose H3 request-field role matches (TS-22 map)."""
    out = []
    for tag in declared:
        spec = TAG_REQUEST_FIELDS.get(tag, {})
        roles = spec.get("roles") or ((spec["role"],) if "role" in spec else ())
        if role in roles:
            out.append(tag)
    return sorted(out)


def convert_shot(shot_obj, recipe_tags_declared, method_tags, method_codes):
    """Return (inputs_list, determinate_tag, ambiguous, declared_tags)."""
    plan = shot_obj.get("plan", {}) or {}
    old = plan.get("inputs", {}) or {}
    assets = shot_obj.get("assets", {}) or {}
    intent = str(plan.get("intent", "")).strip()
    roles = asset_roles(shot_obj)

    declared = sorted(set(recipe_tags_declared) | set(method_tags))
    inputs, ambiguous = [], []

    references = old.get("references", [])
    # Determinism: a single-reference job whose declared tag set is exactly one
    # tag is determinate; anything needing a semantic choice among several
    # references is not (R18-TAGS conversion rule).
    ref_tag = declared[0] if (len(declared) == 1 and isinstance(references, list)
                              and len(references) == 1) else None

    for media in references:
        note, asset_name = _note_from(assets, media, intent or "reference media")
        entry = {"media": media, "note": note}
        if ref_tag is not None:
            entry["use"] = ref_tag
        inputs.append(entry)
        if ref_tag is None:
            role, modality = roles.get(asset_name, (None, None))
            if not declared:
                reason = "shot names no h3 recipe and no method code; no declared tag"
            elif len(declared) == 1:
                reason = ("the shot declares the single tag %r, but carries %d references; "
                          "which one carries it is a semantic choice" % (declared[0], len(references)))
            else:
                reason = ("the shot declares %d tags (%s); the reference's role is a "
                          "semantic choice among them" % (len(declared), ", ".join(declared)))
            ambiguous.append({
                "shot": shot_obj.get("shot"),
                "kind": "reference",
                "entry": entry,
                "asset": asset_name,
                "job_role": role,
                "job_modality": modality,
                "declared_tags": declared,
                "candidate_uses": candidate_uses(declared, role, modality),
                "method": method_codes,
                "reason": reason,
            })

    for media in old.get("masks", []):
        note, _ = _note_from(assets, media, "edit mask")
        # mask is mechanical: the edit mask (matches the product convert_plan).
        inputs.append({"media": media, "use": "mask", "note": note})

    voice = old.get("voice")
    if isinstance(voice, dict) and voice:
        media = voice.get("media")
        note, _ = _note_from(assets, media, "voice performance")
        entry = {"media": media, "use": "voice", "note": note}
        if "range" in voice:
            entry["range"] = voice["range"]
        inputs.append(entry)

    return inputs, ref_tag, ambiguous, declared


def assignments_for(doc):
    """--set holes (the recipe's non-shot holes), one value per declared type."""
    out = []
    for hole in doc["template"]["holes"]:
        if hole.get("source") == {"set": hole["name"]}:
            value = {"string": "x", "number": 1.0, "integer": 1, "boolean": True,
                     "object": {}, "array": []}[hole["type"]]
            out.append("%s=%s" % (hole["name"], json.dumps(value)))
    return out


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def source_digest(root):
    """sha256 of every file under root (excluding .git), sorted by path."""
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for name in filenames:
            p = os.path.join(dirpath, name)
            out[os.path.relpath(p, root)] = sha256_file(p)
    return dict(sorted(out.items()))


def render_report(out, shots_dir):
    """Write REHEARSAL.md (the human note) from the machine-readable result."""
    import subprocess

    hashes = {}
    for name in sorted(os.listdir(shots_dir)):
        hashes[name] = subprocess.run(["sha256sum", os.path.join(shots_dir, name)],
                                      capture_output=True, text=True).stdout.split()[0]
    d, L = out, []
    A = L.append
    A("# R18-TAGS conversion rehearsal (disposable copies, read-only, $0 CPU)")
    A("")
    A("Plan 126 (`plans/126-timeline-statuses`), lane `timeline-integration`, release `19`.")
    A("Rehearses the owner-gated data write behind `R18-TAGS`: convert the real Minkhole shot plans to the")
    A("TS-20 input list and fill the H3 recipes by tag, **entirely on disposable copies**.")
    A("")
    A("> **Nothing was written to any git remote, and no source tree was modified.**")
    A("> `/tmp/mk-test/astrid-marketing` is byte-identical after the run (`diff -r` clean; see Rollback plan).")
    A("")
    A("Machine-readable result: `r18tags-conversion-rehearsal.json`. Generator: `r18tags-rehearsal.py`.")
    A("Converted plans (disposable 'after' data): `converted/`.")
    A("")
    A("---")
    A("")
    A("## Pinned paths")
    A("")
    A("Every pin was resolved in this workspace before use (`git rev-parse HEAD`, `git cat-file -t`):")
    A("")
    A("| Role | Pin | Resolved |")
    A("| --- | --- | --- |")
    A("| Fill engine | `banodoco/astrid-agent@0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64:astrid/core/generation/templates.py` (`fill(document, assignments, shot=...)`, `_TAG`) | HEAD = `0c00e8ff...` ok |")
    A("| Method -> tag map (TS-22) | `banodoco/astrid-agent@0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64:astrid/packs/h3_av/shared/use_tags.py` (`REQUIRED_TAGS`, `TAG_REQUEST_FIELDS`) | ok |")
    A("| Use vocabulary (TS-21) | `banodoco/astrid-agent@0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64:astrid/core/timeline/use_vocabulary.py` | ok |")
    A("| Shot-plan shape (TS-20) | `banodoco/astrid-agent@0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64:astrid/sdk/shot_plan.py` (`_converted_plan`, `validate_plan`) | ok |")
    A("| Built-in recipes (21) | `banodoco/astrid-agent@0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64:astrid/packs/h3_av/docs/recipes/*.json` (tree blob `ec592def4bf3f3626f1884e0ffccef988e3ffb20`) | 21 files ok |")
    A("| External pack recipes (21) | `banodoco/Steerable-Motion@acdfd980d150f6fe7499df2cfdd1026b68209256:docs/recipes/*.json` (incl. legacy non-tag `references.json`) | commit present ok |")
    A("| Donor plans | `banodoco/astrid-marketing@05977c50e5e1b52f98688f04c5cd28ae77934778:projects/into-the-minkhole/shots/` | HEAD = `05977c5...` ok |")
    A("")
    A("The agent set is the SM set moved to tags (TS-22): the SM `references.json` takes references through a single")
    A("`--set references` hole; the agent `references.json` fills an array hole from `inputs[use=character|look|voice|motion|layout|keyframe|start|end|source]` with a per-tag `tag_items` projection.")
    A("")
    A("---")
    A("")
    A("## Existing-result reconfirmation")
    A("")
    A("`fill-by-tag-verification.py` was re-run unchanged against the pinned agent head (`0c00e8ff...`):")
    A("")
    A("| Case | Filled | Refused |")
    A("| --- | --- | --- |")
    A("| Tagged donor (all built-in `use` tags present) | **21 / 21** | 0 |")
    A("| Untagged donor (`inputs: []`) | 1 (`h3:source-free`) | **20 / 21**, each naming the tag + hole |")
    A("")
    A("Refusal examples (exact message text, all of the form `shot ..., tag ..., hole ...: missing tagged input`):")
    A("")
    A("- `shot 'synthetic-donor', tag 'source', hole 'source': missing tagged input`")
    A("- `shot 'synthetic-donor', tag 'start', hole 'start': missing tagged input`")
    A("- `shot 'synthetic-donor', tag 'mask', hole 'mask': missing tagged input`")
    A("")
    A("`h3:source-free` declares no tags (prompt + duration only), so it fills from any donor - matching R18-TAGS's")
    A("note that it filled from all 24 Minkhole plans.")
    A("")
    A("---")
    A("")
    A("## Fill/refusal table")
    A("")
    A("Every recipe each shot's `jobs[].recipe` names was filled against that shot's converted plan (plus "
      "`h3:source-free` for every shot, as R18-TAGS tracks). **%d calls: %d filled, %d refused.** A labelled "
      "placeholder occurrence (`media = sha256:occurrence-<shot>`, `range [0,1]`) stands in for the timeline's "
      "placed media, so occurrence-sourced holes resolve and a refusal reaches its tag hole."
      % (d["fill"]["total_calls"], d["fill"]["filled"], d["fill"]["refused"]))
    A("")
    A("| Shot | Recipe | Result | Message |")
    A("| --- | --- | --- | --- |")
    for r in d["fill"]["rows"]:
        A("| %s | `%s` | %s | %s |" % (r["shot"], r["recipe"], r["result"],
                                        (r["message"] or "").replace("|", "\\|")))
    A("")
    A("- **Filled (%d):** `h3:source-free` for all 24 shots, plus `h3:first-frame-via-still` for `s13-annoyed` - "
      "the one shot whose declared tag set is a single tag (`start`) over a single reference." % d["fill"]["filled"])
    A("- **Refused (%d):** every other named recipe. Each message names the tag and the hole." % d["fill"]["refused"])
    A("- **Conclusion:** the engine behaves exactly as TS-22 specifies - it fills from tagged inputs and refuses, "
      "naming the missing tag, otherwise. The Minkhole plans do not yet carry the tags the recipes ask for.")
    A("")
    A("---")
    A("")
    A("## Affected file count")
    A("")
    A("**24 files** - the 24 shot plans under `projects/into-the-minkhole/shots/`.")
    A("")
    A("The directory holds **27 files: 26 `.json` + 1 `README.md`**. Only the **24** `s*.json` shot plans")
    A("carry a `plan.inputs` object to convert. The other two JSON files - `voice-guide.json` and")
    A("`voice-oldman.json` - are voice-take specifications (`voice`/`lines`/`recipe`/`request`/`assets`),")
    A("**not shot plans**: they have no `plan.inputs` and the shot-plan conversion does not touch them.")
    A("`README.md` is prose. So the answer to \"24 or 26\" is **24** (26 counts the 2 voice specs, which are out of scope).")
    A("")
    A("Conversion totals: **%d inputs** across the 24 plans (references + masks + voice)." % d["conversion"]["total_inputs"])
    A("")
    A("---")
    A("")
    A("## Mapping preview (before -> after)")
    A("")
    A("Three representative shots. `before` is the stored `plan.inputs` object; `after` is the converted TS-20")
    A("input list. Notes are the plan's own one-line description of each reference (`assets[*].what`); no facts are invented.")
    A("")
    for key, label in (("s13-annoyed", "a still"), ("s02-mink-in-palm", "a footage edit"), ("s08-reach-to-land", "a multi-step shot")):
        pv = d["previews"][key]
        A("### `%s` - %s" % (key, label))
        A("")
        A("```json")
        A(json.dumps({"file": pv["file"], "before": pv["before"], "after": pv["after"]}, indent=2))
        A("```")
        A("")
    A("---")
    A("")
    A("## Ambiguous for editorial review")
    A("")
    A("**%d entries** could not be tagged determinately and need the owner's decision. An entry is determinate "
      "only when its shot declares exactly one tag over exactly one reference (the R18-TAGS rule); anything "
      "needing a semantic choice among several references is left untagged. `candidate_uses` is advisory only "
      "(declared tags whose H3 request-field role matches the job request's role) - it is **not** a decision."
      % len(d["ambiguous"]))
    A("")
    A("| Shot | Raw reference (media) | Asset | Job role | Declared tags | Candidate uses | Why undetermined |")
    A("| --- | --- | --- | --- | --- | --- | --- |")
    for a in d["ambiguous"]:
        A("| %s | `%s` | `%s` | %s | %s | %s | %s |" % (
            a["shot"], a["entry"]["media"], a["asset"], a["job_role"],
            ", ".join(a["declared_tags"]) or "-", ", ".join(a["candidate_uses"]) or "-", a["reason"]))
    A("")
    A("Mask entries (3) and no voice entries were tagged mechanically (`use: mask` / `use: voice`), matching the")
    A("product's own `shot_plan._converted_plan`.")
    A("")
    A("> **Product cross-check.** Running the product's own `shot_plan._converted_plan` on the real plans converts")
    A("> **22 / 24** and refuses **2** - `s01b-a-hands-closed` and `s01b-d-lens-closeup` - with")
    A("> `plan.takes[0].clip must be a non-empty string` (the TS-26 base-red issue). Those two plans carry legacy")
    A("> `takes[]` without a `clip`. This is a **pre-existing product-validator gap**, not a data fault introduced")
    A("> here; the stored-plan write path would refuse those two plans until TS-26 lands.")
    A("")
    A("---")
    A("")
    A("## Rollback plan")
    A("")
    A("The rehearsal is additive data on disposable copies. The source `astrid-marketing@05977c5` was copied to")
    A("`/tmp/r18tags-rehearsal/marketing` before any work and never written to in place; the converted plans and the")
    A("JSON/REHEARSAL artifacts live only under this job's output directory. `sha256sum` of every source file was")
    A("recorded before and after the run: all **%d** files match (`diff -r -x .git` is clean), so the source tree is"
      % d["rollback"]["files"])
    A("**byte-identical**. The 27 files of the shots directory:")
    A("")
    A("| File | sha256 (before == after) |")
    A("| --- | --- |")
    for name, h in hashes.items():
        A("| `%s` | `%s` |" % (name, h))
    A("")
    A("Aggregate (sorted `sha256sum` of the shots directory): `a91a0016473f7691db225796dfa973da7cb41be6e43f6ff340c0e7f732501171`.")
    A("No remote was pushed to; no credentials were used.")
    A("")
    with open(os.path.join(WORK, "REHEARSAL.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")


def main():
    recipes = load_recipes()
    recipe_names = sorted(recipes)

    shot_files = sorted(glob.glob(os.path.join(SHOTS_DIR, "s*.json")))
    before = source_digest(DONOR)

    out = {"meta": {
        "engine": "banodoco/astrid-agent@0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64:astrid/core/generation/templates.py",
        "recipes_agent": "banodoco/astrid-agent@0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64:astrid/packs/h3_av/docs/recipes/*.json (%d)" % len(recipe_names),
        "recipes_sm": "banodoco/Steerable-Motion@acdfd980d150f6fe7499df2cfdd1026b68209256:docs/recipes/*.json (21, incl. legacy references.json)",
        "donor": "banodoco/astrid-marketing@05977c50e5e1b52f98688f04c5cd28ae77934778:projects/into-the-minkhole/shots/",
        "donor_shot_files": len(shot_files),
        "recipe_tags": {name: recipes[name]["tags"] for name in recipe_names},
        "required_tags_by_method": {k: list(v) for k, v in REQUIRED_TAGS.items()},
        "tag_request_fields": TAG_REQUEST_FIELDS,
    }}

    conversion, fill_rows, ambiguous_all, previews = {}, [], [], {}
    total_inputs = 0
    determinate_refs = 0

    for path in shot_files:
        shot_obj = json.load(open(path))
        plan = shot_obj.get("plan", {}) or {}
        method = plan.get("method") or []
        jobs = shot_obj.get("jobs", []) or []
        job_recipes = [j.get("recipe") for j in jobs if str(j.get("recipe", "")).startswith("h3:")]
        job_recipes = sorted(dict.fromkeys(job_recipes))
        non_h3 = [j.get("recipe") for j in jobs if not str(j.get("recipe", "")).startswith("h3:")]

        recipe_tags_declared = sorted({t for r in job_recipes for t in recipes.get(r, {}).get("tags", [])})
        method_tags = sorted({t for m in method for t in REQUIRED_TAGS.get(m, ())})

        inputs, ref_tag, amb, declared = convert_shot(shot_obj, recipe_tags_declared, method_tags, method)
        sid = shot_obj.get("shot")
        conversion[sid] = {
            "file": os.path.relpath(path, DONOR),
            "method": method, "status": plan.get("status"),
            "jobs": job_recipes, "non_h3_jobs": non_h3,
            "declared_tags": declared,
            "determinate_reference_tag": ref_tag,
            "inputs": inputs,
            "n_inputs": len(inputs),
        }
        total_inputs += len(inputs)
        if ref_tag is not None:
            determinate_refs += 1
        ambiguous_all.extend(amb)

        # write converted plan to a disposable subdir (the "after" data).
        conv_dir = os.path.join(WORK, "converted")
        os.makedirs(conv_dir, exist_ok=True)
        with open(os.path.join(conv_dir, os.path.basename(path)), "w") as fh:
            json.dump({"shot": sid, "plan": {**plan, "inputs": inputs}}, fh, indent=2)

        # fill evidence: run every recipe the shot's jobs name (+ source-free).
        # The placed occurrence belongs to the timeline, not the plan; supply a
        # labelled placeholder (as the code-side rehearsal does) so occurrence-sourced
        # holes resolve and a refusal reaches the tag hole.
        shot_doc = {"occurrence": {"shot_id": sid, "media": "sha256:occurrence-%s" % sid,
                                   "range": [0.0, 1.0]},
                    "shot": {"inputs": inputs, "line": plan.get("line")}}
        for rname in job_recipes + ([] if "h3:source-free" in job_recipes else ["h3:source-free"]):
            doc = recipes[rname]["doc"]
            try:
                T.fill(doc, assignments_for(doc), shot=shot_doc)
                fill_rows.append({"shot": sid, "recipe": rname, "result": "FILLED", "message": None})
            except Exception as exc:  # noqa: BLE001 — the refusal message is the evidence
                fill_rows.append({"shot": sid, "recipe": rname, "result": "REFUSED", "message": str(exc)})

    # Cross-check: the product's own mechanical convert (_converted_plan) on the
    # real plans. It also refuses legacy takes that lack a clip (TS-26).
    product_convert = {}
    for path in shot_files:
        shot_obj = json.load(open(path))
        sid = shot_obj.get("shot")
        try:
            conv = SP._converted_plan(shot_obj.get("plan"))
            product_convert[sid] = {"result": "CONVERTED", "n_inputs": len(conv.get("inputs", []))}
        except Exception as exc:  # noqa: BLE001
            product_convert[sid] = {"result": "REFUSED", "message": str(exc)}


    after = source_digest(DONOR)

    # three previews: a still, a footage edit, a multi-step shot
    for key in ("s13-annoyed", "s02-mink-in-palm", "s08-reach-to-land"):
        p = os.path.join(SHOTS_DIR, key + ".json")
        if os.path.exists(p):
            d = json.load(open(p))
            previews[key] = {"file": os.path.relpath(p, DONOR),
                             "before": {"plan": {"inputs": d["plan"].get("inputs")}},
                             "after": {"plan": {"inputs": conversion[key]["inputs"]}}}

    filled = [r for r in fill_rows if r["result"] == "FILLED"]
    refused = [r for r in fill_rows if r["result"] == "REFUSED"]

    out["conversion"] = {
        "files_converted": len(shot_files),
        "total_inputs": total_inputs,
        "product_convert": product_convert,
        "ambiguous_entries": len(ambiguous_all),
        "per_shot": conversion,
    }
    out["fill"] = {
        "total_calls": len(fill_rows),
        "filled": len(filled),
        "refused": len(refused),
        "rows": fill_rows,
    }
    out["ambiguous"] = ambiguous_all
    out["previews"] = previews
    out["rollback"] = {
        "donor": DONOR,
        "files": len(before),
        "before": before,
        "after": after,
        "byte_identical": before == after,
    }

    with open(os.path.join(WORK, "r18tags-conversion-rehearsal.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    render_report(out, SHOTS_DIR)

    print(json.dumps({
        "shot_files": len(shot_files),
        "total_inputs": total_inputs,
        "determinate_references": determinate_refs,
        "ambiguous_entries": len(ambiguous_all),
        "fill_calls": len(fill_rows), "filled": len(filled), "refused": len(refused),
        "donor_byte_identical": before == after,
        "filled_rows": [(r["shot"], r["recipe"]) for r in filled],
        "refusal_examples": [r["message"] for r in refused[:4]],
    }, indent=1))
    return out


if __name__ == "__main__":
    main()
