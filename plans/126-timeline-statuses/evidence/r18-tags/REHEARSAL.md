# R18-TAGS conversion rehearsal (disposable copies, read-only, $0 CPU)

Plan 126 (`plans/126-timeline-statuses`), lane `timeline-integration`, release `19`.
Rehearses the owner-gated data write behind `R18-TAGS`: convert the real Minkhole shot plans to the
TS-20 input list and fill the H3 recipes by tag, **entirely on disposable copies**.

> **Nothing was written to any git remote, and no source tree was modified.**
> `/tmp/mk-test/astrid-marketing` is byte-identical after the run (`diff -r` clean; see Rollback plan).

Machine-readable result: `r18tags-conversion-rehearsal.json`. Generator: `r18tags-rehearsal.py`.
Converted plans (disposable 'after' data): `converted/`.

---

## Pinned paths

Every pin was resolved in this workspace before use (`git rev-parse HEAD`, `git cat-file -t`):

| Role | Pin | Resolved |
| --- | --- | --- |
| Fill engine | `banodoco/astrid-agent@0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64:astrid/core/generation/templates.py` (`fill(document, assignments, shot=...)`, `_TAG`) | HEAD = `0c00e8ff...` ok |
| Method -> tag map (TS-22) | `banodoco/astrid-agent@0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64:astrid/packs/h3_av/shared/use_tags.py` (`REQUIRED_TAGS`, `TAG_REQUEST_FIELDS`) | ok |
| Use vocabulary (TS-21) | `banodoco/astrid-agent@0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64:astrid/core/timeline/use_vocabulary.py` | ok |
| Shot-plan shape (TS-20) | `banodoco/astrid-agent@0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64:astrid/sdk/shot_plan.py` (`_converted_plan`, `validate_plan`) | ok |
| Built-in recipes (21) | `banodoco/astrid-agent@0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64:astrid/packs/h3_av/docs/recipes/*.json` (tree blob `ec592def4bf3f3626f1884e0ffccef988e3ffb20`) | 21 files ok |
| External pack recipes (21) | `banodoco/Steerable-Motion@acdfd980d150f6fe7499df2cfdd1026b68209256:docs/recipes/*.json` (incl. legacy non-tag `references.json`) | commit present ok |
| Donor plans | `banodoco/astrid-marketing@05977c50e5e1b52f98688f04c5cd28ae77934778:projects/into-the-minkhole/shots/` | HEAD = `05977c5...` ok |

The agent set is the SM set moved to tags (TS-22): the SM `references.json` takes references through a single
`--set references` hole; the agent `references.json` fills an array hole from `inputs[use=character|look|voice|motion|layout|keyframe|start|end|source]` with a per-tag `tag_items` projection.

---

## Existing-result reconfirmation

`fill-by-tag-verification.py` was re-run unchanged against the pinned agent head (`0c00e8ff...`):

| Case | Filled | Refused |
| --- | --- | --- |
| Tagged donor (all built-in `use` tags present) | **21 / 21** | 0 |
| Untagged donor (`inputs: []`) | 1 (`h3:source-free`) | **20 / 21**, each naming the tag + hole |

Refusal examples (exact message text, all of the form `shot ..., tag ..., hole ...: missing tagged input`):

- `shot 'synthetic-donor', tag 'source', hole 'source': missing tagged input`
- `shot 'synthetic-donor', tag 'start', hole 'start': missing tagged input`
- `shot 'synthetic-donor', tag 'mask', hole 'mask': missing tagged input`

`h3:source-free` declares no tags (prompt + duration only), so it fills from any donor - matching R18-TAGS's
note that it filled from all 24 Minkhole plans.

---

## Fill/refusal table

Every recipe each shot's `jobs[].recipe` names was filled against that shot's converted plan (plus `h3:source-free` for every shot, as R18-TAGS tracks). **45 calls: 25 filled, 20 refused.** A labelled placeholder occurrence (`media = sha256:occurrence-<shot>`, `range [0,1]`) stands in for the timeline's placed media, so occurrence-sourced holes resolve and a refusal reaches its tag hole.

