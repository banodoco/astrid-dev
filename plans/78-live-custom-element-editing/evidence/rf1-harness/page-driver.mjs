// RF.1 A.1/A.2/A.4 — the page driver behind `RF1_PAGE_DRIVER`.
//
// `page-adapter.mjs` (the committed command behind `RF1_PAGE_CMD`) declares one
// interface and drives it once per call:
//
//     openPage() -> { marker, seek(t), still(t, file), reads() }
//
// Nothing implemented that interface: the adapter's real mode imported a module
// the freeze day had to supply, so the driver path would first run on the
// freeze-day tuple. This module is that interface, over the browser's own
// DevTools Protocol — the mechanism the run-sheet names ("the page URL, CDP port
// and selector"). It attaches to a page that is ALREADY open and never launches
// one, keeping the one-page rule A.4 depends on.
//
// Reach is pinned, not guessed (env.sh):
//   RF1_CDP_URL    the browser's CDP HTTP endpoint, e.g. http://127.0.0.1:9222
//   RF1_EDITOR_URL the open editor page's URL; when unset the driver requires
//                  exactly one page (the one-page rule)
//   RF1_SEEK_JS    the page expression that moves the playhead, with the
//                  literal `__RF1_T__` standing for the seconds
//   RF1_READS_JS   the page expression that returns this run's own three reads
//                  (the accepted response, the post-commit history read and the
//                  admitted-live-refs read) as one JSON object; seek()/still()
//                  do not need it, reads() refuses without it
// The marker is the CDP target id — the browser's own stable id for the page,
// identical across processes because every call attaches to the same page — so
// the marker chain needs no editor DOM at all.
//
// Modes:
//   --stub-server [--port <n>] [--port-file <path>]
//               offline CDP endpoint (loopback only, no browser): serves
//               /json/list and speaks Runtime.evaluate + Page.captureScreenshot,
//               so the adapter can be driven through this driver without the
//               editor. It answers `__rf1Seek(<t>)` by moving a virtual clock.
//   --selftest  proves the driver against that stub endpoint offline.
//   --help
//
// Zero dependencies, Node built-ins only. The client needs a global WebSocket
// (Node >= 20.10); the driver refuses loudly where it is missing.

import crypto from 'node:crypto';
import fs from 'node:fs/promises';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

import { PLACEHOLDER_PNG_B64 } from './capture-controller.mjs';

const PIN_CDP = 'RF1_CDP_URL';
const PIN_EDITOR = 'RF1_EDITOR_URL';
const PIN_SEEK = 'RF1_SEEK_JS';
const PIN_READS = 'RF1_READS_JS';
const PLACEHOLDER = /^(PIN_AT_FREEZE|TO_BE_PINNED)/i;
const SEEK_MARKER = '__RF1_T__';

const PNG_PLACEHOLDER = Buffer.from(PLACEHOLDER_PNG_B64, 'base64');

// The stub page's own reads: page-shaped, consistent, and obviously not the
// accepted run's — so `page-adapter reads` → this driver → CDP → stdout is
// exercised end to end offline without the editor. Never a tuple result.
const STUB_READS = {
  receipt: {
    ok: true,
    status: 'accepted',
    receipt: { receipt_id: 'txn-stub', result: { accepted_revision_id: 'authoring-parent-revision-stub' } },
    data: { accepted_publication_id: 'txn-stub' },
  },
  history: [{ revision_id: 'authoring-parent-revision-stub', publication_id: 'txn-stub' }],
  refs: { 'le4-stub': { id: 'le4-stub', packId: 'project_stub', revision: 'sha256:stub', kind: 'effect' } },
};

class PinError extends Error {}

const PIN_SOURCE =
  'report-small.md §"Visual retakes" / §"Files, PIDs, ports" — the run9 page ' +
  'controller is machine-local (/root/codex/le4/run9/); no committed source ' +
  'fixes the editor page URL, CDP port or selector';

