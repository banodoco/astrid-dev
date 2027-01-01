#!/usr/bin/env node
// RF.1 A.1/A.2/A.3/A.5 — the editor chat-agent runner behind `RF1_CHAT_CMD`.
//
// The acceptance route is the EDITOR CHAT AGENT (run-sheet A.1/A.5), and until
// now `RF1_CHAT_CMD` was a `PIN AT FREEZE…` placeholder: no committed source
// drove `AgentChatComposer`. This module is that drive, over the browser's own
// DevTools Protocol — the same mechanism as `page-driver.mjs`, whose CDP client
// it imports rather than re-implementing. It attaches to a page that is ALREADY
// open and never launches one (the one-page rule A.4 depends on).
//
// It sends one prompt and waits for the agent to stop working, so the run that
// follows reads a settled editor rather than a mid-flight one:
//
//   1. probe the open editor page — exactly one writable composer, a Send control
//   2. type the prompt into the composer (React-safe: native setter + `input`)
//   3. press Send through the app's own committed Send anchor
//   4. poll until the agent stops AND the transcript or tool-call count grew
//
// What it cannot do, and does not claim: it does not read the receipt, the
// history row or the stills (run-sheet A.1/A.3/A.4 do that), and it does not
// prove the editor DOM offline — the stub endpoint is a miniature composer, not
// the app. A green run here means "the prompt was sent and the agent settled".
//
// Reach is pinned, not guessed (env.sh):
//   RF1_CDP_URL                 the browser's CDP HTTP endpoint
//   RF1_EDITOR_URL              the open editor page's URL; when unset the
//                               driver requires exactly one page
//   RF1_CHAT_COMPOSER_SELECTOR  the composer element, defaulting to the app's
//                               committed editor-tour anchor (see below)
//   RF1_CHAT_SEND_SELECTOR      the Send control, defaulting to the same anchor
// The two selector defaults are committed astrid-app source, not a guess:
// `src/tools/video-editor/tour/anchors.ts` renders
// `EDITOR_TOUR_ANCHOR_ATTRIBUTE="data-editor-tour"` with
// `EDITOR_TOUR_ANCHORS.chatComposer="chat-composer"` on the composer wrapper
// and `.chatSend="chat-send"` on the Send button, at `release/19/main`
// (verified on the R19 pinned tuple app `1b0933371d`). Override either pin if
// the freeze tuple moves them; the driver refuses a placeholder rather than
// guessing, and refuses an ambiguous selector rather than picking one.
//
// Modes:
//   chat-driver.mjs <prompt-file> [--timeout <s>] [--poll-ms <n>] [--receipt <path>]
//                     real mode: drive the open page's chat agent
//   chat-driver.mjs --print-pins        print the resolved pins as JSON, run nothing
//   chat-driver.mjs --stub-server [--port <n>] [--port-file <path>] [--composers <n>]
//                   [--send-disabled] [--reply-after-polls <n>] [--never-finishes]
//                     offline CDP endpoint with a simulated AgentChatComposer
//                     (loopback only, no browser): what preflight.sh drives this
//                     driver through, so the real-mode path runs before freeze day
//   chat-driver.mjs --selftest          prove the driver against that endpoint offline
//   chat-driver.mjs --help
//
// Exit codes: 0 sent and settled · 1 the page refused or the agent did not
// settle in time · 2 usage, a missing prompt file, or a `PIN_AT_FREEZE…` pin.
//
// Zero dependencies, Node built-ins only.

import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import fs from 'node:fs/promises';
import path from 'node:path';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { fileURLToPath, pathToFileURL } from 'node:url';

import { cdpSession, findTarget, startStubCdp } from './page-driver.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SELF = fileURLToPath(import.meta.url);
const DEFAULT_PROMPT = path.join(HERE, 'prompt', 'le4-prompt.txt');

const PIN_CDP = 'RF1_CDP_URL';
const PIN_EDITOR = 'RF1_EDITOR_URL';
const PIN_COMPOSER = 'RF1_CHAT_COMPOSER_SELECTOR';
const PIN_SEND = 'RF1_CHAT_SEND_SELECTOR';
const PIN_TIMEOUT = 'RF1_CHAT_TIMEOUT_S';
const PIN_POLL = 'RF1_CHAT_POLL_MS';