| Shot | Recipe | Result | Message |
| --- | --- | --- | --- |
| s01b-a-hands-closed | `h3:source-free` | FILLED |  |
| s01b-b-pill-hand | `h3:source-free` | FILLED |  |
| s01b-c-old-man | `h3:source-free` | FILLED |  |
| s01b-d-lens-closeup | `h3:source-free` | FILLED |  |
| s01b-e-old-man | `h3:source-free` | FILLED |  |
| s02-mink-in-palm | `h3:regional-mask` | REFUSED | shot 's02-mink-in-palm', tag 'source', hole 'source': missing tagged input |
| s02-mink-in-palm | `h3:source-free` | FILLED |  |
| s03-mink-in-glasses | `h3:first-frame-via-still` | REFUSED | shot 's03-mink-in-glasses', tag 'start', hole 'start': missing tagged input |
| s03-mink-in-glasses | `h3:source-free` | FILLED |  |
| s04-unimpressed | `h3:first-frame-via-still` | REFUSED | shot 's04-unimpressed', tag 'start', hole 'start': missing tagged input |
| s04-unimpressed | `h3:source-free` | FILLED |  |
| s05-by-the-way | `h3:regional-mask` | REFUSED | shot 's05-by-the-way', tag 'source', hole 'source': missing tagged input |
| s05-by-the-way | `h3:source-free` | FILLED |  |
| s06a-guilt-up | `h3:first-frame-via-still` | REFUSED | shot 's06a-guilt-up', tag 'start', hole 'start': missing tagged input |
| s06a-guilt-up | `h3:source-free` | FILLED |  |
| s06b-guilt-down | `h3:first-frame-via-still` | REFUSED | shot 's06b-guilt-down', tag 'start', hole 'start': missing tagged input |
| s06b-guilt-down | `h3:source-free` | FILLED |  |
| s07-what-the-hell | `h3:shot-fixed-audio-redub` | REFUSED | shot 's07-what-the-hell', tag 'mask', hole 'mask': missing tagged input |
| s07-what-the-hell | `h3:source-free` | FILLED |  |
| s08-reach-to-land | `h3:bridge` | REFUSED | shot 's08-reach-to-land', tag 'source', hole 'left': missing tagged input |
| s08-reach-to-land | `h3:first-frame-via-still` | REFUSED | shot 's08-reach-to-land', tag 'start', hole 'start': missing tagged input |
| s08-reach-to-land | `h3:source-free` | FILLED |  |
| s08e-zoom-in | `h3:first-frame-via-still` | REFUSED | shot 's08e-zoom-in', tag 'start', hole 'start': missing tagged input |
| s08e-zoom-in | `h3:source-free` | FILLED |  |
| s12m-mink-closeup | `h3:first-frame-via-still` | REFUSED | shot 's12m-mink-closeup', tag 'start', hole 'start': missing tagged input |
| s12m-mink-closeup | `h3:source-free` | FILLED |  |
| s13-annoyed | `h3:first-frame-via-still` | FILLED |  |
| s13-annoyed | `h3:source-free` | FILLED |  |
| s14-get-out | `h3:shot-fixed-audio-redub` | REFUSED | shot 's14-get-out', tag 'voice', hole 'voice': missing tagged input |
| s14-get-out | `h3:source-free` | FILLED |  |
| s15-jump | `h3:continuation` | REFUSED | shot 's15-jump', tag 'source', hole 'source': missing tagged input |
| s15-jump | `h3:first-frame-via-still` | REFUSED | shot 's15-jump', tag 'start', hole 'start': missing tagged input |
| s15-jump | `h3:source-free` | FILLED |  |
| s16-watercolour | `h3:first-frame-via-still` | REFUSED | shot 's16-watercolour', tag 'start', hole 'start': missing tagged input |
| s16-watercolour | `h3:source-free` | FILLED |  |
| s17-yarn | `h3:first-frame-via-still` | REFUSED | shot 's17-yarn', tag 'start', hole 'start': missing tagged input |
| s17-yarn | `h3:source-free` | FILLED |  |
| s18-paint | `h3:first-frame-via-still` | REFUSED | shot 's18-paint', tag 'start', hole 'start': missing tagged input |
| s18-paint | `h3:source-free` | FILLED |  |
| s19-pixel | `h3:first-frame-via-still` | REFUSED | shot 's19-pixel', tag 'start', hole 'start': missing tagged input |
| s19-pixel | `h3:source-free` | FILLED |  |
| s20-orb | `h3:continuation` | REFUSED | shot 's20-orb', tag 'source', hole 'source': missing tagged input |
| s20-orb | `h3:first-frame-via-still` | REFUSED | shot 's20-orb', tag 'start', hole 'start': missing tagged input |
| s20-orb | `h3:source-free` | FILLED |  |
| s22-wordmark | `h3:source-free` | FILLED |  |

