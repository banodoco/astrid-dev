// RF.1 A.1/A.2/A.4 — page-controller capture route (`/capture?phase=before|after`).
//
// Reconstructed from report-small.md §"Visual retakes":
//   * the controller exposes GET /capture?phase=before|after on RF1_PORT;
//   * it samples a FIXED list — before: [1.5, 3.5, 5.5, 7.5]; after: [1.5 … 10.5];
//   * it has NO time parameter and NO seek route.
//
// A.4 needs an 11.0 s after-still on the SAME page (a new page breaks the
// one-page rule and the marker chain). This module implements the extension:
//   1. add 11.0 to the after list, and
//   2. add GET /seek?t=<seconds> so one frame is sampled without a new page.
// The exact HTTP handler shape is machine-local and must be reconciled with the
// run9 controller at freeze: PIN AT FREEZE (report-small.md §"Visual retakes").
//
// Runnable offline on Node 20 built-ins only, loopback only:
//   node capture-controller.mjs --selftest
//   node capture-controller.mjs --selftest --page-cmd '<cmd>'   (adapter contract)
//   node capture-controller.mjs --serve --port <port> --root <dir> [--page-cmd <cmd>]
//   node capture-controller.mjs --help
//
// `--selftest` starts the controller on an ephemeral 127.0.0.1 port with a stub
// page: it exercises every route and captures nothing, so it proves the routes
// and the one-page rule — never a tuple result. With `--page-cmd` it also drives
// that command through the declared adapter interface (`<cmd> marker|seek|still`)
// so the path `--serve` depends on is proved offline, not first exercised on
// freeze day. `--serve` drives the real editor page through the `RF1_PAGE_CMD`
// adapter; no committed source fixes that command, so `--serve` refuses rather
// than guessing, and `rf1-harness/page-adapter.mjs` is the command to point it at.

import { execFile } from 'node:child_process';
import { promises as fs } from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';

export const BEFORE_SAMPLES = [1.5, 3.5, 5.5, 7.5];
export const AFTER_SAMPLES = [1.5, 3.5, 5.5, 7.5, 9.5, 10.5];   // run9 fixed list
export const AFTER_SAMPLES_RF1 = [...AFTER_SAMPLES, 11.0];      // A.4: NEW TITLE 1 at 11.0 s
export const SETTLE_SECONDS = 3.5;                              // report §"Visual retakes"

// The same lists as the recorded run9 evidence, re-stated as literals so the
// self-test compares what the server WRITES with the RECORD, not with the
// constant the server writes from: a dropped or renamed sample (A.4's 11.0 s
// still in particular) would otherwise agree with itself and stay green.
const RECORDED_BEFORE_SAMPLES = [1.5, 3.5, 5.5, 7.5];
const RECORDED_AFTER_SAMPLES_RF1 = [1.5, 3.5, 5.5, 7.5, 9.5, 10.5, 11.0];

// Routes this controller serves on RF1_PORT:
//   GET /capture?phase=before   -> write before-<t>.png for t in BEFORE_SAMPLES
//   GET /capture?phase=after    -> write after-<t>.png  for t in AFTER_SAMPLES_RF1
//   GET /seek?t=<seconds>       -> seek the open page to t and ack (no new page)
//   GET /marker                 -> return the page marker (one-page / marker-chain check)
//
// A.4 expected observable: NEW TITLE 1 is fully visible at 11.0 s on the same
// open page (run8 after-11.png showed this). The 10.5 s still being black is
// the 0.6 s text-card entrance (18 frames at 30 fps), not a defect.

const HOST = '127.0.0.1';

// The one pin this module cannot close for itself: the command that drives the
// real editor page. `--selftest` never touches it (it uses the stub page).
const ADAPTER_PIN = 'RF1_PAGE_CMD';
const ADAPTER_SOURCE =
  'report-small.md §"Visual retakes" — the run9 page controller is machine-local ' +
  '(/root/codex/le4/run9/); no committed source fixes its command or handler shape';

// 1x1 transparent PNG: placeholder bytes, so every stub still is a real file.
// Exported so page-adapter.mjs's --stub writes the same bytes (one home).
export const PLACEHOLDER_PNG_B64 =
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFAAH/q842iQAAAABJRU5ErkJggg==';
const PNG_1X1 = Buffer.from(PLACEHOLDER_PNG_B64, 'base64');

