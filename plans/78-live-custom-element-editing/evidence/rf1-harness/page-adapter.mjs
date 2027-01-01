// RF.1 A.1/A.2/A.4 — the page adapter behind `RF1_PAGE_CMD`.
//
// `capture-controller.mjs` declares one argv interface and drives it once per
// call, as a command:
//
//   <cmd> marker                 -> print the open page's marker, exit 0
//   <cmd> seek <seconds>         -> move the open page's playhead, exit 0
//   <cmd> still <seconds> <file> -> write one still of the open page, exit 0
//   <cmd> reads                  -> print the open page's own reads (this run's
//                                   accepted response, post-commit history read
//                                   and admitted-live-refs read) as one JSON
//                                   object, exit 0 — run-sheet A.1 step 5
//
// This module is that command. Each call is a SEPARATE process, so the adapter
// never owns a page: it attaches to the page that is already open. That is the
// one-page rule — an adapter that launched its own page would break the marker
// chain and A.4's "same page" requirement.
//
// Modes:
//   --stub      offline: no browser, no page, placeholder stills. Proves the
//               argv surface, the exit codes and marker stability only.
//   (default)   real: attaches through the module named by $RF1_PAGE_DRIVER (or
//               --driver <module>), which must export
//               openPage() -> { marker, seek(t), still(t, file), reads() }
//               reads() is what `reads` drives; it refuses without $RF1_READS_JS.
//               No committed source fixes how the open editor page is reached
//               (page URL, CDP port, browser module path, selector), so the
//               driver is PIN AT FREEZE and real mode exits 2 naming it rather
//               than guessing.
//
// Offline, `$0` CPU, loopback only, Node built-ins only:
//   node page-adapter.mjs --selftest
//   node page-adapter.mjs --help

import { spawnSync } from 'node:child_process';
import { promises as fs } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import process from 'node:process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { PLACEHOLDER_PNG_B64 } from './capture-controller.mjs';

const DRIVER_PIN = 'RF1_PAGE_DRIVER';
const DRIVER_SOURCE =
  'report-small.md §"Visual retakes" / §"Files, PIDs, ports" — the run9 page ' +
  'controller is machine-local (/root/codex/le4/run9/); no committed source ' +
  'fixes the editor page URL, CDP port, browser module path or selector';

// One marker for the open page, stable across invocations: every call attaches
// to the same page, so it must not change per process.
const STUB_MARKER = process.env.RF1_STUB_MARKER || 'rf1-stub-page';

const PNG_PLACEHOLDER = Buffer.from(PLACEHOLDER_PNG_B64, 'base64');

class UsageError extends Error {}

const USAGE = `RF.1 page adapter — the command behind RF1_PAGE_CMD (offline --stub, Node built-ins only)

Usage:
  page-adapter.mjs marker [--stub]
      Print the open page's marker. One stable value per open page (the marker
      chain / one-page rule check reads this).

  page-adapter.mjs seek <seconds> [--stub]
      Move the open page's playhead to <seconds>. Never opens a page.

  page-adapter.mjs still <seconds> <outfile> [--stub]
      Write one still of the open page at <seconds> to <outfile>.

  page-adapter.mjs reads [--stub]
      Print the open page's own reads as one JSON object — the accepted response,
      the post-commit history read and the admitted-live-refs read that run-sheet
      A.1 step 5 writes for the gate. Never opens a page, never reloads one.

  page-adapter.mjs --selftest
      Offline proof of the argv surface above (no browser, no page, no tuple).

  page-adapter.mjs --help

Options:
  --stub            offline placeholder stills; proves the contract, not a page
  --driver <module> the real page driver module (default $${DRIVER_PIN})

Exit codes:
  0 ok · 1 the driver or the page failed · 2 usage, or ${DRIVER_PIN} unset
`;

function refusal() {
  return [
    `page-adapter: ${DRIVER_PIN} is unset — real mode needs the page driver, which is PIN AT FREEZE.`,
    `  pin:    ${DRIVER_PIN} (or --driver <module>)`,
    `  source: ${DRIVER_SOURCE}`,
    `  fix:    ${DRIVER_PIN}='<module exporting openPage()>' page-adapter.mjs marker`,
    '  contract: openPage() -> { marker, seek(t), still(t, file), reads() }; attach to the',
    '            open editor page, never launch one',
    '  ref:    plans/78-live-custom-element-editing/evidence/rf1-harness/README.md §"Decisions outstanding" item 2',
    '',
  ].join('\n');
}

// --- pages -------------------------------------------------------------------

// The committed accepted run's own three reads, in the shape the gate consumes
// (`outcome-checks.py --receipt/--history/--refs`). They are prep fixtures: the
// stub serves them so the argv surface and the read contract can be exercised
// offline, and nothing here reads as a freeze-day result.
const EVIDENCE_DIR = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'live-proof-final');

async function committedReads() {
  const read = async (name) => JSON.parse(await fs.readFile(path.join(EVIDENCE_DIR, name), 'utf8'));
  return {
    receipt: await read('commit-small1-receipt.json'),
    history: await read('rows-after-commit.json'),
    refs: await read('refs-small1.json'),
  };
}