// The app's own committed anchors (src/tools/video-editor/tour/anchors.ts).
const DEFAULT_COMPOSER = '[data-editor-tour="chat-composer"] textarea';
const DEFAULT_SEND = '[data-editor-tour="chat-send"]';
const TRANSCRIPT_SELECTOR = '[data-editor-tour="chat-transcript"]';
const TOOL_CALL_SELECTOR = '[data-agent-tool-call-id]';
const STOP_SELECTOR = 'button[aria-label="Stop"]';

const PLACEHOLDER = /^(PIN_AT_FREEZE|TO_BE_PINNED)/i;
const TAG = /\/\*rf1-chat:(status|type|send)\*\//;

const SELECTOR_SOURCE =
  'astrid-app src/tools/video-editor/tour/anchors.ts at release/19/main ' +
  '(EDITOR_TOUR_ANCHOR_ATTRIBUTE, EDITOR_TOUR_ANCHORS.chatComposer/.chatSend)';
const REACH_SOURCE =
  'report-small.md §"Files, PIDs, ports" — the run9 editor is machine-local ' +
  '(/root/codex/le4/); no committed source fixes the editor page URL or CDP port';

class PinError extends Error {}
class UsageError extends Error {}

function pinRefusal(pin, what, source) {
  return [
    `chat-driver: ${pin} is unset — real mode needs ${what}, which is PIN AT FREEZE.`,
    `  pin:    ${pin}`,
    `  source: ${source}`,
    `  ref:    plans/78-live-custom-element-editing/evidence/rf1-harness/README.md §"Run-sheet row → artifact"`,
    '',
  ].join('\n');
}

// --- pins --------------------------------------------------------------------

function resolvePins(env = process.env, overrides = {}) {
  const pin = (name, fallback) => {
    const raw = overrides[name] ?? env[name];
    const value = raw === undefined || raw === '' ? fallback : String(raw).trim();
    return value;
  };
  const cdpUrl = pin(PIN_CDP, '');
  const editorUrl = pin(PIN_EDITOR, '');
  const composerSelector = pin(PIN_COMPOSER, DEFAULT_COMPOSER);
  const sendSelector = pin(PIN_SEND, DEFAULT_SEND);

  if (!cdpUrl || PLACEHOLDER.test(cdpUrl)) throw new PinError(pinRefusal(PIN_CDP, 'the browser CDP endpoint', REACH_SOURCE));
  if (!composerSelector || PLACEHOLDER.test(composerSelector)) {
    throw new PinError(pinRefusal(PIN_COMPOSER, 'the chat composer element', SELECTOR_SOURCE));
  }
  if (!sendSelector || PLACEHOLDER.test(sendSelector)) {
    throw new PinError(pinRefusal(PIN_SEND, 'the chat Send control', SELECTOR_SOURCE));
  }
  return {
    cdpUrl,
    editorUrl: PLACEHOLDER.test(editorUrl) ? '' : editorUrl,
    composerSelector,
    sendSelector,
  };
}

// --- the page expressions ----------------------------------------------------
// Plain DOM, no app API: the driver types into whatever the pinned selector
// names and presses the app's own Send control. `/*rf1-chat:<op>*/` tags each
// expression so the offline stub endpoint can recognise the op it is asked to
// answer; the browser ignores the comment.

function statusExpr(composerSelector, sendSelector) {
  return `(() => { /*rf1-chat:status*/
  const count = (sel) => { try { return document.querySelectorAll(sel); } catch (e) { return { length: -1, error: String(e) }; } };
  const composer = count(${JSON.stringify(composerSelector)});
  const send = count(${JSON.stringify(sendSelector)});
  const el = composer.length > 0 ? composer[0] : null;
  const transcript = ${JSON.stringify(TRANSCRIPT_SELECTOR)} ? document.querySelector(${JSON.stringify(TRANSCRIPT_SELECTOR)}) : null;
  return JSON.stringify({
    composerCount: composer.length,
    composerFound: !!el,
    readOnly: el ? el.readOnly === true : null,
    disabled: el ? el.disabled === true : null,
    value: el && typeof el.value === 'string' ? el.value : null,
    sendCount: send.length,
    sendFound: send.length > 0,
    sendDisabled: send.length > 0 ? send[0].disabled === true : null,
    running: !!document.querySelector(${JSON.stringify(STOP_SELECTOR)}),
    transcriptChildren: transcript ? transcript.children.length : null,
    toolCalls: document.querySelectorAll(${JSON.stringify(TOOL_CALL_SELECTOR)}).length,
  });
})()`;
}