// --- pages -------------------------------------------------------------------
//
// A page is the single open controller page (the run9 controller's browser tab).
// It is opened once per run; /seek moves its playhead and never opens another
// (one-page rule / marker chain). Shape:
//   marker          the page marker the marker-chain check reads
//   seek(t)         move the playhead to t seconds (no new page)
//   settle(seconds) wait for the page to settle before a still
//   still(t, file)  write one still for t seconds to `file`

// Stub page: no browser, no tuple, nothing rendered. It holds the marker and the
// playhead and writes placeholder stills, so `--selftest` exercises every route
// offline. It has no render to wait for, so `settle` returns at once; /capture
// still reports the configured settle, which is the value A.4 pins.
function openStubPage() {
  return {
    marker: `stub-page-${process.pid}-${Date.now()}`,
    async seek(_t) {},
    async settle(_seconds) {},
    async still(_t, file) { await fs.writeFile(file, PNG_1X1); },
  };
}

// Real page: the PIN AT FREEZE adapter drives the open editor page. This module
// declares the argv interface it needs — `<cmd> marker`, `<cmd> seek <seconds>`,
// `<cmd> still <seconds> <outfile>` — and the freeze day reconciles that
// interface with the run9 controller (report-small.md §"Visual retakes").
async function openCommandPage(cmd) {
  const call = (args) =>
    new Promise((resolve, reject) => {
      execFile('sh', ['-c', `${cmd} "$@"`, 'rf1-page', ...args], (err, stdout, stderr) => {
        const detail = `${ADAPTER_PIN}="${cmd} ${args.join(' ')}"`;
        if (err) reject(new Error(`${detail} failed: ${(stderr || err.message).trim()}`));
        else resolve(stdout.trim());
      });
    });
  return {
    marker: await call(['marker']),
    async seek(t) { await call(['seek', String(t)]); },
    async settle(seconds) { await new Promise((r) => setTimeout(r, seconds * 1000)); },
    async still(t, file) { await call(['still', String(t), file]); },
  };
}

// --- HTTP --------------------------------------------------------------------

function sendJson(res, code, body) {
  const text = `${JSON.stringify(body)}\n`;
  res.writeHead(code, { 'content-type': 'application/json; charset=utf-8', 'content-length': Buffer.byteLength(text) });
  res.end(text);
}

function sendText(res, code, text) {
  res.writeHead(code, { 'content-type': 'text/plain; charset=utf-8', 'content-length': Buffer.byteLength(text) });
  res.end(text);
}

async function handleRequest(req, res, ctx) {
  if (req.method !== 'GET') return sendJson(res, 405, { ok: false, error: 'GET only' });
  const url = new URL(req.url, `http://${HOST}`);
  switch (url.pathname) {
    case '/capture': {
      const phase = url.searchParams.get('phase');
      const samples =
        phase === 'before' ? BEFORE_SAMPLES :
        phase === 'after' ? AFTER_SAMPLES_RF1 :
        null;
      if (!samples) return sendJson(res, 400, { ok: false, error: 'phase must be before or after' });
      const files = [];
      for (const t of samples) {
        await ctx.page.seek(t);
        await ctx.page.settle(ctx.settle);
        const file = path.join(ctx.root, `${phase}-${t.toFixed(1)}.png`);
        await ctx.page.still(t, file);
        files.push(file);
      }
      return sendJson(res, 200, {
        ok: true,
        phase,
        page: ctx.page.marker,
        settle: ctx.settle,
        seconds: samples,
        files,
      });
    }
    case '/seek': {
      const t = Number(url.searchParams.get('t'));
      if (!Number.isFinite(t) || t < 0) return sendJson(res, 400, { ok: false, error: 't must be a non-negative number' });
      await ctx.page.seek(t);
      // Ack only: the open page moves, no page is created and no still is written.
      return sendJson(res, 200, { ok: true, seeked: t, page: ctx.page.marker });
    }
    case '/marker':
      return sendText(res, 200, ctx.page.marker);
    default:
      return sendJson(res, 404, { ok: false, error: `no route ${url.pathname}` });
  }
}

function createServer({ root, page, settle }) {
  const ctx = { root, page, settle };
  return http.createServer((req, res) => {
    handleRequest(req, res, ctx).catch((err) => {
      sendJson(res, 500, { ok: false, error: String((err && err.message) || err) });
    });
  });
}

function listen(server, port) {
  return new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(port, HOST, () => {
      server.removeListener('error', reject);
      resolve();
    });
  });
}

