# Harbour palettes — authoring report

Author: fresh author (this workspace only). Everything below is what I observed
in `<workspace>` (`$WS`). `$HOME` was always `$WS/home`, and the
installed collection is `$WS/home/Astrid/packs`.

## 1. What I built

Two independent, data-only packs, each in its own directory, plus two
throw-away checks that are intentionally **not** published.

| Pack | Point | Key / public id | Label | Colours |
| --- | --- | --- | --- | --- |
| `harbour_caption` | `caption_tool.palette` | `harbour` → `harbour_caption.harbour` | `harbour` | 3: `#0b3d5c` deep water, `#f2c14e` buoy amber, `#e8e6df` sail white |
| `harbour_chart` | `chart_tool.palette` | `harbour` → `harbour_chart.harbour` | `harbour` | 4: the three above plus `#a63d2f` hull rust |

Both packs are pure data. The point contract (`template: null`, `protocol: data`,
`effects: none, read`) means no hook, no build adapter and no code is needed, so I
scaffolded with `new --point`, then deleted the starter `actions/echo.py`, the
`docs/references`/`docs/templates` files and the point `README.md`, and left one
declaration file per pack:

```
harbour_caption/
  pack.yaml
  README.md
  docs/SKILL.md
  extensions/caption_tool.palette/harbour.yaml   # api/summary/example/effects/label/colors
harbour_chart/
  pack.yaml
  README.md
  docs/SKILL.md
  extensions/chart_tool.palette/harbour.yaml
```

`pack.yaml` declares `schema_version: 3`, `pack_api: '2.3'`, `documentation:
{kind: skill, path: docs/SKILL.md}`, `agent.normal_entrypoints: []`, and
`dependencies.packs: [<host>]` (which `new --point` added for me).

Artifacts under `$WS/author`:

- `repo/` — the Git working repository (`packs/<pack_id>/` layout).
- `source.git/` — a bare clone that is the install `--source`.
- `work/` — my working copies used to develop/validate the two packs.
- `clashcheck/harbour_dual/` — the deliberate key-clash check (not published).
- `lookup/harbour_lookup/` — the optional-dependency check (left uninstalled).
- `rel-clash.json`, `rel-clash-fixed.json`, `rel-installed.json` — captured
  `relationships` output.

## 2. Commands and outcomes

### 2.1 Read each point's contract

```
$ astrid-pack inspect caption_tool --point caption_tool.palette --pack-root "$HOME/Astrid/packs"
caption_tool.palette — A named palette a caption host renders beside its own output.
  owner: caption_tool   side: client   cardinality: many
  api: 1..2   effects: none, read
  protocol: data
```

The `--json` form showed `compatibility.api = [1, 2]`,
`fields.required = [colors]`, `fields.properties = {colors: array<string>,
label: string}`, `limits.cardinality = many`, `template: null`, `harness: null`.
`chart_tool.palette` is byte-for-byte the same contract with a different owner.

An important wrinkle: `inspect <host> --point ...` **only works with
`--pack-root $HOME/Astrid/packs`**. Without it I got
`packs inspect: unknown pack 'caption_tool'` even though `astrid-pack list`
listed `caption_tool`. See §5.

### 2.2 Scaffold

```
$ astrid-pack new harbour_caption --point caption_tool.palette --key harbour --destination .../work/harbour_caption
created harbour_caption/pack.yaml
created harbour_caption/README.md
created harbour_caption/actions/echo.py
created harbour_caption/docs/SKILL.md
created harbour_caption/docs/references/guide.md
created harbour_caption/docs/templates/input.json
created harbour_caption/extensions/caption_tool.palette/README.md
created harbour_caption/extensions/caption_tool.palette/harbour.yaml
pack 'harbour_caption' created and validated: .../work/harbour_caption (starter=standalone, roles=action)
```

Same for `harbour_chart --point chart_tool.palette`. The scaffold wrote a
placeholder contribution (`colors: [example]`) and — because the point belongs to
another pack — added `dependencies.packs: [<host>]`. It also wrote an unrelated
`actions/echo.py` starter, which I removed.