function typeExpr(composerSelector, text) {
  return `(() => { /*rf1-chat:type*/
  const els = document.querySelectorAll(${JSON.stringify(composerSelector)});
  if (els.length !== 1) return JSON.stringify({ ok: false, reason: 'composer-matches-' + els.length });
  const el = els[0];
  if (el.disabled || el.readOnly) return JSON.stringify({ ok: false, reason: 'composer-not-writable' });
  const proto = Object.getPrototypeOf(el);
  const setter = Object.getOwnPropertyDescriptor(proto, 'value').set;
  el.focus();
  setter.call(el, ${JSON.stringify(text)});
  el.dispatchEvent(new Event('input', { bubbles: true }));
  return JSON.stringify({ ok: true, length: el.value.length, value: el.value });
})()`;
}

function sendExpr(sendSelector) {
  return `(() => { /*rf1-chat:send*/
  const els = document.querySelectorAll(${JSON.stringify(sendSelector)});
  if (els.length !== 1) return JSON.stringify({ ok: false, reason: 'send-matches-' + els.length });
  const el = els[0];
  if (el.disabled) return JSON.stringify({ ok: false, reason: 'send-disabled' });
  el.click();
  return JSON.stringify({ ok: true });
})()`;
}

// --- the session -------------------------------------------------------------

function parse(result, op) {
  const raw = result && result.result ? result.result.value : undefined;
  if (result && result.exceptionDetails) {
    throw new Error(`chat-driver: the page threw during ${op}: ${result.exceptionDetails.text || 'unknown'}`);
  }
  if (typeof raw !== 'string') throw new Error(`chat-driver: ${op} returned no value`);
  try {
    return JSON.parse(raw);
  } catch {
    throw new Error(`chat-driver: ${op} returned unparseable JSON: ${raw.slice(0, 120)}`);
  }
}

function chatSession(session, pins) {
  const evaluate = (expression, op) =>
    session
      .send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })
      .then((result) => parse(result, op));
  return {
    status: () => evaluate(statusExpr(pins.composerSelector, pins.sendSelector), 'status'),
    type: (text) => evaluate(typeExpr(pins.composerSelector, text), 'type'),
    send: () => evaluate(sendExpr(pins.sendSelector), 'send'),
  };
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

// --- the drive ---------------------------------------------------------------