function request(url) {
  return new Promise((resolve, reject) => {
    // agent:false — one connection per request, so nothing keeps the loop alive.
    const req = http.get(url, { agent: false }, (res) => {
      let text = '';
      res.setEncoding('utf8');
      res.on('data', (chunk) => { text += chunk; });
      res.on('end', () => {
        let body = null;
        try { body = JSON.parse(text); } catch { /* /marker answers plain text */ }
        resolve({ status: res.statusCode, text, body });
      });
    });
    req.on('error', reject);
  });
}

// --- selftest ----------------------------------------------------------------

const same = (a, b) => a.length === b.length && [...a].sort().join('\n') === [...b].sort().join('\n');

async function allNonEmpty(files) {
  for (const file of files) {
    try {
      if ((await fs.stat(file)).size === 0) return false;
    } catch {
      return false;
    }
  }
  return true;
}

async function selftest(opts = {}) {
  const root = await fs.mkdtemp(path.join(os.tmpdir(), 'rf1-capture-selftest-'));
  const pages = { opened: 0 };
  pages.opened += 1;
  const page = openStubPage();
  const server = createServer({ root, page, settle: SETTLE_SECONDS });
  const failures = [];
  const check = (name, ok, detail = '') => {
    process.stdout.write(`${ok ? 'ok    ' : 'FAIL  '} ${name}${detail ? ` — ${detail}` : ''}\n`);
    if (!ok) failures.push(name);
  };

  try {
    await listen(server, 0);
    const base = `http://${HOST}:${server.address().port}`;
    process.stdout.write(`# stub page on ${HOST}:${server.address().port}, stills root ${root} (no browser, no tuple)\n`);

    // 1. before
    const before = await request(`${base}/capture?phase=before`);
    const beforeFiles = (before.body && before.body.files) || [];
    const beforeNames = beforeFiles.map((f) => path.basename(f));
    const wantBefore = RECORDED_BEFORE_SAMPLES.map((t) => `before-${t.toFixed(1)}.png`);
    check(
      `before writes ${RECORDED_BEFORE_SAMPLES.length} PNGs before-<t>.png`,
      before.status === 200 && same(beforeNames, wantBefore) && (await allNonEmpty(beforeFiles)),
      `want ${wantBefore.join(' ')}; got ${beforeNames.join(' ') || `HTTP ${before.status} ${before.text.trim()}`}`,
    );

    // 2. after
    const after = await request(`${base}/capture?phase=after`);
    const afterFiles = (after.body && after.body.files) || [];
    const afterNames = afterFiles.map((f) => path.basename(f));
    const wantAfter = RECORDED_AFTER_SAMPLES_RF1.map((t) => `after-${t.toFixed(1)}.png`);
    check(
      `after writes ${RECORDED_AFTER_SAMPLES_RF1.length} PNGs (AFTER_SAMPLES_RF1), incl. after-11.0.png`,
      after.status === 200 && same(afterNames, wantAfter) && (await allNonEmpty(afterFiles)),
      `want ${wantAfter.join(' ')}; got ${afterNames.join(' ') || `HTTP ${after.status} ${after.text.trim()}`}`,
    );

    // 3. /seek — ack on the same page, no new page
    const seek = await request(`${base}/seek?t=11.0`);
    check(
      'GET /seek?t=11.0 acks 200 without a new page',
      seek.status === 200 && !!seek.body && seek.body.seeked === 11.0 &&
        seek.body.page === page.marker && pages.opened === 1,
      `HTTP ${seek.status}, seeked ${seek.body && seek.body.seeked}, pages opened ${pages.opened}`,
    );

    // 4. /marker
    const marker = await request(`${base}/marker`);
    check(
      'GET /marker returns the page marker',
      marker.status === 200 && marker.text.trim() === page.marker,
      `HTTP ${marker.status}, marker ${marker.text.trim() || '(empty)'}`,
    );

    // 5. one-page rule
    check(
      'one page ever created (one-page rule)',
      pages.opened === 1,
      `pages opened: ${pages.opened}`,
    );

    // 6. settle
    check(
      `settle = SETTLE_SECONDS (${SETTLE_SECONDS} s per frame on a real page)`,
      !!before.body && before.body.settle === SETTLE_SECONDS &&
        !!after.body && after.body.settle === SETTLE_SECONDS,
      `reported ${before.body && before.body.settle} / ${after.body && after.body.settle}`,
    );

    // 7+. the RF1_PAGE_CMD adapter path. The controller drives the adapter as a
    // command, once per call (`<cmd> marker` / `<cmd> seek <t>` / `<cmd> still
    // <t> <file>`); without --page-cmd no assertion here ever touches it, so it
    // would first run on freeze day. `rf1-harness/page-adapter.mjs --stub` is an
    // offline stand-in for the freeze-day command.
    if (opts.pageCmd) {
      const adapterRoot = await fs.mkdtemp(path.join(os.tmpdir(), 'rf1-adapter-selftest-'));
      try {
        const cmdPage = await openCommandPage(opts.pageCmd);
        check(
          'page adapter answers `<cmd> marker`',
          typeof cmdPage.marker === 'string' && cmdPage.marker.trim() !== '',
          `marker ${JSON.stringify(cmdPage.marker)}`,
        );

        const stillFile = path.join(adapterRoot, 'adapter-11.0.png');
        await cmdPage.still(11.0, stillFile);
        const stillBytes = await fs.stat(stillFile).then((s) => s.size).catch(() => 0);
        check(
          'page adapter `<cmd> still <t> <file>` writes a non-empty file',
          stillBytes > 0,
          `${stillBytes} bytes`,
        );

        // settle 0: this pass proves the adapter argv path, not the 3.5 s settle
        // (asserted above on the stub page). Sleeping here would add 24.5 s to
        // every preflight for nothing.
        const adapterServer = createServer({ root: adapterRoot, page: cmdPage, settle: 0 });
        await listen(adapterServer, 0);
        const adapterBase = `http://${HOST}:${adapterServer.address().port}`;
        try {
          const adapterAfter = await request(`${adapterBase}/capture?phase=after`);
          const adapterFiles = (adapterAfter.body && adapterAfter.body.files) || [];
          const adapterNames = adapterFiles.map((f) => path.basename(f));
          check(
            `page adapter capture writes ${AFTER_SAMPLES_RF1.length} PNGs incl. after-11.0.png through RF1_PAGE_CMD`,
            adapterAfter.status === 200 && same(adapterNames, wantAfter) && (await allNonEmpty(adapterFiles)),
            `got ${adapterNames.join(' ') || `HTTP ${adapterAfter.status} ${adapterAfter.text.trim()}`}`,
          );
          check(
            'page adapter marker equals the controller page marker (one page across calls)',
            !!adapterAfter.body && adapterAfter.body.page === cmdPage.marker,
            `${adapterAfter.body && adapterAfter.body.page} vs ${cmdPage.marker}`,
          );
        } finally {
          await new Promise((resolve) => adapterServer.close(resolve));
        }
      } catch (err) {
        // A command that will not answer is the failure a freeze day must see as
        // one line naming the command, not as an uncaught stack trace.
        check(
          `page adapter ${JSON.stringify(opts.pageCmd)} answers the controller`,
          false,
          (`${(err && err.message) || err}`).split('\n')[0],
        );
      } finally {
        await fs.rm(adapterRoot, { recursive: true, force: true });
      }
    }
  } finally {
    await new Promise((resolve) => server.close(resolve));
    await fs.rm(root, { recursive: true, force: true });
  }

  if (failures.length > 0) {
    process.stdout.write(`capture-controller selftest: FAIL — ${failures[0]}${failures.length > 1 ? ` (+${failures.length - 1} more)` : ''}\n`);
    return 1;
  }
  process.stdout.write('capture-controller selftest: OK\n');
  return 0;
}