Like `inspect`, `new --point` resolves the point relative to the **current
directory**: it only succeeded when I ran it from a directory whose immediate
children are packs (`$HOME/Astrid/packs`, or a checkout's `packs/`). From
`$WS/author` it failed (see §5).

### 2.3 Validate

Run from a directory that contains the host packs as immediate children:

```
$ cd $HOME/Astrid/packs && astrid-pack validate .../work/harbour_caption --point caption_tool.palette --warnings
valid: .../work/harbour_caption (context=standalone)          # exit 0
$ astrid-pack validate .../work/harbour_chart  --point chart_tool.palette --warnings
valid: .../work/harbour_chart (context=standalone)            # exit 0
```

Run from a directory that does **not** contain the point owner, the very same
directory is reported invalid — the point owner is resolved from the cwd, not
from `dependencies.packs` alone:

```
$ cd $WS/author && astrid-pack validate .../work/harbour_caption --point caption_tool.palette
[extension] harbour_caption.harbour: harbour_caption.harbour contributes to unknown point 'caption_tool.palette'; fix: declare 'caption_tool.palette' in this pack, or add its owner to dependencies.packs
[extension] caption_tool.palette: harbour_caption declares no point 'caption_tool.palette' and no contribution to it; fix: check the point id, or scaffold one with --point
```

### 2.4 Bad API version (check 2)

I set `api: 7` in `harbour_caption`'s contribution and validated:

```
[extension] harbour_caption.harbour: .../extensions/caption_tool.palette/harbour.yaml: api: targets caption_tool.palette api 7; this Astrid supports 1..2; fix: set api to a supported version (1..2)
fix: Fix the validation errors listed above and re-run: python3 -m astrid.core.pack.cli validate
recovery: Fix the validation errors listed above and re-run: python3 -m astrid.core.pack.cli validate
```
Exit 2. Astrid does refuse a bad API version, and the message names the point,
the offered value (`7`) and the supported range (`1..2`). I set `api: 2` back and
it validated again.

### 2.5 One key for two hosts' points (check 3)

I copied a pack (to `$WS/author/clashcheck/harbour_dual`, with `id` changed to
match the directory) and put the same key in both point folders:

```
extensions/caption_tool.palette/harbour.yaml   # key harbour
extensions/chart_tool.palette/harbour.yaml     # key harbour  (same key)
```

`astrid-pack relationships $WS/author/clashcheck` reported two problems (verbatim,
truncated paths):

```
"problems": [
  {
    "error": "harbour_dual.harbour is declared for two points: caption_tool.palette (…/extensions/caption_tool.palette/harbour.yaml) and chart_tool.palette (…/extensions/chart_tool.palette/harbour.yaml)",
    "fix": "rename one contribution file; for example caption_tool_harbour",
    "id": "harbour_dual.harbour",
    "kind": "repeated_key",
    "path": "…/extensions/chart_tool.palette/harbour.yaml",
    "point": "chart_tool.palette"
  },
  {
    "error": "harbour_dual.harbour is shadowed by harbour_dual.harbour",
    "fix": "remove the shadowed declaration or give it a distinct id",
    "id": "harbour_dual.harbour",
    "kind": "shadowed",
    ...
  }
]
```

The view also showed the effect of the clash: `caption_tool` had
`harbour_dual.harbour` in `extended_by`, but `chart_tool`'s `extended_by` was
**empty** — the second declaration was shadowed out entirely.

Notably, `validate` did **not** catch this. With the same duplicate key present,
but only after I also satisfied the missing-owner rule (`chart_tool` added to
`dependencies.packs`), `validate` returned `valid:`. So the public validator that
the guide presents as the proof step misses a repeated key across points; the
`relationships` view is what catches it. (Before I added the `chart_tool`
dependency, `validate` complained only that
`harbour_dual.harbour contributes to chart_tool.palette without a direct
dependency on chart_tool`, not about the clash.)

I renamed the second file to `harbour_chart.yaml` and re-ran `relationships`:
`"problems": []`, with `harbour_dual.harbour` → `caption_tool.palette` and
`harbour_dual.harbour_chart` → `chart_tool.palette`. The final published packs
keep the clash out by construction: `harbour_caption.harbour` and
`harbour_chart.harbour` are different packs, so their public ids differ.

### 2.6 Optional service dependency `colorsvc` (check 4)

I scaffolded `harbour_lookup` (action starter) and added
`dependencies.packs: [colorsvc]`.

```
$ astrid-pack validate .../lookup/harbour_lookup --warnings
quarantined optional pack 'harbour_lookup': A declared pack dependency is unavailable. Missing: colorsvc. Install the dependency pack or correct dependencies.packs.; capabilities are unavailable until it is fixed (run the pack validator: python3 -m astrid.core.pack.cli validate .../lookup/harbour_lookup)
...
A declared pack dependency is unavailable. Missing: colorsvc. Install the dependency pack or correct dependencies.packs.
```
Exit 2.

```
$ astrid-pack add --pack-id harbour_lookup .../lookup/harbour_lookup --yes < /dev/null
packs add: A declared pack dependency is unavailable. Missing: colorsvc.
```
Exit 1. Nothing was installed (`ls $HOME/Astrid/packs` afterwards showed only the
two hosts). `harbour_lookup` stays uninstalled.

### 2.7 Publish and install (check 5)

```
$ git init -b main && git commit -m "harbour palettes for the caption and chart hosts"
2d075d6 harbour palettes for the caption and chart hosts
$ git clone --bare repo source.git
```

```
$ astrid-pack add --pack-id harbour_caption --subpath packs/harbour_caption --revision 2d075d6d707951d030e911d06b3a79ac870fc394 source.git --yes
Pack: harbour_caption (Harbour Caption)
Source: <workspace>/author/source.git
Commit: 2d075d6d707951d030e911d06b3a79ac870fc394
Tree digest: 8d7028f1e49e7866c97f3d8be3a9a727dd7838b22aa9cc1e55b8975dd1464560
… Installed harbour_caption at $HOME/Astrid/packs/harbour_caption (transaction 95c7c23e…).
```
Exit 0. The same for `harbour_chart` (`Tree digest: c39979bf…`, transaction
`335c296a…`). Both pins record
`source: file:///…/source.git#packs/<pack_id>`.

Renders:

```
$ astrid-pack render caption_tool
inputs.colors = ["#0b3d5c", "#f2c14e", "#e8e6df"]   contributions ["harbour_caption.harbour"]  160 bytes
$ astrid-pack render chart_tool
inputs.colors = ["#0b3d5c", "#f2c14e", "#e8e6df", "#a63d2f"]  contributions ["harbour_chart.harbour"]  134 bytes
```

Exactly what was asked: caption three, chart four.

### 2.8 Switch the chart contribution off, then on (check 6)

`$WS/project/.astrid/config.toml`:

```toml
[extensions]
disable = ["harbour_chart.harbour"]
```

Renders:

```
caption_tool: ["#0b3d5c", "#f2c14e", "#e8e6df"]  160 bytes   (unchanged)
chart_tool:   []                                  85 bytes   (drew nothing)
```

Then `disable = []` and render again:

```
caption_tool: ["#0b3d5c", "#f2c14e", "#e8e6df"]  160 bytes
chart_tool:   ["#0b3d5c", "#f2c14e", "#e8e6df", "#a63d2f"]  134 bytes
```

Disabling one pack's contribution never touched the other host.

### 2.9 Change caption colours, update, rollback (check 7)

I changed `harbour_caption`'s contribution to two colours (`#0b3d5c`,
`#f2c14e`), bumped its version to `1.1.0`, committed (`f801801…`) and pushed to
`source.git`, then:

```
$ echo y | astrid-pack update --source source.git --revision f8018012945fa7db06c0cbda4519777a8b58ef03 \
      --pack harbour_caption=packs/harbour_caption
Proposed dependency group update:
  … harbour_caption: 2d075d6… (digest 8d7028f1…) -> f801801… (digest 5e102552…)
Commit this validated group update? [y/N] Updated harbour_caption in committed generation e2fdeaf9fa6c45dc9d948df740ab8bde.
```

The prompt shows the exact staged change (old/new commit and tree digest) before
consent. Renders after update:

```
caption_tool: ["#0b3d5c", "#f2c14e"]                          138 bytes
chart_tool:   ["#0b3d5c", "#f2c14e", "#e8e6df", "#a63d2f"]    134 bytes
```

Then:

```
$ echo y | astrid-pack rollback --pack harbour_caption
Proposed dependency group rollback:
  … harbour_caption: f801801… (digest 5e102552…) -> 2d075d6… (digest 8d7028f1…)
Commit this rollback? [y/N] Rolled back harbour_caption in committed generation 25bb3ab912534bea97794c8cc5dd8e41.
```

Renders after rollback:

```
caption_tool: ["#0b3d5c", "#f2c14e", "#e8e6df"]               160 bytes  (back to three)
chart_tool:   ["#0b3d5c", "#f2c14e", "#e8e6df", "#a63d2f"]    134 bytes  (untouched)
```

### 2.10 Remove the chart pack (check 8)

```
$ astrid-pack remove harbour_chart --yes
Remove packs through the dependency-group transaction: harbour_chart
Removed harbour_chart (transaction 3d49e1e224ce4220a24a27ecdf5d0d7f).
Refresh acknowledgment is pending; retry the committed transaction refresh.
```
Exit 0. Collection afterwards: `caption_tool`, `chart_tool`, `harbour_caption`.
Renders:

```
caption_tool: ["#0b3d5c", "#f2c14e", "#e8e6df"]   160 bytes   (unaffected)
chart_tool:   []                                   85 bytes   (draws nothing)
```

The caption host was unaffected by removing the chart pack, exactly as required.

## 3. What each host drew, stage by stage