async function runRoute({ promptPath, timeoutMs, pollMs, pins, log = () => {} }) {
  const prompt = await fs.readFile(promptPath, 'utf8').catch((err) => {
    throw new Error(`chat-driver: cannot read the prompt file ${promptPath}: ${err.message}`);
  });
  const sha256 = createHash('sha256').update(prompt).digest('hex');

  const target = await findTarget(pins.cdpUrl, pins.editorUrl);
  log(`page: ${target.url} (marker ${target.id})`);
  const session = await cdpSession(target.webSocketDebuggerUrl);
  try {
    const chat = chatSession(session, pins);

    const before = await chat.status();
    if (!before.composerFound) {
      throw new Error(
        `chat-driver: no element matched ${PIN_COMPOSER}=${pins.composerSelector} on ${target.url} — is the project's editor chat open?`,
      );
    }
    if (before.composerCount !== 1) {
      throw new Error(
        `chat-driver: ${before.composerCount} elements match ${PIN_COMPOSER}=${pins.composerSelector} — pin it so exactly one chat composer is driven`,
      );
    }
    if (before.readOnly === true || before.disabled === true) {
      throw new Error(`chat-driver: the chat composer at ${pins.composerSelector} is not writable (readOnly/disabled)`);
    }
    if (!before.sendFound) {
      throw new Error(`chat-driver: no element matched ${PIN_SEND}=${pins.sendSelector} on ${target.url}`);
    }
    if (before.sendDisabled === true) {
      throw new Error(
        'chat-driver: the Send control is disabled before the prompt is typed — the chat agent is not ready (set it up, or open the project chat)',
      );
    }
    log(`baseline: transcripts=${before.transcriptChildren} toolCalls=${before.toolCalls} running=${before.running}`);

    const typed = await chat.type(prompt);
    if (!typed.ok || typed.length !== prompt.length) {
      throw new Error(`chat-driver: the composer did not take the prompt: ${JSON.stringify(typed)}`);
    }
    const sent = await chat.send();
    if (!sent.ok) throw new Error(`chat-driver: the Send control refused the prompt: ${JSON.stringify(sent)}`);
    log(`sent ${prompt.length} bytes (sha256 ${sha256.slice(0, 12)}…)`);

    const started = Date.now();
    const deadline = started + timeoutMs;
    let sawRunning = false;
    let polls = 0;
    let last = null;
    for (;;) {
      await sleep(pollMs);
      last = await chat.status();
      polls += 1;
      if (last.running) sawRunning = true;
      const grew =
        (last.transcriptChildren ?? 0) > (before.transcriptChildren ?? 0) ||
        (last.toolCalls ?? 0) > (before.toolCalls ?? 0);
      const settled = !last.running && last.value === '';
      if (settled && grew) break;
      if (Date.now() > deadline) {
        throw new Error(
          `chat-driver: the chat agent did not settle within ${timeoutMs} ms (polls=${polls}) — last status ${JSON.stringify(last)}`,
        );
      }
    }
    log(`settled after ${polls} poll(s) in ${Date.now() - started} ms`);

    return {
      runner: SELF,
      route: 'editor-chat-agent',
      page: { url: target.url, marker: target.id },
      prompt: { path: promptPath, bytes: Buffer.byteLength(prompt, 'utf8'), sha256 },
      pins,
      baseline: { transcriptChildren: before.transcriptChildren, toolCalls: before.toolCalls, running: before.running },
      final: {
        transcriptChildren: last.transcriptChildren,
        toolCalls: last.toolCalls,
        running: last.running,
        value: last.value,
      },
      waited: { polls, elapsedMs: Date.now() - started, sawRunning },
      note:
        'the prompt was sent through the editor chat agent and the agent settled; ' +
        'run-sheet A.1/A.2/A.3 read the receipt, the one new history row and the stills from the editor',
    };
  } finally {
    session.close();
  }
}

// --- the offline stub endpoint ----------------------------------------------
// A miniature composer page: it answers the three tagged ops and records them.
// It models the app's *shape* (one composer, a Send control, a Stop control
// while running, a growing transcript), never the app itself.