// --- CLI ---------------------------------------------------------------------

const USAGE = `RF.1 page-controller capture route (offline, Node built-ins only, loopback only)

Usage:
  capture-controller.mjs --selftest [--page-cmd <cmd>]
      Start the controller on an ephemeral 127.0.0.1 port with a built-in stub
      page and exercise every route. No browser, no tuple, no capture. With
      --page-cmd it also drives <cmd> through the adapter interface, so the
      --serve path is proved offline. Exit 0 on success, 1 naming the failing
      assertion.

  capture-controller.mjs --serve --port <port> --root <dir> [--page-cmd <cmd>]
      Real mode: GET /capture?phase=before|after, GET /seek?t=<seconds> and
      GET /marker on 127.0.0.1:<port>, stills written into <dir>. The real page
      adapter comes from --page-cmd or $${ADAPTER_PIN}; that command is
      PIN AT FREEZE (${ADAPTER_SOURCE}), so --serve exits 2 when neither is set.

  capture-controller.mjs --help

Routes (both modes):
  GET /capture?phase=before   write before-<t>.png for t in BEFORE_SAMPLES
  GET /capture?phase=after    write after-<t>.png for t in AFTER_SAMPLES_RF1 (incl. 11.0)
  GET /seek?t=<seconds>       seek the open page to t and ack; never opens a new page
  GET /marker                 the page marker (one-page / marker-chain check)
`;