function pinRefusal(pin, what) {
  return [
    `page-driver: ${pin} is unset — real mode needs ${what}, which is PIN AT FREEZE.`,
    `  pin:    ${pin}`,
    `  source: ${PIN_SOURCE}`,
    `  ref:    plans/78-live-custom-element-editing/evidence/rf1-harness/README.md §"Decisions outstanding" item 4`,
    '',
  ].join('\n');
}

// --- CDP client --------------------------------------------------------------

// Find the open page: never `/json/new`, only the list of what is already there.
// Exported for chat-driver.mjs, which needs the same one-page rule and CDP client.
export async function findTarget(cdpUrl, editorUrl) {
  let list;
  try {
    const res = await fetch(new URL('/json/list', cdpUrl));
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    list = await res.json();
  } catch (err) {
    throw new Error(
      `could not reach the browser CDP endpoint ${PIN_CDP}=${cdpUrl} (/json/list): ${err.message}`,
    );
  }
  if (!Array.isArray(list)) throw new Error(`${PIN_CDP}=${cdpUrl} /json/list did not return a list`);
  const pages = list.filter((t) => t && t.type === 'page');
  const matched = editorUrl ? pages.filter((t) => String(t.url || '').includes(editorUrl)) : pages;
  if (matched.length === 0) {
    const seen = pages.map((t) => t.url).join(', ') || 'none';
    throw new Error(
      editorUrl
        ? `no open page matches ${PIN_EDITOR}=${editorUrl} (pages: ${seen})`
        : `no open page found at ${PIN_CDP}=${cdpUrl} — the driver never launches one`,
    );
  }
  if (matched.length > 1) {
    throw new Error(
      `${matched.length} open pages match ${PIN_EDITOR}=${editorUrl || '(unset)'} — pin the editor URL so exactly one page is chosen`,
    );
  }
  const target = matched[0];
  if (!target.webSocketDebuggerUrl) {
    throw new Error(`page ${target.id} has no webSocketDebuggerUrl — not a debuggable page target`);
  }
  return target;
}

// One short-lived CDP session per call, over the global WebSocket (Node >= 20.10).
// Exported for chat-driver.mjs (exported means page-driver's own selftest is
// unaffected: the CLI path is unchanged).
export function cdpSession(wsUrl) {
  if (typeof WebSocket !== 'function') {
    throw new Error('this Node has no global WebSocket (needs Node >= 20.10) — the driver cannot speak CDP');
  }
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(wsUrl);
    const pending = new Map();
    let nextId = 0;
    let settled = false;

    ws.addEventListener('open', () => {
      settled = true;
      resolve({
        send(method, params = {}) {
          const id = ++nextId;
          ws.send(JSON.stringify({ id, method, params }));
          return new Promise((res, rej) => pending.set(id, { res, rej }));
        },
        close() {
          try {
            ws.close();
          } catch {
            /* already closed */
          }
        },
      });
    });
    ws.addEventListener('error', () => {
      if (!settled) {
        settled = true;
        reject(new Error(`CDP websocket error at ${wsUrl}`));
      }
    });
    ws.addEventListener('message', (event) => {
      const text = typeof event.data === 'string' ? event.data : Buffer.from(event.data).toString('utf8');
      let msg;
      try {
        msg = JSON.parse(text);
      } catch {
        return;
      }
      const entry = pending.get(msg.id);
      if (!entry) return;
      pending.delete(msg.id);
      if (msg.error) entry.rej(new Error(`CDP ${msg.error.message || JSON.stringify(msg.error)}`));
      else entry.res(msg.result);
    });
  });
}

// --- the interface page-adapter.mjs declares ---------------------------------