// Stub page: no browser and no render. It proves the argv contract, marker
// stability and the reads→gate hand-off offline; it never proves the editor
// page, so nothing it writes is a tuple result.
function openStubPage() {
  return {
    marker: STUB_MARKER,
    seek: async (_t) => {},
    still: async (_t, file) => fs.writeFile(file, PNG_PLACEHOLDER),
    reads: committedReads,
  };
}

// A freeze-day host that sourced env.sh without re-pinning must refuse, not try
// to import a placeholder as a module path.
const DRIVER_PLACEHOLDER = /^(PIN_AT_FREEZE|TO_BE_PINNED)/i;

async function openDriverPage(moduleLocation) {
  const location = moduleLocation.trim();
  if (!location || DRIVER_PLACEHOLDER.test(location)) {
    process.stderr.write(refusal());
    return null;
  }
  const href = /^[a-z]+:\/\//i.test(location)
    ? location
    : pathToFileURL(path.resolve(location)).href;
  const mod = await import(href);
  const openPage = [mod.openPage, mod.default && mod.default.openPage, mod.default]
    .find((candidate) => typeof candidate === 'function');
  if (!openPage) {
    throw new Error(
      `${DRIVER_PIN}=${location} exports no openPage() — expected openPage() -> { marker, seek(t), still(t, file), reads() }`,
    );
  }
  const page = await openPage();
  for (const field of ['marker', 'seek', 'still', 'reads']) {
    if (page == null || page[field] == null) {
      throw new Error(`${DRIVER_PIN}=${location} openPage() returned no \`${field}\``);
    }
  }
  return page;
}

// --- CLI ---------------------------------------------------------------------

function parseArgs(argv) {
  if (argv.includes('--help') || argv.includes('-h')) return { help: true };

  const opts = { stub: false, driver: null, subcommand: null, argv: [] };
  const positionals = [];
  for (let i = 0; i < argv.length; i++) {
    const flag = argv[i];
    if (flag === '--selftest') opts.selftest = true;
    else if (flag === '--stub') opts.stub = true;
    else if (flag === '--driver') {
      const value = argv[++i];
      if (value === undefined || value.startsWith('--')) throw new UsageError('--driver needs a value');
      opts.driver = value;
    } else if (flag.startsWith('--')) throw new UsageError(`unknown flag ${flag}`);
    else positionals.push(flag);
  }
  if (opts.selftest) {
    if (positionals.length > 0) throw new UsageError('--selftest takes no subcommand');
    return opts;
  }
  if (positionals.length === 0) throw new UsageError('pick a subcommand: marker | seek | still');
  opts.subcommand = positionals[0];
  opts.argv = positionals.slice(1);
  return opts;
}

function seconds(value) {
  const t = Number(value);
  if (!Number.isFinite(t) || t < 0) throw new UsageError(`seek/still need <seconds> >= 0, got ${JSON.stringify(value)}`);
  return t;
}

async function run(opts) {
  if (!['marker', 'seek', 'still', 'reads'].includes(opts.subcommand)) {
    throw new UsageError(`unknown subcommand ${opts.subcommand} — pick marker | seek | still | reads`);
  }
  const page = opts.stub ? openStubPage() : await openDriverPage(opts.driver ?? process.env[DRIVER_PIN] ?? '');
  if (page === null) return 2;

  switch (opts.subcommand) {
    case 'marker':
      process.stdout.write(`${page.marker}\n`);
      return 0;
    case 'reads':
      process.stdout.write(`${JSON.stringify(await page.reads())}\n`);
      return 0;
    case 'seek': {
      const t = seconds(opts.argv[0]);
      await page.seek(t);
      process.stdout.write(`seek ${t} page ${page.marker}\n`);
      return 0;
    }
    default: {
      const t = seconds(opts.argv[0]);
      const file = opts.argv[1];
      if (!file) throw new UsageError('still needs <seconds> <outfile>');
      await fs.mkdir(path.dirname(path.resolve(file)), { recursive: true });
      await page.still(t, path.resolve(file));
      const { size } = await fs.stat(path.resolve(file));
      if (size === 0) throw new Error(`still wrote an empty file: ${file}`);
      process.stdout.write(`still ${t} ${path.resolve(file)} page ${page.marker}\n`);
      return 0;
    }
  }
}

// --- selftest ----------------------------------------------------------------

// Each assertion runs this module as a real child process, because the controller
// calls it that way: one process per subcommand.
function call(args, env = {}) {
  const result = spawnSync(process.execPath, [fileURLToPath(import.meta.url), ...args], {
    encoding: 'utf8',
    env: { ...process.env, RF1_PAGE_DRIVER: '', ...env },
  });
  return { code: result.status, out: result.stdout || '', err: result.stderr || '' };
}