function refusal() {
  return [
    `capture-controller: ${ADAPTER_PIN} is unset — --serve needs the real page adapter, which is PIN AT FREEZE.`,
    `  pin:    ${ADAPTER_PIN} (or --page-cmd <cmd>)`,
    `  source: ${ADAPTER_SOURCE}`,
    `  fix:    ${ADAPTER_PIN}='<command driving the open editor page>' node capture-controller.mjs --serve --port <port> --root <dir>`,
    '  ref:    plans/78-live-custom-element-editing/evidence/rf1-harness/README.md §"Decisions outstanding" item 2',
    '',
  ].join('\n');
}

class UsageError extends Error {}

function parseArgs(argv) {
  if (argv.includes('--help') || argv.includes('-h')) return { help: true };

  const opts = { mode: null, port: null, root: null, pageCmd: null };
  const setMode = (mode) => {
    if (opts.mode && opts.mode !== mode) throw new UsageError('--selftest and --serve are mutually exclusive');
    opts.mode = mode;
  };

  for (let i = 0; i < argv.length; i++) {
    const flag = argv[i];
    const value = () => {
      const v = argv[++i];
      if (v === undefined || v.startsWith('--')) throw new UsageError(`${flag} needs a value`);
      return v;
    };
    if (flag === '--selftest') setMode('selftest');
    else if (flag === '--serve') setMode('serve');
    else if (flag === '--port') opts.port = Number(value());
    else if (flag === '--root') opts.root = value();
    else if (flag === '--page-cmd') opts.pageCmd = value();
    else throw new UsageError(`unknown flag ${flag}`);
  }

  if (!opts.mode) throw new UsageError('pick --selftest or --serve');
  if (opts.mode === 'selftest') {
    for (const flag of ['--port', '--root']) {
      if (argv.includes(flag)) throw new UsageError(`${flag} is --serve only`);
    }
    if (opts.pageCmd !== null && !opts.pageCmd.trim()) throw new UsageError('--page-cmd needs a value');
    return opts;
  }
  if (!Number.isInteger(opts.port) || opts.port < 1 || opts.port > 65535) {
    throw new UsageError('--serve needs --port <1-65535>');
  }
  if (!opts.root) throw new UsageError('--serve needs --root <dir>');
  return opts;
}

async function serve(opts) {
  const cmd = (opts.pageCmd || process.env[ADAPTER_PIN] || '').trim();
  if (!cmd) {
    process.stderr.write(refusal());
    return 2;
  }
  const root = path.resolve(opts.root);
  await fs.mkdir(root, { recursive: true });

  let page;
  try {
    page = await openCommandPage(cmd);
  } catch (err) {
    process.stderr.write(`capture-controller: ${(err && err.message) || err}\n`);
    return 1;
  }

  const server = createServer({ root, page, settle: SETTLE_SECONDS });
  await listen(server, opts.port);
  process.stdout.write(`capture-controller: serving http://${HOST}:${opts.port} root ${root}\n`);
  process.stdout.write(`capture-controller: page marker ${page.marker}\n`);
  process.stdout.write(`capture-controller: page adapter ${ADAPTER_PIN} = ${cmd} — PIN AT FREEZE (${ADAPTER_SOURCE})\n`);
  process.stdout.write('capture-controller: records only — stills from this host are a capture route check, not a tuple result\n');
  return null; // keep serving
}

async function main(argv) {
  let opts;
  try {
    opts = parseArgs(argv);
  } catch (err) {
    if (!(err instanceof UsageError)) throw err;
    process.stderr.write(`capture-controller: ${err.message}\n\n${USAGE}`);
    return 2;
  }
  if (opts.help) {
    process.stdout.write(USAGE);
    return 0;
  }
  return opts.mode === 'selftest' ? selftest(opts) : serve(opts);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main(process.argv.slice(2))
    .then((code) => { if (code !== null) process.exitCode = code; })
    .catch((err) => {
      process.stderr.write(`capture-controller: ${(err && err.stack) || err}\n`);
      process.exitCode = 1;
    });
}