export function startStubChatCdp(options = {}) {
  const page = {
    composers: options.composers ?? 1,
    sendCount: options.sendCount ?? 1,
    sendDisabled: options.sendDisabled ?? false,
    running: false,
    pollsLeft: 0,
    replyAfterPolls: options.replyAfterPolls ?? 2,
    neverFinishes: options.neverFinishes ?? false,
    stopsWithoutReplying: options.stopsWithoutReplying ?? false,
    text: '',
    transcriptChildren: options.transcriptChildren ?? 5,
    toolCalls: options.toolCalls ?? 2,
  };
  const ops = [];
  const stub = startStubCdp({
    host: options.host,
    port: options.port,
    pages: options.pages,
    onEvaluate(expression) {
      const tag = String(expression).match(TAG);
      if (!tag) return JSON.stringify({ ok: false, reason: 'stub page does not implement the expression' });
      const op = tag[1];
      ops.push(op);
      if (op === 'status') {
        if (page.running && !page.neverFinishes && page.pollsLeft > 0) {
          page.pollsLeft -= 1;
          if (page.pollsLeft === 0) {
            page.running = false;
            page.transcriptChildren += 1;
          }
        }
        return JSON.stringify({
          composerCount: page.composers,
          composerFound: page.composers > 0,
          readOnly: false,
          disabled: false,
          value: page.text,
          sendCount: page.sendCount,
          sendFound: page.sendCount > 0,
          sendDisabled: page.sendDisabled,
          running: page.running,
          transcriptChildren: page.transcriptChildren,
          toolCalls: page.toolCalls,
        });
      }
      if (op === 'type') {
        const match = String(expression).match(/setter\.call\(el,\s*("(?:[^"\\]|\\.)*")\)/);
        if (!match) return JSON.stringify({ ok: false, reason: 'stub page could not read the typed text' });
        page.text = JSON.parse(match[1]);
        return JSON.stringify({ ok: true, length: page.text.length, value: page.text });
      }
      if (page.sendDisabled) return JSON.stringify({ ok: false, reason: 'send-disabled' });
      page.text = '';
      page.running = page.stopsWithoutReplying ? false : true;
      page.pollsLeft = page.neverFinishes ? Number.POSITIVE_INFINITY : page.replyAfterPolls;
      return JSON.stringify({ ok: true });
    },
  });
  return { ...stub, page, ops };
}

// --- CLI ---------------------------------------------------------------------

const USAGE = `Usage: chat-driver.mjs — the editor chat-agent runner behind RF1_CHAT_CMD (Node built-ins only)

  chat-driver.mjs <prompt-file> [--timeout <s>] [--poll-ms <n>] [--receipt <path>]
      Send the prompt through the open editor page's chat agent and wait for the
      agent to settle. Refuses (exit 2) on a PIN_AT_FREEZE… pin, and (exit 1)
      when the page has no single writable composer, no Send control, or the
      agent does not settle within --timeout.

  chat-driver.mjs --print-pins
      Print the resolved pins as JSON. Runs nothing.

  chat-driver.mjs --stub-server [--port <n>] [--port-file <path>] [--composers <n>]
                  [--send-disabled] [--reply-after-polls <n>] [--never-finishes]
                  [--stops-without-replying]
      Offline CDP endpoint with a simulated chat composer on 127.0.0.1 (loopback
      only, no browser). Writes the port to --port-file, then stays up until
      SIGTERM. preflight.sh drives this driver through it.

  chat-driver.mjs --selftest
      Prove the driver against that endpoint offline.

  chat-driver.mjs --help

Pins (env.sh):
  ${PIN_CDP}                  the browser CDP HTTP endpoint (PIN AT FREEZE)
  ${PIN_EDITOR}               the open editor page's URL; unset means "exactly one page"
  ${PIN_COMPOSER}   the composer element (default: the app's committed anchor)
  ${PIN_SEND}       the Send control (default: the app's committed anchor)
  ${PIN_TIMEOUT} / ${PIN_POLL}   defaults for --timeout / --poll-ms (900 s / 1000 ms)

Exit codes: 0 sent and settled · 1 the page refused or the agent did not settle · 2 usage, a missing prompt file, or a PIN_AT_FREEZE… pin
`;

function parseArgs(argv) {
  const opts = {
    help: false,
    selftest: false,
    stubServer: false,
    printPins: false,
    prompt: null,
    timeoutS: null,
    pollMs: null,
    receipt: null,
    port: 0,
    portFile: null,
    stub: {},
  };
  for (let i = 0; i < argv.length; i += 1) {
    const flag = argv[i];
    if (flag === '--help' || flag === '-h') opts.help = true;
    else if (flag === '--selftest') opts.selftest = true;
    else if (flag === '--stub-server') opts.stubServer = true;
    else if (flag === '--print-pins') opts.printPins = true;
    else if (flag === '--prompt-file') opts.prompt = argv[++i];
    else if (flag === '--timeout') opts.timeoutS = Number(argv[++i]);
    else if (flag === '--poll-ms') opts.pollMs = Number(argv[++i]);
    else if (flag === '--receipt') opts.receipt = argv[++i];
    else if (flag === '--port') opts.port = Number(argv[++i]);
    else if (flag === '--port-file') opts.portFile = argv[++i];
    else if (flag === '--composers') opts.stub.composers = Number(argv[++i]);
    else if (flag === '--reply-after-polls') opts.stub.replyAfterPolls = Number(argv[++i]);
    else if (flag === '--send-disabled') opts.stub.sendDisabled = true;
    else if (flag === '--never-finishes') opts.stub.neverFinishes = true;
    else if (flag === '--stops-without-replying') opts.stub.stopsWithoutReplying = true;
    else if (flag.startsWith('-')) throw new UsageError(`unknown flag ${flag}`);
    else if (opts.prompt === null) opts.prompt = flag;
    else throw new UsageError(`prompt given twice: ${opts.prompt} and ${flag}`);
  }
  if (!Number.isInteger(opts.port) || opts.port < 0 || opts.port > 65535) throw new UsageError('--port needs 0-65535');
  for (const [name, value] of [
    ['--timeout', opts.timeoutS],
    ['--poll-ms', opts.pollMs],
  ]) {
    if (value !== null && value !== undefined && (!Number.isFinite(value) || value < 1)) throw new UsageError(`${name} needs a positive number`);
  }
  for (const [name, value] of [
    ['--composers', opts.stub.composers],
    ['--reply-after-polls', opts.stub.replyAfterPolls],
  ]) {
    if (value !== null && value !== undefined && (!Number.isFinite(value) || value < 0)) throw new UsageError(`${name} needs a non-negative number`);
  }
  return opts;
}

function numberPin(name, fallback, overrides = {}) {
  const raw = overrides[name] ?? process.env[name];
  const value = raw === undefined || raw === '' ? fallback : Number(raw);
  if (!Number.isFinite(value) || value <= 0) throw new UsageError(`${name} needs a positive number (got ${JSON.stringify(raw)})`);
  return value;
}

function resolvedPinsJson() {
  const pins = resolvePins();
  return {
    cdpUrl: pins.cdpUrl,
    editorUrl: pins.editorUrl,
    composerSelector: pins.composerSelector,
    sendSelector: pins.sendSelector,
    timeoutS: numberPin(PIN_TIMEOUT, 900),
    pollMs: numberPin(PIN_POLL, 1000),
    sources: {
      reach: REACH_SOURCE,
      selectors: SELECTOR_SOURCE,
    },
  };
}

// --- selftest ----------------------------------------------------------------

async function selftest() {
  const failures = [];
  let n = 0;
  const check = (name, ok, detail = '') => {
    n += 1;
    process.stdout.write(`${ok ? 'ok    ' : 'FAIL  '} ${n} ${name}${detail ? ` — ${detail}` : ''}\n`);
    if (!ok) failures.push(name);
  };
  const execFileP = promisify(execFile);
  // Each assertion runs this driver as a real child process, because the
  // run-sheet calls it that way. `execFile`, never `spawnSync`: the offline stub
  // endpoints live in THIS process, so a blocking spawn would starve them.
  const run = async (args, env = {}, opts = {}) => {
    try {
      const { stdout, stderr } = await execFileP(process.execPath, [SELF, ...args], {
        encoding: 'utf8',
        timeout: opts.timeout ?? 60_000,
        env: {
          ...process.env,
          [PIN_CDP]: '',
          [PIN_EDITOR]: '',
          [PIN_COMPOSER]: '',
          [PIN_SEND]: '',
          ...env,
        },
      });
      return { status: 0, stdout, stderr };
    } catch (err) {
      const status = typeof err.code === 'number' ? err.code : err.killed ? null : 1;
      return { status, stdout: err.stdout ?? '', stderr: err.stderr ?? String(err.message ?? err) };
    }
  };

  const promptPath = path.join(HERE, 'prompt', 'le4-prompt.txt');
  const promptBytes = readFileSync(promptPath, 'utf8');
  const promptSha = createHash('sha256').update(promptBytes).digest('hex');

  // 1-4: usage surface, offline, no page.
  let r = await run(['--help']);
  check('--help exits 0 and prints the usage', r.status === 0 && r.stdout.includes('Usage:'), `rc=${r.status}`);
  r = await run([]);
  check('no prompt exits 2 naming the prompt file', r.status === 2 && r.stderr.includes('prompt'), `rc=${r.status}`);
  r = await run([path.join(HERE, 'nope-does-not-exist.txt')], { [PIN_CDP]: 'http://127.0.0.1:1' });
  check('a missing prompt file exits 2 naming it', r.status === 2 && r.stderr.includes('nope-does-not-exist'), `rc=${r.status}`);
  r = await run(['--print-pins']);
  check(
    '--print-pins exits 2 on an un-re-pinned reach, naming the pin',
    r.status === 2 && r.stderr.includes(PIN_CDP),
    `rc=${r.status}`,
  );

  // 4: the happy path against the stub, end to end through real CDP.
  const okStub = startStubChatCdp({ replyAfterPolls: 2 });
  const twoComposers = startStubChatCdp({ composers: 2 });
  const noneComposers = startStubChatCdp({ composers: 0 });
  const sendDisabled = startStubChatCdp({ sendDisabled: true });
  const neverFinishes = startStubChatCdp({ neverFinishes: true });
  const stopsWithoutReplying = startStubChatCdp({ stopsWithoutReplying: true });
  const stubs = [okStub, twoComposers, noneComposers, sendDisabled, neverFinishes, stopsWithoutReplying];
  const [okAt, twoAt, noneAt, disabledAt, neverAt, quietAt] = await Promise.all(stubs.map((s) => s.ready.then((r2) => r2.state)));

  try {
    const pinsEnv = { [PIN_CDP]: okAt.cdpUrl, [PIN_EDITOR]: '' };
    r = await run([promptPath, '--poll-ms', '25', '--timeout', '20', '--print-pins'], { [PIN_CDP]: okAt.cdpUrl });
    let printed = null;
    try {
      printed = JSON.parse(r.stdout);
    } catch {
      printed = null;
    }
    check(
      '--print-pins reports the committed default selectors',
      r.status === 0 && printed && printed.composerSelector === DEFAULT_COMPOSER && printed.sendSelector === DEFAULT_SEND,
      r.status === 0 && printed ? JSON.stringify([printed.composerSelector, printed.sendSelector]) : `rc=${r.status} ${r.stderr.slice(0, 80)}`,
    );

    r = await run([promptPath, '--poll-ms', '25', '--timeout', '20'], pinsEnv);
    let receipt = null;
    try {
      receipt = JSON.parse(r.stdout);
    } catch {
      receipt = null;
    }
    check('real mode against the stub exits 0 and prints a receipt', r.status === 0 && !!receipt, `rc=${r.status} ${r.stderr.slice(0, 120)}`);
    check(
      'the receipt carries the prompt path, bytes and sha256',
      !!receipt && receipt.prompt.path === promptPath && receipt.prompt.sha256 === promptSha && receipt.prompt.bytes === Buffer.byteLength(promptBytes),
      receipt ? JSON.stringify(receipt.prompt).slice(0, 120) : 'no receipt',
    );
    check(
      'the receipt shows the agent settled after the transcript grew',
      !!receipt && receipt.final.running === false && receipt.final.transcriptChildren > receipt.baseline.transcriptChildren && receipt.waited.sawRunning === true,
      receipt ? JSON.stringify({ final: receipt.final, baseline: receipt.baseline, waited: receipt.waited }) : 'no receipt',
    );
    check(
      'the driver probed, typed and sent in that order (one probe, one type, one send)',
      okStub.ops[0] === 'status' && okStub.ops[1] === 'type' && okStub.ops[2] === 'send' && okStub.ops.filter((o) => o === 'send').length === 1,
      JSON.stringify(okStub.ops),
    );
    const receiptPath = path.join('/tmp', `rf1-chat-receipt-${process.pid}.json`);
    r = await run([promptPath, '--poll-ms', '25', '--timeout', '20', '--receipt', receiptPath], pinsEnv);
    let written = null;
    try {
      written = JSON.parse(readFileSync(receiptPath, 'utf8'));
    } catch {
      written = null;
    }
    check('--receipt writes the same JSON to a file', r.status === 0 && !!written && written.route === 'editor-chat-agent', `rc=${r.status}`);

    // 5-12: refusals.
    r = await run([promptPath], { [PIN_CDP]: 'PIN_AT_FREEZE_browser_cdp_http_endpoint' });
    check('an un-re-pinned reach exits 2 naming the pin', r.status === 2 && r.stderr.includes(PIN_CDP), `rc=${r.status}`);
    r = await run([promptPath], { [PIN_CDP]: 'http://127.0.0.1:1' });
    check('an unreachable CDP endpoint exits 1 naming the pin', r.status === 1 && r.stderr.includes(PIN_CDP), `rc=${r.status}`);
    r = await run([promptPath, '--poll-ms', '25', '--timeout', '20'], { [PIN_CDP]: noneAt.cdpUrl });
    check(
      'no matching composer exits 1 naming the selector',
      r.status === 1 && r.stderr.includes(PIN_COMPOSER),
      `rc=${r.status} ${r.stderr.slice(0, 100)}`,
    );
    r = await run([promptPath, '--poll-ms', '25', '--timeout', '20'], { [PIN_CDP]: twoAt.cdpUrl });
    check(
      'two matching composers exits 1 refusing the ambiguity',
      r.status === 1 && r.stderr.includes('2 elements match') && r.stderr.includes(PIN_COMPOSER),
      `rc=${r.status} ${r.stderr.slice(0, 100)}`,
    );
    check('the ambiguous run never typed or sent', twoComposers.ops.length === 1 && twoComposers.ops[0] === 'status', JSON.stringify(twoComposers.ops));
    r = await run([promptPath, '--poll-ms', '25', '--timeout', '20'], { [PIN_CDP]: disabledAt.cdpUrl });
    check(
      'a disabled Send control exits 1 before typing anything',
      r.status === 1 && r.stderr.includes('disabled') && sendDisabled.ops.length === 1,
      `rc=${r.status} ${JSON.stringify(sendDisabled.ops)}`,
    );
    r = await run([promptPath, '--poll-ms', '25', '--timeout', '1'], { [PIN_CDP]: neverAt.cdpUrl });
    check(
      'an agent that never settles exits 1 naming the timeout, after it did send',
      r.status === 1 && r.stderr.includes('did not settle within') && neverFinishes.ops.includes('send'),
      `rc=${r.status} ${r.stderr.slice(0, 120)}`,
    );
    r = await run([promptPath, '--poll-ms', '25', '--timeout', '1'], { [PIN_CDP]: quietAt.cdpUrl });
    check(
      'a chat that stops without a new turn never counts as settled (exit 1 on the timeout)',
      r.status === 1 && r.stderr.includes('did not settle within') && stopsWithoutReplying.ops.includes('send'),
      `rc=${r.status} ${r.stderr.slice(0, 120)}`,
    );
    r = await run([promptPath, '--poll-ms', '25', '--timeout', '20'], {
      [PIN_CDP]: okAt.cdpUrl,
      [PIN_COMPOSER]: 'PIN_AT_FREEZE_editor_chat_composer_selector',
    });
    check('an un-re-pinned composer selector exits 2 naming it', r.status === 2 && r.stderr.includes(PIN_COMPOSER), `rc=${r.status}`);
    r = await run([promptPath, '--timeout', '0'], { [PIN_CDP]: okAt.cdpUrl });
    check('a non-positive --timeout exits 2', r.status === 2, `rc=${r.status}`);
  } finally {
    for (const stub of stubs) {
      void stub.close();
    }
  }

  if (failures.length > 0) {
    process.stdout.write(`chat-driver selftest: FAIL — ${failures[0]}${failures.length > 1 ? ` (+${failures.length - 1} more)` : ''}\n`);
    return 1;
  }
  process.stdout.write('chat-driver selftest: OK\n');
  return 0;
}

// --- main --------------------------------------------------------------------

async function main(argv) {
  const opts = parseArgs(argv);
  if (opts.help) {
    process.stdout.write(USAGE);
    return 0;
  }
  if (opts.selftest) return await selftest();
  if (opts.stubServer) {
    const { state } = await startStubChatCdp({ ...opts.stub, host: '127.0.0.1', port: opts.port }).ready;
    process.stdout.write(`stub-chat: listening on http://127.0.0.1:${state.port}\n`);
    if (opts.portFile) await fs.writeFile(opts.portFile, String(state.port));
    return new Promise(() => {});
  }
  if (opts.printPins) {
    process.stdout.write(`${JSON.stringify(resolvedPinsJson(), null, 2)}\n`);
    return 0;
  }
  if (!opts.prompt) {
    process.stderr.write(USAGE);
    process.stderr.write('chat-driver: no prompt file given\n');
    return 2;
  }
  const promptStat = await fs.stat(opts.prompt).catch(() => null);
  if (!promptStat || !promptStat.isFile()) {
    process.stderr.write(`chat-driver: the prompt file does not exist: ${opts.prompt}\n`);
    return 2;
  }
  const pins = resolvePins();
  const timeoutMs = Math.round((opts.timeoutS ?? numberPin(PIN_TIMEOUT, 900)) * 1000);
  const pollMs = opts.pollMs ?? numberPin(PIN_POLL, 1000);
  const receipt = await runRoute({
    promptPath: opts.prompt,
    timeoutMs,
    pollMs,
    pins,
    log: (line) => process.stderr.write(`chat-driver: ${line}\n`),
  });
  process.stdout.write(`${JSON.stringify(receipt, null, 2)}\n`);
  if (opts.receipt) await fs.writeFile(opts.receipt, `${JSON.stringify(receipt, null, 2)}\n`);
  return 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main(process.argv.slice(2))
    .then((code) => {
      if (typeof code === 'number') process.exitCode = code;
    })
    .catch((err) => {
      process.stderr.write(`${(err && err.message) || err}\n`);
      process.exitCode = err instanceof PinError || err instanceof UsageError ? 2 : 1;
    });
}