export async function openPage(options = {}) {
  const cdpUrl = String(options.cdpUrl ?? process.env[PIN_CDP] ?? '').trim();
  const seekJs = String(options.seekJs ?? process.env[PIN_SEEK] ?? '').trim();
  const editorUrl = String(options.editorUrl ?? process.env[PIN_EDITOR] ?? '').trim();
  const readsJs = String(options.readsJs ?? process.env[PIN_READS] ?? '').trim();

  if (!cdpUrl || PLACEHOLDER.test(cdpUrl)) throw new PinError(pinRefusal(PIN_CDP, 'the browser CDP endpoint'));
  if (!seekJs || PLACEHOLDER.test(seekJs)) throw new PinError(pinRefusal(PIN_SEEK, 'the playhead expression'));
  if (seekJs.includes(SEEK_MARKER) === false) {
    throw new Error(`${PIN_SEEK} must contain ${SEEK_MARKER} (the seconds); got ${JSON.stringify(seekJs)}`);
  }

  const target = await findTarget(cdpUrl, PLACEHOLDER.test(editorUrl) ? '' : editorUrl);
  const seekExpr = (t) => seekJs.split(SEEK_MARKER).join(String(t));

  async function withSession(fn) {
    const session = await cdpSession(target.webSocketDebuggerUrl);
    try {
      return await fn(session);
    } finally {
      session.close();
    }
  }

  return {
    marker: target.id,
    async seek(t) {
      await withSession(async (session) => {
        const result = await session.send('Runtime.evaluate', {
          expression: seekExpr(t),
          awaitPromise: true,
          returnByValue: true,
        });
        if (result && result.exceptionDetails) {
          throw new Error(`${PIN_SEEK} threw in the page: ${result.exceptionDetails.text || 'unknown'}`);
        }
      });
    },
    async still(t, file) {
      await withSession(async (session) => {
        await session.send('Runtime.evaluate', {
          expression: seekExpr(t),
          awaitPromise: true,
          returnByValue: true,
        });
        const shot = await session.send('Page.captureScreenshot', { format: 'png' });
        if (!shot || typeof shot.data !== 'string' || shot.data.length === 0) {
          throw new Error('Page.captureScreenshot returned no data');
        }
        await fs.writeFile(file, Buffer.from(shot.data, 'base64'));
      });
    },
    async reads() {
      if (!readsJs || PLACEHOLDER.test(readsJs)) {
        throw new PinError(pinRefusal(PIN_READS, "the page read expression that returns this run's three reads"));
      }
      return withSession(async (session) => {
        const result = await session.send('Runtime.evaluate', {
          expression: readsJs,
          awaitPromise: true,
          returnByValue: true,
        });
        if (result && result.exceptionDetails) {
          throw new Error(`${PIN_READS} threw in the page: ${result.exceptionDetails.text || 'unknown'}`);
        }
        const value = result && result.result ? result.result.value : undefined;
        if (value === null || typeof value !== 'object' || Array.isArray(value)) {
          throw new Error(
            `${PIN_READS} did not evaluate to one JSON object (got ${JSON.stringify(value)}); ` +
              'it must return { receipt, history, refs }',
          );
        }
        return value;
      });
    },
  };
}

// --- offline stub CDP endpoint ----------------------------------------------

const WS_GUID = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11';

function encodeFrame(text) {
  const payload = Buffer.from(text, 'utf8');
  const len = payload.length;
  let header;
  if (len < 126) {
    header = Buffer.alloc(2);
    header[1] = len;
  } else if (len < 65536) {
    header = Buffer.alloc(4);
    header[1] = 126;
    header.writeUInt16BE(len, 2);
  } else {
    header = Buffer.alloc(10);
    header[1] = 127;
    header.writeBigUInt64BE(BigInt(len), 2);
  }
  header[0] = 0x81; // FIN + text
  return Buffer.concat([header, payload]);
}

function drainFrames(buffer, onText, onClose) {
  let buf = buffer;
  for (;;) {
    if (buf.length < 2) return buf;
    const opcode = buf[0] & 0x0f;
    const masked = (buf[1] & 0x80) !== 0;
    let len = buf[1] & 0x7f;
    let offset = 2;
    if (len === 126) {
      if (buf.length < 4) return buf;
      len = buf.readUInt16BE(2);
      offset = 4;
    } else if (len === 127) {
      if (buf.length < 10) return buf;
      len = Number(buf.readBigUInt64BE(2));
      offset = 10;
    }
    let mask = null;
    if (masked) {
      if (buf.length < offset + 4) return buf;
      mask = buf.subarray(offset, offset + 4);
      offset += 4;
    }
    if (buf.length < offset + len) return buf;
    let payload = buf.subarray(offset, offset + len);
    if (mask) {
      payload = Buffer.from(payload);
      for (let i = 0; i < payload.length; i++) payload[i] ^= mask[i % 4];
    }
    buf = buf.subarray(offset + len);
    if (opcode === 0x8) {
      onClose();
      return buf;
    }
    if (opcode === 0x1 || opcode === 0x0) onText(payload.toString('utf8'));
  }
}