- **Filled (25):** `h3:source-free` for all 24 shots, plus `h3:first-frame-via-still` for `s13-annoyed` - the one shot whose declared tag set is a single tag (`start`) over a single reference.
- **Refused (20):** every other named recipe. Each message names the tag and the hole.
- **Conclusion:** the engine behaves exactly as TS-22 specifies - it fills from tagged inputs and refuses, naming the missing tag, otherwise. The Minkhole plans do not yet carry the tags the recipes ask for.

---

## Affected file count

**24 files** - the 24 shot plans under `projects/into-the-minkhole/shots/`.

The directory holds **27 files: 26 `.json` + 1 `README.md`**. Only the **24** `s*.json` shot plans
carry a `plan.inputs` object to convert. The other two JSON files - `voice-guide.json` and
`voice-oldman.json` - are voice-take specifications (`voice`/`lines`/`recipe`/`request`/`assets`),
**not shot plans**: they have no `plan.inputs` and the shot-plan conversion does not touch them.
`README.md` is prose. So the answer to "24 or 26" is **24** (26 counts the 2 voice specs, which are out of scope).

Conversion totals: **48 inputs** across the 24 plans (references + masks + voice).

---

## Mapping preview (before -> after)

Three representative shots. `before` is the stored `plan.inputs` object; `after` is the converted TS-20
input list. Notes are the plan's own one-line description of each reference (`assets[*].what`); no facts are invented.

### `s13-annoyed` - a still

```json
{
  "file": "projects/into-the-minkhole/shots/s13-annoyed.json",
  "before": {
    "plan": {
      "inputs": {
        "references": [
          "sha256:70bf6514912398cd1d48ee1f845b5d1d1000f04af7070749ea2bb9ec74183487"
        ]
      }
    }
  },
  "after": {
    "plan": {
      "inputs": [
        {
          "media": "sha256:70bf6514912398cd1d48ee1f845b5d1d1000f04af7070749ea2bb9ec74183487",
          "note": "The old man, his approved look (cap, beard, dark jacket)",
          "use": "start"
        }
      ]
    }
  }
}
```

### `s02-mink-in-palm` - a footage edit

```json
{
  "file": "projects/into-the-minkhole/shots/s02-mink-in-palm.json",
  "before": {
    "plan": {
      "inputs": {
        "references": [
          "sha256:db641c945ac6656ed3a6246dfabdb5f6599afd4898b0a548d6c08ba82c3c6863",
          "sha256:fbd22a81512c0b48904d828edac24e0d487834158d9d252213a9d5e7c42b9f18",
          "sha256:8f1ed646b7f0aaaa87f43449ff66665ac049c9f8284afdd235d96d34b65fe665"
        ]
      }
    }
  },
  "after": {
    "plan": {
      "inputs": [
        {
          "media": "sha256:db641c945ac6656ed3a6246dfabdb5f6599afd4898b0a548d6c08ba82c3c6863",
          "note": "Still showing where the mink stands on the palm"
        },
        {
          "media": "sha256:fbd22a81512c0b48904d828edac24e0d487834158d9d252213a9d5e7c42b9f18",
          "note": "Mink, happy, standing side view (expression sheet)"
        },
        {
          "media": "sha256:8f1ed646b7f0aaaa87f43449ff66665ac049c9f8284afdd235d96d34b65fe665",
          "note": "Mink character guide (owner supplied)"
        }
      ]
    }
  }
}
```