async function selftest() {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), 'rf1-page-adapter-selftest-'));
  const failures = [];
  const check = (name, ok, detail = '') => {
    process.stdout.write(`${ok ? 'ok    ' : 'FAIL  '} ${name}${detail ? ` — ${detail}` : ''}\n`);
    if (!ok) failures.push(name);
  };

  try {
    const help = call(['--help']);
    check('--help exits 0 and prints the usage', help.code === 0 && help.out.includes('page-adapter.mjs marker'), `exit ${help.code}`);

    const bare = call([]);
    check('no subcommand exits 2 with the usage', bare.code === 2 && bare.err.includes('Usage:'), `exit ${bare.code}`);

    const unknown = call(['capture', '--stub']);
    check('unknown subcommand exits 2', unknown.code === 2, `exit ${unknown.code}`);

    const markerA = call(['marker', '--stub']);
    const markerB = call(['marker', '--stub']);
    check(
      'marker --stub prints one stable marker across invocations (one-page rule)',
      markerA.code === 0 && markerA.out.trim() !== '' && markerA.out === markerB.out,
      `${JSON.stringify(markerA.out.trim())} vs ${JSON.stringify(markerB.out.trim())}`,
    );

    const readsCall = call(['reads', '--stub']);
    let readsDoc = null;
    try {
      readsDoc = JSON.parse(readsCall.out);
    } catch {
      readsDoc = null;
    }
    check(
      'reads --stub prints one JSON object carrying this run’s three reads',
      readsCall.code === 0 &&
        readsDoc !== null &&
        typeof readsDoc.receipt === 'object' &&
        Array.isArray(readsDoc.history) &&
        readsDoc.history.length > 0 &&
        typeof readsDoc.refs === 'object' &&
        Object.keys(readsDoc.refs).length > 0,
      `exit ${readsCall.code}, ${JSON.stringify(readsCall.out || '').slice(0, 60)}`,
    );
    check(
      'reads --stub carries the committed accepted run’s own values (prep, not a proof)',
      readsDoc !== null &&
        readsDoc.history.at(-1).publication_id === 'txn-8e764a2d932340299d0b568793cbdf8d' &&
        Object.keys(readsDoc.refs).sort().join(',') === 'le4-cyan,le4-gold',
      readsDoc ? JSON.stringify(readsDoc.history.at(-1)) : 'no document',
    );

    const still = call(['still', '11.0', path.join(dir, 'after-11.0.png'), '--stub']);
    const written = await fs.stat(path.join(dir, 'after-11.0.png')).catch(() => null);
    check(
      'still 11.0 <file> --stub writes a non-empty file and exits 0',
      still.code === 0 && written !== null && written.size > 0,
      `exit ${still.code}, ${written ? `${written.size} bytes` : 'no file'}`,
    );

    const seek = call(['seek', '11.0', '--stub']);
    check('seek 11.0 --stub exits 0 and names the page', seek.code === 0 && seek.out.includes(markerA.out.trim()), `exit ${seek.code}`);

    const bad = call(['seek', 'later', '--stub']);
    check('seek <non-number> exits 2', bad.code === 2, `exit ${bad.code}`);

    const noFile = call(['still', '11.0', '--stub']);
    check('still without <outfile> exits 2', noFile.code === 2, `exit ${noFile.code}`);

    const unpinned = call(['marker']);
    check(
      `real mode without $${DRIVER_PIN} exits 2 naming the pin`,
      unpinned.code === 2 && unpinned.err.includes(DRIVER_PIN),
      `exit ${unpinned.code}`,
    );

    const placeholder = call(['marker', '--driver', 'PIN_AT_FREEZE_module_exporting_openPage']);
    check(
      'real mode with an un-re-pinned placeholder driver exits 2',
      placeholder.code === 2 && placeholder.err.includes(DRIVER_PIN),
      `exit ${placeholder.code}`,
    );

    const bogus = call(['marker', '--driver', path.join(dir, 'no-such-driver.mjs')]);
    check('real mode with a missing --driver module exits 1', bogus.code === 1, `exit ${bogus.code}`);

    const shapeless = path.join(dir, 'shapeless-driver.mjs');
    await fs.writeFile(shapeless, 'export default 42;\n');
    const noOpen = call(['marker', '--driver', shapeless]);
    check(
      'real mode driver without openPage() exits 1 naming the contract',
      noOpen.code === 1 && noOpen.err.includes('openPage()'),
      `exit ${noOpen.code}`,
    );
  } finally {
    await fs.rm(dir, { recursive: true, force: true });
  }

  if (failures.length > 0) {
    process.stdout.write(`page-adapter selftest: FAIL — ${failures[0]}${failures.length > 1 ? ` (+${failures.length - 1} more)` : ''}\n`);
    return 1;
  }
  process.stdout.write('page-adapter selftest: OK\n');
  return 0;
}

async function main(argv) {
  try {
    const opts = parseArgs(argv);
    if (opts.help) {
      process.stdout.write(USAGE);
      return 0;
    }
    return await (opts.selftest ? selftest() : run(opts));
  } catch (err) {
    if (!(err instanceof UsageError)) throw err;
    process.stderr.write(`page-adapter: ${err.message}\n\n${USAGE}`);
    return 2;
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main(process.argv.slice(2))
    .then((code) => { if (code !== null) process.exitCode = code; })
    .catch((err) => {
      process.stderr.write(`page-adapter: ${(err && err.message) || err}\n`);
      process.exitCode = 1;
    });
}
