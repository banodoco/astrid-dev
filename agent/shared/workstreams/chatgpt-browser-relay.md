---
description: Drive ChatGPT in the owner's Chrome through the OMP browser relay, verify delivery, and recover missing relay targets without taking over another lane's tabs.
---

# Drive ChatGPT through the OMP browser relay

## When to use

When a dispatcher or another authorized session starts, resumes, nudges or inspects a ChatGPT worker in the owner's signed-in Chrome. Use this with the role's task procedure; this page owns browser control and recovery, not card admission, model choice or delivery policy.

**Release 17 (owner, 11 Dec 2026).** Core, H3 and Dependable use this route for all ChatGPT authors, reviews, deliveries and receipt checks. The dispatcher and orchestrator coordinate on their lane board before recovering a missing target. Each thread owns its own work tabs. Keep the existing slots and role permissions. Muse Ember runs headlessly under the [Ember procedure](../../roles/dispatcher/ember.md).

**Codex startup.** Use the OMP BrowserTool with the relay enabled. If the tool is not exposed directly, the Lead supplies the verified local OMP launcher to the session. A missing native Codex Chrome provider does not establish a relay outage. Check the lane sentinel, then open a temporary background tab and verify the ChatGPT composer and model selector before attempting an authorized send. Close only that temporary tab. Report the exact blocker if the driver or the requested model is unavailable. A successful preflight is never a delivery receipt.

## Outcome

Every action uses the intended tab, every send is verified by the role's delivery check, live writer tabs stay open, and a missing relay target is recovered automatically where the host permits it. No session adopts or closes another lane's tab.

## Inputs

- Chrome with the OMP Browser Relay extension connected at `http://127.0.0.1:9224`.
- One pinned sentinel per lane: `https://example.com/?omp-sentinel-<lane>`.
- The recorded chat URL for an existing worker, and the card's route instructions for a new one.
- The role page's delivery check and dead-chat rules.

One writer per tab; one lane per sentinel. `action: "close"` releases only the OMP driver, while `page.close()` really closes a tab. A target missing from the relay is not proof that its chat closed. If the list shows the lane sentinel but the standard driver cannot find it, use the Lead’s verified exact-target OMP launcher after coordinated recovery. Require one page at the exact lane URL. Stop on zero or multiple matches. Count recovery across both roles and the Lead so a handoff never repeats the same restart.

## Procedure

1. **Preflight.** Read `/json/version` and `/json/list`. A 503 or refused version request means the extension is unavailable; ask the owner to reload it at `chrome://extensions`. Do not substitute another browser or profile.
2. **Adopt the lane sentinel.** Always supply both `target` and `url`:

   ```json
   {"action":"open","name":"tick","app":{"relay":true,"target":"omp-sentinel-<lane>"},"url":"https://example.com/?omp-sentinel-<lane>","wait_until":"domcontentloaded","timeout":60}
   ```

   `open` adopts and navigates an existing tab; it does not create the first tab. Never adopt a peer's writer or an owner's unrelated tab to obtain a starting point.
3. **Create or open the work tab.** From the adopted sentinel, use a new background page for a new chat or for reopening a recorded URL:

   ```js
   const work = await page.browser().newPage({ background: true });
   await work.goto(chatUrl, { waitUntil: "domcontentloaded" });
   ```

   Use the card's specified ChatGPT mode and model. Do not bring the tab to the foreground; reads, typing and clicks work in hidden tabs.
4. **Send and verify.** Write into `div.ProseMirror` with `tab.type` or `tab.fill`, confirm the draft, and send. Follow the role's delivery check in a fresh tab before posting an ACK; a queued or unverified send is not delivered.
5. **Release only the driver.** Use `action: "close"` when finished. Never call `page.close()` on a sentinel or live writer. Close only a disposable verification tab created by your own session.
6. **Recover missing targets once per tick.** If the sentinel or an expected writer is absent—even when `/json/list` is nonempty—or a detached-frame/extension-RPC error makes it unusable:
   1. Save the current target list and restart the managed relay once:

      ```sh
      omp ps restart omp.browser.relay --global=browser-relay
      ```

      Do not restart Chrome, kill an unverified PID or loop the restart. Wait for `/json/version` to return 200, then read `/json/list` again.
   2. If the sentinel is still missing on the owner's macOS host, recreate it without adopting another tab:

      ```sh
      /usr/bin/open -g -a "Google Chrome" "https://example.com/?omp-sentinel-<lane>"
      ```

      Poll `/json/list` for up to 30 seconds. On a host without `/usr/bin/open`, ask the owner to open the sentinel instead.
   3. If a writer is still missing after the sentinel works, reopen its exact recorded chat URL once through the same `/usr/bin/open -g -a "Google Chrome" "<recorded-url>"` route. Inspect what loads before applying the role's dead-chat rules; never infer death from the relay list alone.
   4. If recovery still fails, post `BLOCKED` with the missing targets, available target ids, before/after lists and every action taken. Continue non-browser work. Do not retry the restart or open duplicates in the same tick.
7. **Record recovery.** In the tick STATUS, name every recreated sentinel/writer and the relay restart result. Preserve chat links, board records and branches throughout recovery.

## Completion

The intended chat is visible and its history loads, any required message passed the role's fresh-tab delivery check, and the driver was released without closing the writer. Automatic recovery used at most one managed relay restart and one reopen per missing target. No peer or owner tab was adopted, navigated or closed.