### `s08-reach-to-land` - a multi-step shot

```json
{
  "file": "projects/into-the-minkhole/shots/s08-reach-to-land.json",
  "before": {
    "plan": {
      "inputs": {
        "references": [
          "sha256:dae8beea9a5b6d7f60433775b4ae24203b75f3328c74048e726abc4a62609f15",
          "sha256:3c91965822a25dbe9894f06705ec7213f2b07663170d3d94b303d09f6c3668e6",
          "sha256:3668ff1a27f8843bd229a4046928d5ca935f7a5833ba72ad13f1b0ffbc5a5a67",
          "sha256:22f9e19ef422f116eaaad127fc462d5395a7786072adecacd917f6a428362f4c",
          "sha256:70bf6514912398cd1d48ee1f845b5d1d1000f04af7070749ea2bb9ec74183487",
          "sha256:0f568278e3dab0dd3edfb90a3421aa0c9076ab53fff0f4d4959d31b96d5ec423"
        ]
      }
    }
  },
  "after": {
    "plan": {
      "inputs": [
        {
          "media": "sha256:dae8beea9a5b6d7f60433775b4ae24203b75f3328c74048e726abc4a62609f15",
          "note": "Anchor A: his hand over the palm, the mink looking up"
        },
        {
          "media": "sha256:3c91965822a25dbe9894f06705ec7213f2b07663170d3d94b303d09f6c3668e6",
          "note": "The touch (reference for the bridge)"
        },
        {
          "media": "sha256:3668ff1a27f8843bd229a4046928d5ca935f7a5833ba72ad13f1b0ffbc5a5a67",
          "note": "Anchor B: both on the palm, the mink delighted with its paw raised"
        },
        {
          "media": "sha256:22f9e19ef422f116eaaad127fc462d5395a7786072adecacd917f6a428362f4c",
          "note": "Mink, curious: reaching forward"
        },
        {
          "media": "sha256:70bf6514912398cd1d48ee1f845b5d1d1000f04af7070749ea2bb9ec74183487",
          "note": "The old man, his approved look (cap, beard, dark jacket)"
        },
        {
          "media": "sha256:0f568278e3dab0dd3edfb90a3421aa0c9076ab53fff0f4d4959d31b96d5ec423",
          "note": "Pixel sprite of the shrunken old man"
        }
      ]
    }
  }
}
```

---

## Ambiguous for editorial review

**44 entries** could not be tagged determinately and need the owner's decision. An entry is determinate only when its shot declares exactly one tag over exactly one reference (the R18-TAGS rule); anything needing a semantic choice among several references is left untagged. `candidate_uses` is advisory only (declared tags whose H3 request-field role matches the job request's role) - it is **not** a decision.