// A faithful-enough miniature page: it answers the two CDP calls the driver
// makes and records what it was asked. It never proves the editor page.
// `onEvaluate(expression, state)` lets another module (chat-driver.mjs) answer
// Runtime.evaluate itself while reusing this endpoint and its framing; without
// it the endpoint answers the page driver's `__rf1Seek(t)` call.
export function startStubCdp({ pages, host = '127.0.0.1', port = 0, onEvaluate = null } = {}) {
  const state = { clock: null, seeks: [], evaluates: 0, screenshots: 0, listCalls: 0, newCalls: 0, expressions: [] };
  const server = http.createServer((req, res) => {
    const url = new URL(req.url, `http://${host}`);
    if (url.pathname === '/json/list') {
      state.listCalls += 1;
      res.writeHead(200, { 'content-type': 'application/json' });
      res.end(JSON.stringify(state.pages));
      return;
    }
    if (url.pathname === '/json/new') {
      state.newCalls += 1;
      res.writeHead(403);
      res.end('the driver never launches a page');
      return;
    }
    res.writeHead(404);
    res.end();
  });

  server.on('upgrade', (req, socket) => {
    const key = req.headers['sec-websocket-key'];
    if (!key) {
      socket.destroy();
      return;
    }
    const accept = crypto.createHash('sha1').update(key + WS_GUID).digest('base64');
    socket.write(
      'HTTP/1.1 101 Switching Protocols\r\n' +
        'Upgrade: websocket\r\n' +
        'Connection: Upgrade\r\n' +
        `Sec-WebSocket-Accept: ${accept}\r\n\r\n`,
    );
    let buffer = Buffer.alloc(0);
    const reply = (obj) => socket.write(encodeFrame(JSON.stringify(obj)));
    const close = () => {
      try {
        socket.end();
      } catch {
        /* already gone */
      }
    };
    socket.on('data', (chunk) => {
      buffer = drainFrames(
        Buffer.concat([buffer, chunk]),
        (text) => {
          let msg;
          try {
            msg = JSON.parse(text);
          } catch {
            return;
          }
          if (msg.method === 'Runtime.evaluate') {
            state.evaluates += 1;
            const expression = String((msg.params && msg.params.expression) || '');
            state.expressions.push(expression);
            if (onEvaluate) {
              const value = onEvaluate(expression, state);
              reply({ id: msg.id, result: { result: { type: typeof value === 'string' ? 'string' : 'object', value } } });
              return;
            }
            const readsCall = expression.match(/__rf1Reads\(/);
            if (readsCall) {
              reply({ id: msg.id, result: { result: { type: 'object', value: STUB_READS } } });
            } else if (expression.match(/__rf1Seek\(\s*(-?[0-9.]+)\s*\)/)) {
              const call = expression.match(/__rf1Seek\(\s*(-?[0-9.]+)\s*\)/);
              state.clock = Number(call[1]);
              state.seeks.push(state.clock);
              reply({ id: msg.id, result: { result: { type: 'number', value: state.clock } } });
            } else {
              reply({
                id: msg.id,
                result: {
                  result: { type: 'undefined' },
                  exceptionDetails: { text: `stub page does not implement ${expression}` },
                },
              });
            }
            return;
          }
          if (msg.method === 'Page.captureScreenshot') {
            state.screenshots += 1;
            reply({ id: msg.id, result: { data: PLACEHOLDER_PNG_B64 } });
            return;
          }
          reply({ id: msg.id, result: {} });
        },
        close,
      );
    });
  });

  const ready = new Promise((resolve) => {
    server.listen(port, host, () => {
      const bound = server.address().port;
      state.pages =
        pages ??
        [
          {
            id: 'rf1-stub-target',
            type: 'page',
            url: `http://${host}:${bound}/editor`,
            webSocketDebuggerUrl: `ws://${host}:${bound}/devtools/page/rf1-stub-target`,
          },
        ];
      state.host = host;
      state.port = bound;
      state.cdpUrl = `http://${host}:${bound}`;
      resolve({ server, state });
    });
  });

  return {
    ready,
    close: () =>
      new Promise((resolve) => {
        server.close(() => resolve());
      }),
  };
}

// --- CLI ---------------------------------------------------------------------

const USAGE = `RF.1 page driver — the module behind RF1_PAGE_DRIVER (offline --stub-server, Node built-ins only)

  page-driver.mjs --help
      This text.

  page-driver.mjs --stub-server [--port <n>] [--port-file <path>]
      Start the offline stub CDP endpoint on 127.0.0.1 (default port 0, an
      ephemeral port). Loopback only: no browser, no editor page. Writes the
      chosen port to --port-file once listening, then stays up until SIGTERM.
      preflight.sh uses this to drive page-adapter.mjs through a real driver.

  page-driver.mjs --selftest
      Prove the driver against the stub endpoint offline (marker stability
      across separate sessions, seek, still, reads, the one-page rule and refusals).

Pins (env.sh), read by openPage() in real mode:
  ${PIN_CDP}     the browser CDP HTTP endpoint (PIN AT FREEZE)
  ${PIN_EDITOR}  the open editor page's URL; unset means "exactly one page"
  ${PIN_SEEK}    the page expression that moves the playhead; \`${SEEK_MARKER}\` is the seconds
  ${PIN_READS}   the page expression that returns this run's three reads as one object

Interface page-adapter.mjs calls:
  openPage() -> { marker, seek(t), still(t, file), reads() }
`;

function parseArgs(argv) {
  if (argv.includes('--help') || argv.includes('-h')) return { help: true };
  const opts = { selftest: false, stubServer: false, port: 0, portFile: null };
  for (let i = 0; i < argv.length; i++) {
    const flag = argv[i];
    if (flag === '--selftest') opts.selftest = true;
    else if (flag === '--stub-server') opts.stubServer = true;
    else if (flag === '--port') opts.port = Number(argv[++i]);
    else if (flag === '--port-file') opts.portFile = argv[++i];
    else throw new Error(`unknown flag ${flag}`);
  }
  if (!Number.isInteger(opts.port) || opts.port < 0 || opts.port > 65535) throw new Error('--port needs 0-65535');
  if (opts.stubServer && opts.portFile === undefined) throw new Error('--port-file needs a path');
  return opts;
}

async function selftest() {
  const dir = await fs.mkdtemp(path.join('/tmp', 'rf1-page-driver-selftest-'));
  const failures = [];
  const check = (name, ok, detail = '') => {
    process.stdout.write(`${ok ? 'ok    ' : 'FAIL  '} ${name}${detail ? ` — ${detail}` : ''}\n`);
    if (!ok) failures.push(name);
  };
  const seekJs = `globalThis.__rf1Seek(${SEEK_MARKER})`;
  const env = { [PIN_CDP]: '', [PIN_SEEK]: '', [PIN_EDITOR]: '' };
  const capture = { ...process.env };
  Object.assign(process.env, env);

  const stub = startStubCdp();
  const { state } = await stub.ready;
  const at = (extra = {}) => ({ cdpUrl: state.cdpUrl, seekJs, ...extra });

  try {
    const page = await openPage(at());
    check(
      'openPage() returns marker, seek, still and reads',
      typeof page.marker === 'string' && typeof page.seek === 'function' && typeof page.still === 'function' && typeof page.reads === 'function',
    );

    const again = await openPage(at());
    check(
      'marker is stable across separate openPage() calls (one-page rule)',
      page.marker === again.marker && page.marker === 'rf1-stub-target',
      `${JSON.stringify(page.marker)} vs ${JSON.stringify(again.marker)}`,
    );
    check('the driver never launches a page (no /json/new)', state.newCalls === 0, `${state.newCalls} calls`);

    await page.seek(11);
    check('seek(11) reaches the page as __rf1Seek(11)', state.clock === 11, `clock=${state.clock}`);
    check('seek opens a session and evaluates once', state.evaluates === 1, `${state.evaluates} evaluates`);

    const out = path.join(dir, 'after-11.0.png');
    // Counted around the call: seek(11) ran above, so `seeks.at(-1) === 11` alone
    // would still hold if still() stopped seeking before it captured.
    const seeksBeforeStill = state.seeks.length;
    await page.still(11, out);
    const seeksInStill = state.seeks.length - seeksBeforeStill;
    const written = await fs.readFile(out).catch(() => null);
    check(
      'still(11, <file>) writes the page screenshot',
      written !== null && written.length > 0 && written.equals(PNG_PLACEHOLDER),
      written ? `${written.length} bytes` : 'no file',
    );
    check(
      'still() seeks before it captures and captures once',
      state.screenshots === 1 && seeksInStill === 1 && state.seeks.at(-1) === 11,
      `screenshots=${state.screenshots}, seeks in still()=${seeksInStill}`,
    );

    const noCdp = await openPage({ ...at(), cdpUrl: '' }).then(() => null, (err) => err);
    check(
      `real mode without $${PIN_CDP} refuses naming the pin`,
      noCdp instanceof PinError && noCdp.message.includes(PIN_CDP),
      noCdp ? noCdp.constructor.name : 'no error',
    );

    const placeholder = await openPage({ ...at(), cdpUrl: 'PIN_AT_FREEZE_browser_cdp_http_endpoint' }).then(() => null, (err) => err);
    check(`real mode with an un-re-pinned $${PIN_CDP} refuses`, placeholder instanceof PinError, placeholder ? placeholder.constructor.name : 'no error');

    const noSeek = await openPage({ ...at(), seekJs: 'PIN_AT_FREEZE_js_expression' }).then(() => null, (err) => err);
    check(`real mode with an un-re-pinned $${PIN_SEEK} refuses`, noSeek instanceof PinError, noSeek ? noSeek.constructor.name : 'no error');

    const missingMarker = await openPage({ ...at(), seekJs: 'globalThis.__rf1Seek(11)' }).then(() => null, (err) => err);
    check(
      `$${PIN_SEEK} without ${SEEK_MARKER} refuses`,
      missingMarker instanceof Error && missingMarker.message.includes(SEEK_MARKER),
      missingMarker ? missingMarker.message : 'no error',
    );

    const unreachable = await openPage(at({ cdpUrl: 'http://127.0.0.1:1' })).then(() => null, (err) => err);
    check('an unreachable CDP endpoint fails naming the pin', unreachable instanceof Error && unreachable.message.includes(PIN_CDP), unreachable ? unreachable.message.slice(0, 60) : 'no error');

    const readsExpr = 'globalThis.__rf1Reads()';
    const readsValue = {
      receipt: { ok: true, status: 'accepted' },
      history: [{ revision_id: 'r1', publication_id: 'txn-1' }],
      refs: { 'le4-gold': { id: 'le4-gold', packId: 'project_x', revision: 'sha256:aa', kind: 'effect' } },
    };
    const readsStub = startStubCdp({
      onEvaluate: (expression) => (expression === readsExpr ? readsValue : undefined),
    });
    const readsState = (await readsStub.ready).state;
    try {
      const pageReads = await openPage({ cdpUrl: readsState.cdpUrl, seekJs, readsJs: readsExpr });
      const gotReads = await pageReads.reads();
      check(
        'reads() returns the one JSON object the open page answered',
        JSON.stringify(gotReads) === JSON.stringify(readsValue),
        JSON.stringify(gotReads).slice(0, 80),
      );
      const noReads = await openPage({ cdpUrl: readsState.cdpUrl, seekJs, readsJs: '' });
      const refusedReads = await noReads.reads().then(() => null, (err) => err);
      check(
        `reads() without $${PIN_READS} refuses naming the pin`,
        refusedReads instanceof PinError && refusedReads.message.includes(PIN_READS),
        refusedReads ? refusedReads.constructor.name : 'no error',
      );
      const placeholderReads = await openPage({ cdpUrl: readsState.cdpUrl, seekJs, readsJs: 'PIN_AT_FREEZE_page_read_expression' });
      const pinRefused = await placeholderReads.reads().then(() => null, (err) => err);
      check(`reads() with an un-re-pinned $${PIN_READS} refuses`, pinRefused instanceof PinError, pinRefused ? pinRefused.constructor.name : 'no error');
      const notAnObject = await openPage({ cdpUrl: readsState.cdpUrl, seekJs, readsJs: "'not an object'" });
      const shapeRefused = await notAnObject.reads().then(() => null, (err) => err);
      check(
        'reads() refuses a value that is not one JSON object',
        shapeRefused instanceof Error && shapeRefused.message.includes('one JSON object'),
        shapeRefused ? shapeRefused.message.slice(0, 60) : 'no error',
      );
      const throwing = await openPage(at({ readsJs: 'globalThis.__rf1Unknown()' }));
      const threw = await throwing.reads().then(() => null, (err) => err);
      check('reads() surfaces a page exception', threw instanceof Error && threw.message.includes('threw in the page'), threw ? threw.message.slice(0, 60) : 'no error');
    } finally {
      await readsStub.close();
    }

    const two = startStubCdp({
      pages: [
        { id: 'p1', type: 'page', url: 'http://127.0.0.1/a', webSocketDebuggerUrl: 'ws://127.0.0.1/a' },
        { id: 'p2', type: 'page', url: 'http://127.0.0.1/b', webSocketDebuggerUrl: 'ws://127.0.0.1/b' },
      ],
    });
    const twoState = (await two.ready).state;
    const ambiguous = await openPage({ cdpUrl: twoState.cdpUrl, seekJs }).then(() => null, (err) => err);
    check('two open pages with no editor URL pinned refuses (one-page rule)', ambiguous instanceof Error && ambiguous.message.includes('2 open pages'), ambiguous ? ambiguous.message.slice(0, 60) : 'no error');
    const picked = await openPage({ cdpUrl: twoState.cdpUrl, seekJs, editorUrl: '/b' }).then((p) => p.marker, () => null);
    check(`$${PIN_EDITOR} picks the one matching page`, picked === 'p2', String(picked));
    await two.close();
  } finally {
    process.env = capture;
    await stub.close();
    await fs.rm(dir, { recursive: true, force: true });
  }

  if (failures.length > 0) {
    process.stdout.write(`page-driver selftest: FAIL — ${failures[0]}${failures.length > 1 ? ` (+${failures.length - 1} more)` : ''}\n`);
    return 1;
  }
  process.stdout.write('page-driver selftest: OK\n');
  return 0;
}

async function main(argv) {
  const opts = parseArgs(argv);
  if (opts.help) {
    process.stdout.write(USAGE);
    return 0;
  }
  if (opts.selftest) return selftest();
  if (opts.stubServer) {
    const { state } = await startStubCdp({ host: '127.0.0.1', port: opts.port }).ready;
    process.stdout.write(`stub-cdp: listening on http://127.0.0.1:${state.port}\n`);
    if (opts.portFile) await fs.writeFile(opts.portFile, String(state.port));
    return new Promise(() => {});
  }
  process.stderr.write(USAGE);
  return 2;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main(process.argv.slice(2))
    .then((code) => {
      if (typeof code === 'number') process.exitCode = code;
    })
    .catch((err) => {
      process.stderr.write(`page-driver: ${(err && err.message) || err}\n`);
      process.exitCode = err instanceof PinError ? 2 : 1;
    });
}