| Stage | caption_tool | chart_tool |
| --- | --- | --- |
| both installed (3 / 4 colours) | `#0b3d5c #f2c14e #e8e6df` (160 B) | `#0b3d5c #f2c14e #e8e6df #a63d2f` (134 B) |
| chart disabled for project | `#0b3d5c #f2c14e #e8e6df` (160 B) | *(nothing)* (85 B) |
| chart re-enabled | `#0b3d5c #f2c14e #e8e6df` (160 B) | `#0b3d5c #f2c14e #e8e6df #a63d2f` (134 B) |
| after `update` caption → 2 colours | `#0b3d5c #f2c14e` (138 B) | `#0b3d5c #f2c14e #e8e6df #a63d2f` (134 B) |
| after `rollback` caption | `#0b3d5c #f2c14e #e8e6df` (160 B) | `#0b3d5c #f2c14e #e8e6df #a63d2f` (134 B) |
| after `remove harbour_chart` | `#0b3d5c #f2c14e #e8e6df` (160 B) | *(nothing)* (85 B) |

## 4. Refusals seen verbatim

1. `api: 7` validation —
   `[extension] harbour_caption.harbour: …/harbour.yaml: api: targets caption_tool.palette api 7; this Astrid supports 1..2; fix: set api to a supported version (1..2)`
   (exit 2).
2. Repeated key, via `relationships` —
   `harbour_dual.harbour is declared for two points: caption_tool.palette (…) and chart_tool.palette (…)`
   and `harbour_dual.harbour is shadowed by harbour_dual.harbour`.
3. Missing owner dependency —
   `[extension] harbour_dual.harbour: harbour_dual.harbour contributes to chart_tool.palette without a direct dependency on chart_tool; fix: add 'chart_tool' to dependencies.packs in harbour_dual/pack.yaml`.
4. Unavailable optional dependency, `validate` —
   `quarantined optional pack 'harbour_lookup': A declared pack dependency is unavailable. Missing: colorsvc. Install the dependency pack or correct dependencies.packs.; capabilities are unavailable until it is fixed (run the pack validator: …)`
   (exit 2).
5. Unavailable optional dependency, `add` —
   `packs add: A declared pack dependency is unavailable. Missing: colorsvc.` (exit 1).
6. `inspect` without a pack root —
   `packs inspect: unknown pack 'caption_tool'` / `fix: List available packs: python3 -m astrid packs list` (exit 2).
7. `new --point` from a directory that is not a pack collection —
   `packs new: unknown extension point 'caption_tool.palette'` / `fix: Run packs new from a checkout that declares the point, or pass a point such as generation.engine` (exit 2).

## 5. Things the guide or tools did not make clear

1. **Where to run `new`/`validate` from.** The guide shows
   `new my_pack --point <owner>.<point>` and `validate . --point …` as bare
   commands. In practice both resolve the point relative to the **current
   working directory** and only succeed when that directory's immediate children
   are the packs (e.g. `$HOME/Astrid/packs`, or a checkout's `packs/`). Run from
   anywhere else and the same, correct pack is reported as contributing to an
   "unknown point". This is the single biggest source of confusion; the guide
   never says it.

2. **`inspect` needs `--pack-root` here.** `astrid-pack list` finds
   `caption_tool`, but `astrid-pack inspect caption_tool …` without
   `--pack-root "$HOME/Astrid/packs"` fails with `unknown pack 'caption_tool'`.
   The `inspect` and `list` default roots disagree; the guide's
   `inspect <owner> --point …` example did not work verbatim.

3. **`validate` misses a repeated key.** The guide presents `validate` as the
   proof step ("`new --point` … refuses … a starter that does not validate").
   `validate` accepted a pack whose single key was used for two different points;
   only the `relationships` view flagged it (`repeated_key` / `shadowed`). If
   `relationships` had not existed, this mistake would have installed silently —
   and, as the view showed, one point's contribution would have been shadowed
   out.

4. **The scaffold is generic, not a palette template.** Because the point
   contract ships `template: null`, `new --point` produced an unrelated
   action/`echo` pack plus a placeholder contribution (`colors: [example]`). The
   guide's "the template is the contribution" framing does not hold for these
   hosts; the author must delete the starter action and write the data.

5. **`relationships` reports `installed: false` for everything.** In the
   `relationships` output every pack — including `caption_tool`, `chart_tool` and
   the just-installed `harbour_caption` — shows `"installed": false`. That reads
   oddly next to the hosts that are obviously present and the pack I had just
   installed; the field is not explained in the guide, so I could not tell what
   it is meant to mean.

6. **`add`/`remove` "refresh pending" text.** After a successful `add`/`update`/
   `remove`, the tool prints lines like "Host refresh is pending." / "Refresh
   acknowledgment is pending; retry the committed transaction refresh." The
   command still exits 0 and the change is visible after the wrapper's own
   renders, so it seems informational — but nothing in the guide explains
   whether an author is expected to do anything about it.

7. **`pack.yml`/`pack.json`/`database` rules** are described in the reference but
   not exercised here; I did not test them.