| Shot | Raw reference (media) | Asset | Job role | Declared tags | Candidate uses | Why undetermined |
| --- | --- | --- | --- | --- | --- | --- |
| s01b-a-hands-closed | `sha256:cd1ebad287350cd2a6ce90cefbcd0a797e0c58fb2bb3dffd612c4877b9ef07be` | `oldman_in_lens` | None | look, mask, source | - | the shot declares 3 tags (look, mask, source); the reference's role is a semantic choice among them |
| s01b-d-lens-closeup | `sha256:cd1ebad287350cd2a6ce90cefbcd0a797e0c58fb2bb3dffd612c4877b9ef07be` | `oldman_in_lens` | None | look, mask, source | - | the shot declares 3 tags (look, mask, source); the reference's role is a semantic choice among them |
| s01b-d-lens-closeup | `sha256:055e4ef30248f9df5071c2cc58da3c6236009dd4f276aa8894433d5874c1cf79` | `pill_hand` | None | look, mask, source | - | the shot declares 3 tags (look, mask, source); the reference's role is a semantic choice among them |
| s02-mink-in-palm | `sha256:db641c945ac6656ed3a6246dfabdb5f6599afd4898b0a548d6c08ba82c3c6863` | `placement` | reference | look, mask, source | look | the shot declares 3 tags (look, mask, source); the reference's role is a semantic choice among them |
| s02-mink-in-palm | `sha256:fbd22a81512c0b48904d828edac24e0d487834158d9d252213a9d5e7c42b9f18` | `happy_body` | reference | look, mask, source | look | the shot declares 3 tags (look, mask, source); the reference's role is a semantic choice among them |
| s02-mink-in-palm | `sha256:8f1ed646b7f0aaaa87f43449ff66665ac049c9f8284afdd235d96d34b65fe665` | `mink_guide` | reference | look, mask, source | look | the shot declares 3 tags (look, mask, source); the reference's role is a semantic choice among them |
| s03-mink-in-glasses | `sha256:f572134babfe742a0a283d99e3c66c7fd529d9004a40a5075f5c1f688c841a4a` | `anchor` | None | start | - | the shot declares the single tag 'start', but carries 3 references; which one carries it is a semantic choice |
| s03-mink-in-glasses | `sha256:fbd22a81512c0b48904d828edac24e0d487834158d9d252213a9d5e7c42b9f18` | `happy_body` | reference | start | - | the shot declares the single tag 'start', but carries 3 references; which one carries it is a semantic choice |
| s03-mink-in-glasses | `sha256:70bf6514912398cd1d48ee1f845b5d1d1000f04af7070749ea2bb9ec74183487` | `oldman_face` | reference | start | - | the shot declares the single tag 'start', but carries 3 references; which one carries it is a semantic choice |
| s04-unimpressed | `sha256:70bf6514912398cd1d48ee1f845b5d1d1000f04af7070749ea2bb9ec74183487` | `anchor` | None | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s04-unimpressed | `sha256:18e930db008cc70d3f8ec52ef3af5cd7679d682d0b7163529c931a2b893ec5dc` | `oldman_annoyed` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s05-by-the-way | `sha256:56b13d9f33e87ef808ce8e6540d0e72ab1c34842d7e422ee24da06953cb50d46` | `no_hand` | reference | look, mask, source, voice | look, voice | the shot declares 4 tags (look, mask, source, voice); the reference's role is a semantic choice among them |
| s05-by-the-way | `sha256:25bfb3e3e80ea8801b886f6f5783c48183b5574a9d64b477fb98ebe39a33f38f` | `reaching` | reference | look, mask, source, voice | look, voice | the shot declares 4 tags (look, mask, source, voice); the reference's role is a semantic choice among them |
| s06a-guilt-up | `sha256:d50776e310b8daab8682bd19c033cd9a31df2cd477e1b733e16c02fb2e0b9076` | `guilty_body` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s06a-guilt-up | `sha256:f4db331069e7ecedef09f61553a6620ea89f31a2444de638993f59c0ce7af47a` | `palm_plate` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s06b-guilt-down | `sha256:d43fb31caa4cc948514b42c2f66af32745ab71a53b785256bf07097a1da758f1` | `sad_body` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s06b-guilt-down | `sha256:f4db331069e7ecedef09f61553a6620ea89f31a2444de638993f59c0ce7af47a` | `palm_plate` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s08-reach-to-land | `sha256:dae8beea9a5b6d7f60433775b4ae24203b75f3328c74048e726abc4a62609f15` | `anchor_reach` | None | source, start | - | the shot declares 2 tags (source, start); the reference's role is a semantic choice among them |
| s08-reach-to-land | `sha256:3c91965822a25dbe9894f06705ec7213f2b07663170d3d94b303d09f6c3668e6` | `touch` | None | source, start | - | the shot declares 2 tags (source, start); the reference's role is a semantic choice among them |
| s08-reach-to-land | `sha256:3668ff1a27f8843bd229a4046928d5ca935f7a5833ba72ad13f1b0ffbc5a5a67` | `anchor_land` | None | source, start | - | the shot declares 2 tags (source, start); the reference's role is a semantic choice among them |
| s08-reach-to-land | `sha256:22f9e19ef422f116eaaad127fc462d5395a7786072adecacd917f6a428362f4c` | `curious_body` | reference | source, start | - | the shot declares 2 tags (source, start); the reference's role is a semantic choice among them |
| s08-reach-to-land | `sha256:70bf6514912398cd1d48ee1f845b5d1d1000f04af7070749ea2bb9ec74183487` | `oldman_face` | reference | source, start | - | the shot declares 2 tags (source, start); the reference's role is a semantic choice among them |
| s08-reach-to-land | `sha256:0f568278e3dab0dd3edfb90a3421aa0c9076ab53fff0f4d4959d31b96d5ec423` | `tiny_man_sprite` | None | source, start | - | the shot declares 2 tags (source, start); the reference's role is a semantic choice among them |
| s08e-zoom-in | `sha256:3668ff1a27f8843bd229a4046928d5ca935f7a5833ba72ad13f1b0ffbc5a5a67` | `anchor_land` | None | start, voice | - | the shot declares 2 tags (start, voice); the reference's role is a semantic choice among them |
| s08e-zoom-in | `sha256:8a424df9ed46bea397c079f72bc96b42c9b938bfbcd3ddfada0414c7c44ceb5e` | `delighted_body` | reference | start, voice | voice | the shot declares 2 tags (start, voice); the reference's role is a semantic choice among them |
| s08e-zoom-in | `sha256:0f568278e3dab0dd3edfb90a3421aa0c9076ab53fff0f4d4959d31b96d5ec423` | `tiny_man_sprite` | reference | start, voice | voice | the shot declares 2 tags (start, voice); the reference's role is a semantic choice among them |
| s12m-mink-closeup | `sha256:6e9c72e315a12fe5d726724d8083eeeaed529734f88958947ad7713ff758d17c` | `delighted_head` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s12m-mink-closeup | `sha256:b847c3d9cac1925f84b4a77da2cf35a0f2a7cdd624fcd6558bf4809e9cac9f3f` | `delighted_pawdown_body` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s14-get-out | `sha256:460135efb00da73b93e1d96a2bbec2762e568261ee6311262967497502dae13d` | `lens_ref` | None | look, mask, source, voice | - | the shot declares 4 tags (look, mask, source, voice); the reference's role is a semantic choice among them |
| s15-jump | `sha256:6ef44393e55f4b5232efb22c400c296c373ee1bf39e6ce04307752a1615c5c23` | `fall` | None | source, start | - | the shot declares 2 tags (source, start); the reference's role is a semantic choice among them |
| s15-jump | `sha256:c230a2e9a96ac03888a5eeb385baa1a9df2cf08ee303c1efb77ab2adaf1224f3` | `previs` | reference | source, start | - | the shot declares 2 tags (source, start); the reference's role is a semantic choice among them |
| s15-jump | `sha256:d59703f30c909a7e517ca6b222e39928aebce00e84c8d85789725f73267c5b71` | `determined_body` | reference | source, start | - | the shot declares 2 tags (source, start); the reference's role is a semantic choice among them |
| s15-jump | `sha256:0f568278e3dab0dd3edfb90a3421aa0c9076ab53fff0f4d4959d31b96d5ec423` | `tiny_man_sprite` | reference | source, start | - | the shot declares 2 tags (source, start); the reference's role is a semantic choice among them |
| s16-watercolour | `sha256:fbd22a81512c0b48904d828edac24e0d487834158d9d252213a9d5e7c42b9f18` | `happy_body` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s16-watercolour | `sha256:0f568278e3dab0dd3edfb90a3421aa0c9076ab53fff0f4d4959d31b96d5ec423` | `tiny_man_sprite` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s17-yarn | `sha256:fbd22a81512c0b48904d828edac24e0d487834158d9d252213a9d5e7c42b9f18` | `happy_body` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s17-yarn | `sha256:0f568278e3dab0dd3edfb90a3421aa0c9076ab53fff0f4d4959d31b96d5ec423` | `tiny_man_sprite` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s18-paint | `sha256:fbd22a81512c0b48904d828edac24e0d487834158d9d252213a9d5e7c42b9f18` | `happy_body` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s18-paint | `sha256:0f568278e3dab0dd3edfb90a3421aa0c9076ab53fff0f4d4959d31b96d5ec423` | `tiny_man_sprite` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s19-pixel | `sha256:fbd22a81512c0b48904d828edac24e0d487834158d9d252213a9d5e7c42b9f18` | `happy_body` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s19-pixel | `sha256:0f568278e3dab0dd3edfb90a3421aa0c9076ab53fff0f4d4959d31b96d5ec423` | `tiny_man_sprite` | reference | start | - | the shot declares the single tag 'start', but carries 2 references; which one carries it is a semantic choice |
| s20-orb | `sha256:d59703f30c909a7e517ca6b222e39928aebce00e84c8d85789725f73267c5b71` | `determined_body` | reference | source, start | - | the shot declares 2 tags (source, start); the reference's role is a semantic choice among them |
| s20-orb | `sha256:8a424df9ed46bea397c079f72bc96b42c9b938bfbcd3ddfada0414c7c44ceb5e` | `delighted_body` | None | source, start | - | the shot declares 2 tags (source, start); the reference's role is a semantic choice among them |
| s22-wordmark | `sha256:b3844f9d9f5a2f85be5264aec301e6bde1ce3ab058d527fddc121dc4e11b8e85` | `ident` | None | - | - | shot names no h3 recipe and no method code; no declared tag |

