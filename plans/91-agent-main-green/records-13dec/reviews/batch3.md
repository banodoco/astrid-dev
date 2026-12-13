MERGE

Batch 3 review: ag/91-batch3 b4ab79be0 vs ag/91-batch2 73b1658c0 (8 files, +122/-28). Static review only: no worker env exists (agent-pytest.sh: "ENV: run agent-setup.sh first"; no *.env under /home/user/wt), and none was set up.

Whole batch
- Each card has one commit on ag/91-batch2. Every touched file at HEAD is byte-identical to its task branch, so the merges added nothing. Files do not overlap between cards, so the merges cannot interact.
- Nothing touches ci/*, tests/lanes.py, pytest config, conftest, pyproject, baselines or ceilings, or scripts/claim_runpod_5090_backup.py and its test.
- No skip, xfail, deselect, marker, timeout, sleep or retry is added. No assertion is removed or loosened. No product code special-cases tests.
- I dated each source commit against the old lines with blame in the full clone.

AG-P1af1 (test_pack_run_cli_choices.py): OK
- Removes only the sprite_sheet ai_upscale_provider row. That row is from 71d43e003 (14 Oct). The flag was retired in d4665c5c3 (5 Nov), and at base run.py has no "ai.upscale" string.
- The new refusal test passes the required --animation and --subject, so SystemExit 2 can only come from the unrecognized flag. It also asserts stderr names --ai-upscale-provider. Matches card note D5.

AG-C238f3 (test_e2_publication_contract_roundtrip.py): OK
- The 2-output counts and sets are from cc8cc812e/e4a7bd515 (Sep 2026). The source, 83eaa2402 (12 Nov), postdates them.
- Counts are now exact at 4, and the filename sets are exact. Log variant keys are asserted exactly as {job.stdout, job.stderr}. Every per-product assertion is kept unchanged. New per-log assertions on uploads and managed outputs check port, media type, size 0, empty digest, fence, epoch and provenance.
- The card's hypothesis said the logs were temporary. The worker corrected this, and the code agrees: generic_host.py:10156 defaults durability to "durable", and test_host_log_outputs.py:179-194 only covers a log explicitly declared temporary. So asserting "durable" is right.
- Nit, not blocking: settled_log.get("durability", "durable") accepts a missing key. It matches the settled-row shape (the product rows carry no durability either), and the managed rows assert durability == "durable" strictly.

AG-C241f2 (test_static_mask_preflight.py): OK
- Line :159 is from b70a00db8 (30 Oct). The source, f9276d16c (19 Nov), postdates it.
- The count now covers manifest assets bound to bundle.workflow.inputs, with a comment citing the commit, exactly as the card prescribes.
- Two new assertions check that permission_mask_0 is not uploaded and that the staged mask is uploaded exactly once. That replaces the count with a stronger check.
- The mask_upload, queue_records and object_info-order assertions are kept. The [unbound_picker] row is untouched.

AG-C241f3 (4 x workflows/seitanism_h3_av_extension*/workflow.py, product data): OK
- Only the 5 URL lines per file change, from /resolve/main/ to the revision e5eb578a… on the same paths.
- The URL lines match 60a1cba09 (29 Oct, the deliberate pin) in all four files. That pin was lost in merge d4ab21d20 (31 Oct).
- models.lock.json at base records e5eb578a… 5 times. No /resolve/main/ is left in any seitanism_h3_av_extension* workflow. The later runtime-requirements changes in these files are kept. The guard test is untouched.
- GLM x1 confirmed this. Known residual: the id stays red at test_workflow_model_urls.py:153 on astrid/packs/h3_av/workflows/native_h3_continuation_refs (Ref2V turbo LoRA ≠ lock). That file is outside this card's scope and needs its own product-bug card, not a hidden failure.

AG-C275 (test_https_transport.py): OK
- Adds session_ref="comfyui" to the stand-in reference at :227. That line is from 2fbd3819e (27 Oct 19:33); prepared_task.py:637-638, which reads the field, is from 88d37a284 (27 Oct 23:21), so the source is later.
- The real reference always carries session_ref. No assertion changes. Verifier: FIXED 3.

Required changes: none.
Follow-ups (not blockers for this merge):
1. Card the native_h3_continuation_refs FL2V/Ref2V LoRA URL mismatch that keeps test_h3_workflow_model_urls_match_lock red.
2. Run this batch's 5 ids in a real lanes env before promotion. This review could not execute them.