Mask entries (3) and no voice entries were tagged mechanically (`use: mask` / `use: voice`), matching the
product's own `shot_plan._converted_plan`.

> **Product cross-check.** Running the product's own `shot_plan._converted_plan` on the real plans converts
> **22 / 24** and refuses **2** - `s01b-a-hands-closed` and `s01b-d-lens-closeup` - with
> `plan.takes[0].clip must be a non-empty string` (the TS-26 base-red issue). Those two plans carry legacy
> `takes[]` without a `clip`. This is a **pre-existing product-validator gap**, not a data fault introduced
> here; the stored-plan write path would refuse those two plans until TS-26 lands.

---

## Rollback plan

The rehearsal is additive data on disposable copies. The source `astrid-marketing@05977c5` was copied to
`/tmp/r18tags-rehearsal/marketing` before any work and never written to in place; the converted plans and the
JSON/REHEARSAL artifacts live only under this job's output directory. `sha256sum` of every source file was
recorded before and after the run: all **471** files match (`diff -r -x .git` is clean), so the source tree is
**byte-identical**. The 27 files of the shots directory:

| File | sha256 (before == after) |
| --- | --- |
| `README.md` | `4cad121804742f1ce72c4149666236c5791dbbdb8ca3742f55278816bbaea2a9` |
| `s01b-a-hands-closed.json` | `8655e27d7bf6b38c74f929d82d2861e45666a1d212bbd0cd37ed3935de1bf633` |
| `s01b-b-pill-hand.json` | `e38857ca147b4d789d7c6371afcd83a1308a3dd528b6fd2b2ade2abaaa1a4e68` |
| `s01b-c-old-man.json` | `ad809f3e0411729cf51cd3bab06415c3a9f31b3ac89e0ae4124a052b30d609ea` |
| `s01b-d-lens-closeup.json` | `5ceac77589ea8de17bdeb3405eb14e538fd66b6a651aa278b1a281cb4c2ec5f7` |
| `s01b-e-old-man.json` | `d40b4c8a38e4bf26964931ddff618ce02ae36864f6789b02ba92e9b0d0c048c1` |
| `s02-mink-in-palm.json` | `f114011998176a9c3b669aaccb76ddbc4afcddb953feb05e965ffc6a40e34428` |
| `s03-mink-in-glasses.json` | `87dcc2ac1ee59dc8cf0fba8e1ee17c6a22143ede99b3870815a1f36413902ff6` |
| `s04-unimpressed.json` | `39aed08b5454601abfdbd553a5dfc4c3749f5e4a03adb7ae55c8483c906968ac` |
| `s05-by-the-way.json` | `1d8970423021c50272d5adac3d8647aa28bbeb2e9883e9e7c61b5a31d598b607` |
| `s06a-guilt-up.json` | `7111a2673320bbaa7143f07e3ecbda80f3663b8abb6bff28e32e769929c57c27` |
| `s06b-guilt-down.json` | `f9a0092a78754bd92d801a49cce97a39df7f0a05454e1eb11c0c31cf0dc88283` |
| `s07-what-the-hell.json` | `c7d34fd8d417e824c65bc0607d9e862b8327dd9b4adc4f4845e7f13040fa5223` |
| `s08-reach-to-land.json` | `fb3bc05b64742eb09380520cea2e13f49907b8a43e1b60586d7926ac34b08f2b` |
| `s08e-zoom-in.json` | `80e3e84ce23aaf677a79984cf9204f12140d4959359a298e407b6d556f3cfea1` |
| `s12m-mink-closeup.json` | `df35ce8ee5e2f9a1fbaf7b18fcbaf3f8819c4d9d3a4155f989cd123fae4a9ca4` |
| `s13-annoyed.json` | `6df1659862a09800299e1788110f0733c8bb650d4bf1846b33cc3ce9191344f3` |
| `s14-get-out.json` | `f3df4e3f8dc92742aaf48116787c34ed27022ffcc3148a6ea4805780147216dc` |
| `s15-jump.json` | `38f22d434a8b182b4b80d6834741b72da5a090f3044d2c2d270ad74575c85fc7` |
| `s16-watercolour.json` | `c19a3e153780fa8e5b176f6bdb3edebdc30359c4ca094a4d85ff779c2b6ae6b1` |
| `s17-yarn.json` | `d92a5122bb5ef513d15a60c706d10d30174eb2829d676b5fdbf96b14ad760b7d` |
| `s18-paint.json` | `ea82d096474069c80dd9bbf63f028500e5eba0b5964ef77db1ba47c6a5de4a5c` |
| `s19-pixel.json` | `1934f3811c6d16b277208ba73a2b6efb81d5fe1312357e244be6d49d77dc9627` |
| `s20-orb.json` | `d1ae061d86e2333605338dd1df9189f2f5221f8123dad6be1e98e909f2b7b20d` |
| `s22-wordmark.json` | `944e55b2b1434e37cadc7b9b93e16c0762721e3a51513cfd0c4f01560195087b` |
| `voice-guide.json` | `ece849c523495a8888517549d12bdfaba32d8908905f5f43b3de4821e4e3bdac` |
| `voice-oldman.json` | `e6da53c23313ec7f81bfc6713ba319b29433b10982008fb3cadb24c3e3a35290` |

Aggregate (sorted `sha256sum` of the shots directory): `a91a0016473f7691db225796dfa973da7cb41be6e43f6ff340c0e7f732501171`.
No remote was pushed to; no credentials were used.

