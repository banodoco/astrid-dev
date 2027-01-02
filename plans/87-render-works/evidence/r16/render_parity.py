"""Plan 87-02: fail-closed evidence checks for a real isolated render.

The RGB bound is 3 code values (0..255), over all channels and pixels.
One frame of rounding tolerance is allowed for the authored extent. No
output length, guessed extent, or successful CLI exit is an oracle.
"""
from __future__ import annotations

import argparse
import array
import base64
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener
from fractions import Fraction
from pathlib import Path

RGB_BOUND = 3.0
DISK_FLOOR = 15 * 1024**3
# The Runtime's own maximum page size (its PAGE_MAX_LIMIT).
PAGE_MAX_LIMIT = 200
WITNESS_SCHEMA = 'p87-object32-frame16-v1'


class ParityError(RuntimeError):
    pass


def require(condition, message):
    if not condition:
        raise ParityError(message)


def positive(value, name):
    require(type(value) in (int, float) and math.isfinite(value) and value > 0,
            f"missing or invalid {name}")
    return value


def manifest_extent(manifest):
    # The film builder uses 'measurements'; the standard builder uses
    # 'measurement'. Never derive this oracle from the render itself.
    sections = [manifest[k] for k in ('measurement', 'measurements') if k in manifest]
    require(len(sections) == 1 and isinstance(sections[0], dict), 'missing unique fixture measurements')
    return positive(sections[0].get('content_extent_seconds'), 'manifest content_extent_seconds')


def manifest_witness(manifest):
    """Bind the producer's independently verified inventory to this accepted build.

    The App builder verifies generated source bytes/PTS and the canonical Runtime
    document before publishing this witness. Do not construct one from the render
    or from whatever media happens to be mounted in the preview.
    """
    measurement = manifest.get('measurement', manifest.get('measurements', {}))
    if 'source_frame_witness' not in measurement:
        # Preserve the missing-witness capture refusal. An absent inventory
        # never means expected-empty, including for a legacy film manifest.
        return None
    witness = measurement['source_frame_witness']
    require(isinstance(witness, dict) and witness.get('schema') == WITNESS_SCHEMA,
            'missing or unsupported fixture source-frame witness')
    head = manifest.get('accepted_head', {}) if manifest['variant'] == 'film-shaped' else measurement.get('actual_head', {})
    accepted = witness.get('accepted', {})
    for key in ('project_id', 'timeline_id', 'revision_id', 'publication_id', 'content_digest'):
        expected = manifest.get(key) if key in ('project_id', 'timeline_id') else head.get(key)
        require(isinstance(expected, str) and expected and accepted.get(key) == expected,
                f'witness accepted {key} differs from fixture manifest')
    require(type(witness.get('fps')) in (int, float) and witness['fps'] == 30,
            'missing or unsupported fixture witness frame clock')
    require(positive(witness.get('content_extent_seconds'), 'witness content extent') == manifest_extent(manifest),
            'witness content extent differs from manifest oracle')
    sources, clips = witness.get('sources'), witness.get('clips')
    require(isinstance(sources, list) and sources and isinstance(clips, list) and clips,
            'missing fixture witness source or clip inventory')
    by_object, markers = {}, set()
    for source in sources:
        object_id, kind = source.get('object_id'), source.get('kind')
        require(isinstance(object_id, str) and re.fullmatch(r'sha256:[0-9a-f]{64}', object_id)
                and object_id not in by_object and kind in ('image', 'video', 'audio'),
                'missing, duplicate or unsupported witness source object')
        by_object[object_id] = source
        if kind == 'audio':
            continue
        count, marker, pts = source.get('frame_count'), source.get('marker_id'), source.get('pts_seconds')
        require(source.get('marker_schema') == WITNESS_SCHEMA and type(count) is int and 0 < count <= 65536
                and source.get('verified_frames') == count and type(marker) is int and 0 < marker < 2**32
                and marker not in markers and isinstance(pts, list) and len(pts) == count,
                'missing or duplicate independently verified source marker')
        markers.add(marker)
        require(type(source.get('width')) is int and source['width'] >= 600
                and type(source.get('height')) is int and source['height'] >= 24,
                'missing verified source dimensions')
        source_fps = positive(source.get('fps'), 'verified source FPS') if kind == 'video' else 1
        require((kind != 'image' or count == 1) and all(type(p) in (int, float) and math.isfinite(p)
                and abs(p - i / source_fps) <= 0.000001 for i, p in enumerate(pts)),
                'missing or inconsistent independently verified source PTS')
    object_ids = measurement.get('runtime_object_ids')
    require(isinstance(object_ids, list) and len(object_ids) == len(by_object)
            and set(object_ids) == set(by_object), 'missing or unexpected canonical witness source objects')
    identities = set()
    for clip in clips:
        identity = (clip.get('occurrence_id'), clip.get('clip_id'))
        source = by_object.get(clip.get('object_id'))
        require(isinstance(identity[1], str) and identity[1] and identity not in identities
                and source and clip.get('kind') == source['kind']
                and type(clip.get('start_frame')) is int and clip['start_frame'] >= 0
                and type(clip.get('end_frame')) is int and clip['end_frame'] > clip['start_frame']
                and type(clip.get('source_from_seconds')) in (int, float)
                and math.isfinite(clip['source_from_seconds']) and clip['source_from_seconds'] >= 0,
                'missing or inconsistent object-bound witness clip')
        identities.add(identity)
    if manifest['variant'] == 'film-shaped':
        # App permits absent non-media inventory for legacy standard/large-shot
        # witnesses. Film must supply it: media absence cannot prove an authored
        # empty frame while a built-in or pack element is active.
        non_media = witness.get('non_media_clips')
        require(isinstance(non_media, list), 'missing film witness non-media inventory')
        for clip in non_media:
            require(isinstance(clip, dict), 'invalid film witness non-media clip')
            identity = (clip.get('occurrence_id'), clip.get('clip_id'))
            require('occurrence_id' in clip and identity[0] is None
                    and isinstance(identity[1], str) and identity[1] and identity not in identities
                    and isinstance(clip.get('clip_type'), str) and clip['clip_type']
                    and clip['clip_type'] not in ('media', 'audio')
                    and isinstance(clip.get('track_id'), str) and clip['track_id']
                    and type(clip.get('start_frame')) is int and clip['start_frame'] >= 0
                    and type(clip.get('end_frame')) is int and clip['end_frame'] > clip['start_frame'],
                    'missing, duplicate or invalid film witness non-media clip')
            identities.add(identity)
        parent_count, child_count = measurement.get('parent_clips'), measurement.get('child_clips')
        root_media = sum(clip.get('occurrence_id') is None for clip in clips)
        require(type(parent_count) is int and type(child_count) is int
                and parent_count == root_media + len(non_media) and child_count == len(clips) - root_media,
                'incomplete film witness clip inventory compared with accepted readback')
    return witness


def check_tuple(app_sha, checkout_manifest, runtime_lock, stack_manifest, installed_manifest):
    pins = {'app': app_sha, 'agent': checkout_manifest.get('agent', {}).get('sha'),
            'runtime': runtime_lock.get('source_commit')}
    for key, sha in pins.items():
        require(isinstance(sha, str) and re.fullmatch(r'[0-9a-f]{40}', sha), f'invalid {key} SHA')
    for key in ('agent', 'runtime'):
        for source in (checkout_manifest, stack_manifest, installed_manifest):
            require(source.get(key, {}).get('sha') == pins[key], f'{key} tuple mismatch')
    return pins


def mean_rgb_difference(expected, actual):
    require(len(expected) == len(actual) and len(expected) > 0 and len(expected) % 3 == 0,
            'RGB byte lengths differ or are empty')
    return sum(abs(x - y) for x, y in zip(expected, actual)) / len(expected)


def check_frame(expected, actual):
    difference = mean_rgb_difference(expected, actual)
    require(difference <= RGB_BOUND, f'RGB mean absolute difference {difference:.6f} exceeds {RGB_BOUND}')
    return difference


def command(args, strict_stderr=False, **kwargs):
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, **kwargs)
    require(result.returncode == 0, f'{args[0]} failed ({result.returncode}): '
            f'{result.stderr.decode(errors="replace")[-2000:]}')
    require(not strict_stderr or not result.stderr.strip(), f'decoder reported errors: {result.stderr.decode(errors="replace")[-2000:]}')
    return result.stdout


def json_command(args, **kwargs):
    return json.loads(command(args, **kwargs))


def decoded_video(path):
    # count_frames forces an actual decode rather than trusting container duration.
    probe = json_command(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0',
                          '-show_entries', 'stream=width,height,avg_frame_rate,nb_read_frames',
                          '-of', 'json', str(path)], strict_stderr=True)
    streams = probe.get('streams', [])
    require(len(streams) == 1, 'missing decoded video stream')
    stream = streams[0]
    width, height, count = (int(stream[k]) for k in ('width', 'height', 'nb_read_frames'))
    fps = Fraction(stream['avg_frame_rate'])
    require(width > 0 and height > 0 and count > 0 and fps > 0, 'invalid decoded video geometry or clock')
    require(width * height * 3 <= 256 * 1024**2, 'decoded frame exceeds byte ceiling')
    return width, height, count, fps


def check_duration(count, fps, extent):
    positive(extent, 'manifest content_extent_seconds')
    require(type(count) is int and count > 0 and fps > 0, 'missing decoded length')
    length = float(count / fps)
    require(abs(length - extent) <= float(1 / fps) + 0.001,
            f'decoded length {length:.6f}s differs from manifest extent {extent}s')
    return length


def decode_frame(path, width, height, frame=None):
    args = ['ffmpeg', '-v', 'error', '-xerror', '-i', str(path), '-map', '0:v:0', '-an']
    if frame is not None:
        args += ['-vf', f'select=eq(n\\,{frame})']
    raw = command(args + ['-frames:v', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', 'pipe:1'])
    require(len(raw) == width * height * 3, 'missing or wrong-sized decoded RGB frame')
    return raw


def audio_db(path, seconds):
    info = json_command(['ffprobe', '-v', 'error', '-select_streams', 'a:0',
                         '-show_entries', 'stream=channels', '-of', 'json', str(path)], strict_stderr=True)
    streams = info.get('streams', [])
    require(len(streams) == 1, 'missing audio stream')
    channels = streams[0].get('channels')
    require(type(channels) is int and 0 < channels <= 32, 'invalid audio channel count')
    raw = command(['ffmpeg', '-v', 'error', '-xerror', '-ss', str(seconds), '-i', str(path),
                   '-t', '1', '-map', '0:a:0', '-vn', '-ar', '48000', '-f', 'f32le', 'pipe:1'])
    require(len(raw) == 48000 * channels * 4, 'missing or truncated one-second audio window')
    samples = array.array('f', raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    require(all(math.isfinite(x) for x in samples), 'nonfinite decoded audio')
    power = math.fsum(x * x for x in samples) / len(samples)
    per_channel = [math.fsum(x * x for x in samples[c::channels]) / 48000 for c in range(channels)]
    # Silence is explicit JSON null rather than a nonstandard -Infinity number.
    return {'rms_dbfs': 10 * math.log10(power) if power else None, 'silence': power == 0,
            'samples': len(samples), 'channels': channels,
            'channel_rms_dbfs': [10 * math.log10(p) if p else None for p in per_channel]}


def check_completion(cli, task, events, outputs, project):
    require(cli.get('ok') is True, 'render command failed')
    data = cli.get('data', {})
    require(data.get('state') == 'completed', 'render is not completed')
    task_id, run_id, attempt_id = (data.get(k) for k in ('kernel_task_id', 'kernel_run_id', 'kernel_attempt_id'))
    require(all(isinstance(x, str) and x for x in (task_id, run_id, attempt_id)), 'missing render identities')
    require(task.get('state') == 'succeeded' or task.get('state') == 'completed', 'Runtime task not completed')
    for key, value in {'task_id': task_id, 'run_id': run_id, 'attempt_id': attempt_id,
                       'project_id': project, 'capability_id': 'rendering.render'}.items():
        require(task.get(key) == value, f'Runtime task {key} mismatch')
    terminal = [e for e in events if e.get('aggregate_type') == 'task' and e.get('aggregate_id') == task_id
                and e.get('event_type') in ('task.completed', 'task.failed', 'task.cancelled')]
    require(len(terminal) == 1 and terminal[0].get('event_type') == 'task.completed'
            and terminal[0].get('event_id'),
            'missing unique completion receipt (Runtime task.completed event): '
            f'{len(events)} run events read, task event types '
            f'{sorted({str(e.get("event_type")) for e in events if e.get("aggregate_id") == task_id})}')
    receipt = terminal[0]
    videos = [o for o in outputs if o.get('output_port') == 'video']
    require(len(videos) == 1, 'missing unique registered video output')
    video = videos[0]
    for key, value in {'task_id': task_id, 'run_id': run_id, 'attempt_id': attempt_id,
                       'project_id': project}.items():
        require(video.get(key) == value, f'registered output {key} mismatch')
    digest = video.get('digest')
    require(isinstance(digest, str) and re.fullmatch(r'sha256:[0-9a-f]{64}', digest), 'missing output digest')
    require(video.get('association_id') and video.get('object_id') and type(video.get('size')) is int
            and video['size'] > 0, 'missing registered output identity or size')
    payload = receipt.get('payload', {})
    require(payload.get('result') == task.get('result') and isinstance(task.get('result'), dict),
            'completion receipt result differs from Runtime task')
    require(any(o.get('digest') == digest and o.get('size') == video['size']
                for o in payload.get('objects', [])), 'completion receipt does not bind registered video')
    return {'task_id': task_id, 'run_id': run_id, 'attempt_id': attempt_id,
            'completion_event_id': receipt['event_id'], 'video': video}


def check_output(path, video):
    with Path(path).open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    require(Path(path).stat().st_size == video['size'] and 'sha256:' + digest == video['digest'],
            'materialized video differs from registered output')
    return digest


def disk_free(path):
    free = shutil.disk_usage(path).free
    require(free >= DISK_FLOOR, f'free disk {free} below 15 GiB floor')
    return free


def check_timing(wall_seconds, deadline_seconds, peak_rss_bytes):
    positive(wall_seconds, 'render wall time')
    positive(deadline_seconds, 'attempt deadline')
    positive(peak_rss_bytes, 'peak RSS')
    require(wall_seconds <= deadline_seconds, 'render exceeded attempt deadline')
    return {'wall_seconds': wall_seconds, 'attempt_deadline_seconds': deadline_seconds,
            'peak_rss_bytes': peak_rss_bytes}


# Use the actual mounted PlayerRef and its native composition viewport, as in
# App tests/e2e/timeline/viewing-parity/frames.ts. No simulated editor pixels.
PREVIEW = r"""
import {existsSync, readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const cfg = JSON.parse(process.env.RENDER_PARITY_CAPTURE);
let witness, contract;
if (cfg.witness_path) {
  const raw = readFileSync(cfg.witness_path);
  if (createHash('sha256').update(raw).digest('hex') !== cfg.witness_sha256)
    throw Error('fixture witness changed before preview capture');
  witness = JSON.parse(raw);
  contract = await import('./scripts/save-loop/build-fixture.mjs');
  for (const name of ['sampleFixtureWitness', 'readFixturePreview', 'assertFixturePreview'])
    if (typeof contract[name] !== 'function') throw Error('missing App witness export: ' + name);
}
const proofs = [];
const DIAGNOSTIC_HTML_LIMIT = 20000;
const SURFACE = '[data-testid="video-editor-preview-surface"]';
const UNAVAILABLE_TARGET = '[data-preview-target]';

// A preview wait that never settles is otherwise silent on the hosted runner:
// keep the page's own console and network evidence for the failure report, and
// let every post-navigation failure reach that one writer, once.
let page = null, waited = null, diagnosticsCaptured = false, fixturePreviewDiag = null;
const consoleMessages = [], failedRequests = [];
// PlayerRef, native readyState and matching RGB remain insufficient without
// the producer's accepted inventory and actual object/frame pixel readback.
function requireIndependentMediaWitness(sample, observed) {
  if (witness) return;
  throw Error(`missing independent source-frame witness at timeline frame ${sample.frame} ` +
    `(observed canvases=${observed.canvases}, native videos=${observed.videos}): ` +
    'need the accepted-revision active-media inventory at this sample (including expected empty) ' +
    'and source object identity plus mapped frame/PTS independently verified on every actual ' +
    'managed decoder canvas or native video after seek; fixture variant ' + cfg.variant +
    ' has no measurement(s).source_frame_witness');
}
async function capturePreviewDiagnostics(error, anchor) {
  if (diagnosticsCaptured) return null;
  diagnosticsCaptured = true;
  const diagnostics = {stage: 'preview', error: String((error && error.message) || error),
    url: page ? page.url() : null, waited_for: anchor, console: consoleMessages,
    failed_requests: failedRequests, html: null, html_bytes: 0,
    ...(fixturePreviewDiag ? {fixture_preview: fixturePreviewDiag} : {})};
  try {
    const html = await page.content();
    diagnostics.html_bytes = html.length;
    diagnostics.html = html.slice(0, DIAGNOSTIC_HTML_LIMIT);
  } catch (readError) {
    diagnostics.html_error = String((readError && readError.message) || readError);
  }
  if (cfg.diagnostics_path) writeFileSync(cfg.diagnostics_path, JSON.stringify(diagnostics));
  return diagnostics;
}
async function previewAnchorFailure(anchor, error) {
  const diagnostics = await capturePreviewDiagnostics(error, anchor);
  return Error(`preview stage: the committed revision anchor never appeared: ` +
    `no ${anchor.revision} on ${anchor.surface} without ${anchor.unavailable} ` +
    `(html ${diagnostics.html_bytes} bytes, ${consoleMessages.length} console messages, ` +
    `${failedRequests.length} failed requests, diagnostics ${cfg.diagnostics_path || 'not captured'}): ` +
    diagnostics.error);
}

// The two operands assertFixturePreview compares, captured when it refuses. A
// refusal that says only "missing or unexpected preview media" cannot name the
// object the surface was missing or carrying instead, and the hosted runner
// discards this scratch tree, so both sides travel in the preview diagnostics
// and in one stable RENDER_PARITY_DIAG line. Diagnostics only: every
// assertion, bound and classification above is unchanged, and nothing below
// runs on the pass path.

function writePreviewDiagnostics(diagnostics) {
  if (!cfg.diagnostics_path) return;
  try {
    writeFileSync(cfg.diagnostics_path, JSON.stringify(diagnostics));
  } catch (writeError) {
    // A diagnostic write never replaces the failure the runner needs to see.
  }
}

// Self-contained: this function runs in the page. It never throws, because
// reading a diagnostic must never replace the failure the runner needs to see.
function previewSurfaceInventory() {
  const surface = '[data-testid="video-editor-preview-surface"]';
  const out = {surface, surface_count: 0, composition_count: 0, revision_id: null, target: null,
    media_total: 0, media_truncated: false, media: [], error: null};
  try {
    out.surface_count = document.querySelectorAll(surface).length;
    out.target = document.querySelector('[data-preview-target]')?.getAttribute('data-preview-target') ?? null;
    const compositions = document.querySelectorAll(surface + ' .__remotion-player');
    out.composition_count = compositions.length;
    if (!compositions.length) return out;
    const composition = compositions[0];
    out.revision_id = composition.closest?.('[data-preview-revision]')
      ?.getAttribute('data-preview-revision') ?? null;
    const nodes = Array.from(composition.querySelectorAll('canvas,video,img'));
    out.media_total = nodes.length;
    out.media_truncated = nodes.length > 64;
    out.media = nodes.slice(0, 64).map((node, index) => {
      const kind = String(node.tagName || '').toLowerCase();
      const row = {index, kind, width: null, height: null, complete: null, ready_state: null,
        seeking: null, current_src: null, current_src_length: null,
        poster: node.getAttribute?.('poster') ?? null,
        class_name: typeof node.className === 'string' ? node.className : null,
        marker_rgba: null, error: null};
      try {
        row.width = kind === 'video' ? node.videoWidth : kind === 'img' ? node.naturalWidth : node.width;
        row.height = kind === 'video' ? node.videoHeight : kind === 'img' ? node.naturalHeight : node.height;
        row.complete = kind === 'img' ? !!node.complete : null;
        row.ready_state = kind === 'video' ? node.readyState : null;
        row.seeking = kind === 'video' ? !!node.seeking : null;
        const src = String(node.currentSrc || node.src || '');
        row.current_src = src.slice(0, 200);
        row.current_src_length = src.length;
        const probe = document.createElement('canvas');
        probe.width = 50; probe.height = 1;
        const context = probe.getContext('2d');
        context.imageSmoothingEnabled = false;
        context.drawImage(node, 0, 0, 600, 24, 0, 0, 50, 1);
        row.marker_rgba = Array.from(context.getImageData(0, 0, 50, 1).data);
      } catch (readError) {
        row.error = String((readError && readError.message) || readError);
      }
      return row;
    });
  } catch (error) {
    out.error = String((error && error.message) || error);
  }
  return out;
}

function previewMarker(rgba) {
  try {
    return Array.isArray(rgba) && typeof contract?.readFixtureMarker === 'function'
      ? contract.readFixtureMarker(rgba) : null;
  } catch (error) {
    return null;
  }
}

function fixturePreviewExpectedRow(row) {
  return {clip_id: row.clip_id ?? null, kind: row.kind ?? null, object_id: row.object_id ?? null,
    occurrence_id: row.occurrence_id ?? null, marker_id: row.marker_id ?? null,
    source_frame: row.source_frame ?? null, source_pts_seconds: row.source_pts_seconds ?? null,
    start_frame: row.start_frame ?? null, end_frame: row.end_frame ?? null,
    width: row.width ?? null, height: row.height ?? null};
}

// The same pairing predicate assertFixturePreview applies, evaluated without
// throwing so a refusal can name the exact missing and unexpected objects. It
// never decides pass or fail; the assertion above is what decides.
function fixturePreviewDiff(expected, media) {
  const remaining = [...expected];
  const unexpected = [];
  let matched = 0;
  media.forEach((row, index) => {
    const marker = row.marker ?? null;
    const at = remaining.findIndex(want => want.marker_id === marker?.marker_id
      && want.source_frame === marker?.source_frame && want.width === row.width && want.height === row.height
      && (want.kind === 'image' ? row.kind === 'img' : ['canvas', 'video'].includes(row.kind)));
    if (at < 0) {
      unexpected.push({index, kind: row.kind, width: row.width, height: row.height,
        marker_id: marker?.marker_id ?? null, source_frame: marker?.source_frame ?? null,
        decode_error: row.error ?? null, current_src: row.current_src ?? null});
      return;
    }
    matched += 1;
    remaining.splice(at, 1);
  });
  return {expected_count: expected.length, observed_count: media.length, matched,
    missing: remaining.map(fixturePreviewExpectedRow), unexpected};
}

async function reportFixturePreviewFailure(phase, sample, expected, observed, error) {
  let inventory = null;
  try {
    inventory = await page.evaluate(previewSurfaceInventory);
  } catch (readError) {
    inventory = {error: String((readError && readError.message) || readError), media: [], media_total: 0};
  }
  const media = (Array.isArray(inventory?.media) ? inventory.media : []).map(row => {
    const {marker_rgba: rgba, ...rest} = row;
    return {...rest, marker: previewMarker(rgba)};
  });
  let player = null;
  try {
    player = await page.evaluate(() => ({current_frame: window.__frameParityPlayer?.getCurrentFrame?.() ?? null,
      playing: window.__frameParityPlayer?.isPlaying?.() ?? null,
      scale: window.__frameParityPlayer?.getScale?.() ?? null}));
  } catch (playerError) {
    player = {error: String((playerError && playerError.message) || playerError)};
  }
  const expectedVisual = expected.active_media.filter(row => row.kind !== 'audio');
  fixturePreviewDiag = {stage: 'fixture-preview', phase, frame: sample.frame,
    error: String((error && error.message) || error),
    accepted: expected.accepted, witness_schema: expected.schema,
    expected_empty: expected.expected_empty, expected_empty_visual: expected.expected_empty_visual,
    expected: {visual_count: expectedVisual.length, active_media_kinds: expected.active_media.map(row => row.kind),
      visual: expectedVisual.map(fixturePreviewExpectedRow), non_media: expected.active_non_media},
    observed: {revision_id: observed?.revision_id ?? null, project_id: observed?.project_id ?? null,
      timeline_id: observed?.timeline_id ?? null, frame: observed?.frame ?? null,
      unavailable: observed?.unavailable ?? null,
      media_count: Array.isArray(observed?.media) ? observed.media.length : null},
    inventory: {...inventory, media}, diff: fixturePreviewDiff(expectedVisual, media), player};
  try {
    process.stderr.write('RENDER_PARITY_DIAG=' + JSON.stringify(fixturePreviewDiag) + '\n');
  } catch (writeError) {
    // Diagnostics only; never a second failure.
  }
  if (!existsSync(cfg.diagnostics_path || '')) {
    writePreviewDiagnostics({stage: 'preview', error: fixturePreviewDiag.error,
      fixture_preview: fixturePreviewDiag});
  }
  return fixturePreviewDiag;
}

// Same assertion, same classification: only a refusal gains the operand
// capture, and the original error is what still propagates.
async function assertFixturePreviewOrReport(phase, sample, expected, observed) {
  try {
    return contract.assertFixturePreview(expected, observed);
  } catch (error) {
    await reportFixturePreviewFailure(phase, sample, expected, observed, error);
    throw error;
  }
}
const {chromium} = await import(process.env.SAVE_LOOP_PLAYWRIGHT || 'playwright');
const browser = await chromium.launch({executablePath: process.env.SAVE_LOOP_CHROME, headless: true});
try {
  page = await browser.newPage({viewport: {width: cfg.width + 64, height: cfg.height + 64}, deviceScaleFactor: 1});

  page.on('console', message => {
    if (consoleMessages.length < 50) consoleMessages.push(`${message.type()}: ${message.text()}`);
  });
  page.on('requestfailed', request => {
    if (failedRequests.length < 50)
      failedRequests.push(`${request.method()} ${request.url()}: ${request.failure()?.errorText ?? ''}`);
  });
  const url = new URL('/tools/video-editor', cfg.origin);
  url.search = new URLSearchParams({connect:'1', project:cfg.project, timeline:cfg.timeline});
  await page.goto(url.toString());
  const revision = '[data-preview-revision=' + JSON.stringify(String(cfg.revision)) + ']';
  // previewRevisionLabel() is '' for a committed delivery, so RemotionPreview
  // does not render preview-revision-label here. Anchor on the attributes an
  // accepted delivery carries, and refuse an unavailable target: the product
  // sets data-preview-target only from a delivery's unavailableTarget.
  waited = {surface: SURFACE, revision, unavailable: UNAVAILABLE_TARGET};
  try {
    await page.waitForFunction(({surface,revision,unavailable}) => !!document.querySelector(surface) &&
      !!document.querySelector(revision) &&
      !document.querySelector(unavailable), waited, {timeout:900000});
  } catch (error) {
    throw await previewAnchorFailure(waited, error);
  }
  const player = page.locator(`${SURFACE} .__remotion-player`);
  for (const sample of cfg.samples) {
    await page.waitForFunction(revision => document.querySelector(`[data-preview-revision="${CSS.escape(revision)}"]`) && !document.querySelector('[data-preview-target]'), cfg.revision, {timeout:900000});
    await page.evaluate(({frame,width,height,revision,surface}) => {
      const anchorNode = document.querySelector(revision) || document.querySelector(surface);
      if (!anchorNode)
        throw Error('preview stage: no committed preview anchor: missing ' + revision + ' and ' + surface);
      const key = Object.keys(anchorNode).find(k => k.startsWith('__reactFiber$'));
      let fiber = key && anchorNode[key];
      for (let d=0; fiber && d<100; d++,fiber=fiber.return) {
        let hook=fiber.memoizedState;
        for (let i=0; hook && i<100; i++,hook=hook.next) {
          const ref=hook.memoizedState?.current;
          if (typeof ref?.seekTo !== 'function' || typeof ref?.setVolume !== 'function') continue;
          window.__frameParityPlayer=ref; ref.pause(); ref.seekTo(frame);
          const host=ref.getContainerNode();
          if (!host) throw Error('missing native Player host');
          host.dataset.frameParityNativeHost='true';
          if (!document.getElementById('frame-parity-native-size')) {
            const style=document.createElement('style'); style.id='frame-parity-native-size';
            style.textContent=`[data-frame-parity-native-host="true"]{position:fixed!important;left:32px!important;top:32px!important;z-index:2147483647!important;width:${width}px!important;height:${height}px!important;min-width:${width}px!important;min-height:${height}px!important;flex:0 0 ${width}px!important}`;
            document.head.appendChild(style);
          }
          return;
        }
      }
      throw Error('actual PlayerRef not found');
    }, {...sample,width:cfg.width,height:cfg.height,revision,surface:SURFACE});
    await page.evaluate(() => document.fonts.ready);
    await page.waitForFunction(({frame,width,height,revision}) => {
      const ref=window.__frameParityPlayer;
      const node=document.querySelector('[data-testid="video-editor-preview-surface"] .__remotion-player');
      const box=node?.getBoundingClientRect();
      const cover=document.querySelector('[data-testid="preview-first-frame-cover"]');
      return ref?.getCurrentFrame()===frame && !ref.isPlaying() && ref.getScale()===1 &&
        box?.width===width && box?.height===height && devicePixelRatio===1 &&
        document.querySelector(`[data-preview-revision="${CSS.escape(revision)}"]`) &&
        !document.querySelector('[data-preview-target], [data-testid="preview-loading-placeholder"], [data-testid="preview-media-error"]') &&
        (!cover || getComputedStyle(cover).opacity==='0') &&
        [...node.querySelectorAll('img')].every(i=>i.complete && i.naturalWidth>0) &&
        [...node.querySelectorAll('video')].every(v=>v.readyState>=2 && !v.seeking);
    }, {...sample,width:cfg.width,height:cfg.height,revision:cfg.revision}, {timeout:60000});
    await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
    if (await page.evaluate(()=>window.__frameParityPlayer.getCurrentFrame())!==sample.frame) throw Error('preview frame moved');
    const observed = await page.evaluate(() => {
      const node=document.querySelector('[data-testid="video-editor-preview-surface"] .__remotion-player');
      if (!node) throw Error('missing native composition viewport');
      return {canvases:node.querySelectorAll('canvas').length, videos:node.querySelectorAll('video').length};
    });
    requireIndependentMediaWitness(sample, observed);
    const expected = contract.sampleFixtureWitness(witness, sample.frame);
    const before = await page.evaluate(contract.readFixturePreview);
    await assertFixturePreviewOrReport('before-screenshot', sample, expected, before);
    await player.screenshot({path:sample.path, animations:'disabled'});
    // Refuse a source/revision/frame change during screenshot capture as well.
    const after = await page.evaluate(contract.readFixturePreview);
    const proof = await assertFixturePreviewOrReport('after-screenshot', sample, expected, after);
    proofs.push({...proof, expected_empty:expected.expected_empty,
      active_media:expected.active_media, before, after});
  }
} catch (error) {
  // Reached by everything the anchor wait does not cover: a failed load, a
  // post-navigation throw, or a later capture step. Keep the dump, and never
  // let writing it replace the failure the runner actually needs to see.
  try { await capturePreviewDiagnostics(error, waited); } catch {}
  throw error;
} finally { await browser.close(); }
process.stdout.write(JSON.stringify({status:'pass', schema:witness.schema, accepted:witness.accepted,
  witness_sha256:cfg.witness_sha256, samples:proofs}));
"""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ParityError('unexpected redirect from isolated Runtime')


def api(origin, path):
    with build_opener(NoRedirect()).open(origin + '/api/runtime' + path, timeout=60) as response:
        data = json.load(response)
    return data.get('data', data)


def pages(origin, path):
    rows, seen = [], set()
    while True:
        page = api(origin, path + ('?cursor=' + quote(cursor, safe='') if seen else ''))
        require(isinstance(page.get('items'), list), 'missing Runtime result page')
        rows.extend(page['items'])
        cursor = page.get('next_cursor')
        if cursor is None:
            return rows
        require(isinstance(cursor, str) and cursor and cursor not in seen, 'invalid Runtime pagination')
        seen.add(cursor)


def numeric_cursor(scope, row_id):
    """The Runtime's keyset cursor in its numeric form.

    A cursor is the base64url of {"v": 1, "s": scope, "k": [row id]}; the
    numeric flag selects the Runtime's exact `id > ?` keyset over the legacy
    `CAST(id AS TEXT) > ?` comparison.
    """
    raw = json.dumps({'v': 1, 's': scope, 'k': [str(row_id)], 'numeric': True},
                     separators=(',', ':'), sort_keys=True).encode()
    return base64.urlsafe_b64encode(raw).decode('ascii').rstrip('=')


def run_events(origin, run_id):
    """Every event of one run, in Runtime order.

    A plain Runtime cursor is a legacy string key: the next request for it
    filters `id > key AND CAST(id AS TEXT) > key`, so a row whose id has more
    digits than the key sorts below it and is skipped. A run's terminal receipt
    is its newest row, so that skip loses exactly the event this driver judges:
    against the pinned Runtime, a run spanning ids 50..132 answered 99 of 132
    rows and no task.completed. Page the Runtime's numeric keyset instead, and
    refuse a page that does not advance, so a truncated read can never be
    mistaken for a missing receipt.
    """
    path = '/v1/runs/' + quote(run_id, safe='') + '/events'
    scope = 'events:' + run_id
    rows, cursor = [], None
    while True:
        page = api(origin, path + '?limit=' + str(PAGE_MAX_LIMIT)
                   + ('&cursor=' + quote(cursor, safe='') if cursor else ''))
        require(isinstance(page.get('items'), list), 'missing Runtime event page')
        items = page['items']
        if not items:
            return rows
        sequences = [row.get('sequence') for row in items]
        require(all(type(sequence) is int for sequence in sequences)
                and sequences == sorted(set(sequences))
                and (not rows or sequences[0] > rows[-1]['sequence']),
                'Runtime event page is not strictly ordered by sequence')
        rows.extend(items)
        cursor = numeric_cursor(scope, sequences[-1])


def load(path):
    return json.loads(path.read_text())


def owned_stack(args):
    root_arg = Path(os.environ['SAVE_LOOP_ROOT'])
    root = root_arg.resolve(strict=True)
    require(root_arg == root and (root / '.sl1-stack-owned').read_text() == f'astrid-app-sl1-stack-v1 {root}',
            'not the exact owned isolated stack')
    origin = os.environ['SAVE_LOOP_BASE_URL'].rstrip('/')
    url = urlsplit(origin)
    require(url.scheme == 'http' and url.hostname in ('localhost', '127.0.0.1', '::1')
            and not (url.username or url.password or url.path or url.query or url.fragment), 'not an isolated local origin')
    editor, _, door = (int(p) for p in (root / 'ports').read_text().strip().split(','))
    require(url.port == editor, 'editor origin does not match stack ports')
    app = args.app.resolve(strict=True)
    pid = int((root / 'editor.pid').read_text())
    proc = Path('/proc') / str(pid)
    require((proc / 'cwd').resolve(strict=True) == app and b'dev-local-workspace.mjs' in (proc / 'cmdline').read_bytes()
            and os.fsencode(root / 'data') in (proc / 'cmdline').read_bytes(), 'wrong live editor checkout or stack')
    require(not command(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=app).strip(), 'App checkout has tracked edits')
    app_sha = command(['git', 'rev-parse', 'HEAD'], cwd=app).decode().strip()
    program = root / 'program'
    current = (program / 'current').read_text().strip()
    require(re.fullmatch(r'[A-Za-z0-9._-]+', current) and current not in ('.', '..'), 'invalid installed version')
    version = (program / 'versions' / current).resolve(strict=True)
    require(version.is_relative_to(program / 'versions'), 'installed version escapes stack')
    pins = check_tuple(app_sha, load(app / 'public/install-manifest.json'), load(app / 'runtime.lock.json'),
                       load(root / 'install-manifest.json'), load(version / 'manifest.json'))
    identity = load(version / 'version.json').get('identity')
    require(isinstance(identity, dict) and identity and api(origin, '/v1/health').get('identity') == identity,
            'live Runtime identity differs from installed version')
    env = {k:v for k,v in os.environ.items() if not k.startswith('ASTRID_RUNTIME_')}
    env.update(HOME=str(root / 'home'), TMPDIR=str(root / 'tmp'), ASTRID_RUNTIME_DATA_ROOT=str(root / 'data'),
               ASTRID_RUNTIME_DOOR_PORT=str(door), ASTRID_RUNTIME_CLI=str(version / 'py/bin/astrid-runtime'),
               ASTRID_RUNTIME_LAUNCHER=str(version / 'py/bin/astrid-runtime'))
    for key, path in {'DATA':'share', 'STATE':'state', 'CACHE':'cache'}.items():
        env['XDG_' + key + '_HOME'] = str(root / 'home/.local' / path) if key != 'CACHE' else str(root / 'home/.cache')
    env['XDG_CONFIG_HOME'] = str(root / 'home/.config')
    cli = version / 'py/bin/astrid'
    require(cli.is_file() and os.access(cli, os.X_OK), 'missing installed astrid CLI')
    require(os.path.isabs(env.get('SAVE_LOOP_CHROME', '')) and os.access(env['SAVE_LOOP_CHROME'], os.X_OK), 'missing save-loop Chrome')
    return root, app, origin, env, cli, pins


def manifest_revision(manifest):
    if manifest.get('variant') == 'film-shaped':
        head = manifest.get('accepted_head', {})
    else:
        head = manifest.get('measurement', {}).get('actual_head', {})
    revision = head.get('revision_id')
    require(isinstance(revision, str) and revision, 'missing accepted fixture revision')
    return revision


def peak_sample(root, child):
    rows = {}
    for line in command(['ps', '-eo', 'pid=,ppid=,rss=,args=']).decode().splitlines():
        fields = line.strip().split(None, 3)
        if len(fields) == 4:
            pid, parent, rss = map(int, fields[:3]); rows[pid] = (parent, rss, fields[3])
    owned = {child} | {pid for pid, row in rows.items() if str(root) + '/' in row[2]}
    while True:
        more = {pid for pid, row in rows.items() if row[0] in owned} - owned
        if not more:
            break
        owned.update(more)
    return sum(row[1] for pid, row in rows.items() if pid in owned) * 1024


def run_render(args, root, env, scratch, report):
    started = time.monotonic()
    peak = 0
    minimum = disk_free(root)
    with (scratch / 'render.stdout').open('wb') as stdout, (scratch / 'render.stderr').open('wb') as stderr:
        with subprocess.Popen(args, env=env, stdout=stdout, stderr=stderr) as child:
            try:
                while child.poll() is None:
                    peak = max(peak, peak_sample(root, child.pid))
                    minimum = min(minimum, shutil.disk_usage(root).free)
                    require(time.monotonic() - started <= 3660, 'render CLI did not return within wait ceiling; check admitted task')
                    time.sleep(1)
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait()
            code = child.returncode
    report['render_wall_seconds'] = time.monotonic() - started
    report['peak_sampled_rss_bytes'] = peak
    report['minimum_free_disk_bytes'] = min(minimum, shutil.disk_usage(root).free)
    require(report['minimum_free_disk_bytes'] >= DISK_FLOOR, 'disk dropped below 15 GiB during render')
    require(code == 0, f'product render command failed ({code}); see {scratch}')
    diagnostics = (scratch / 'render.stderr').read_text(errors='replace')
    require('owned process identity was reused' not in diagnostics and 'cleanup-uncertain' not in diagnostics,
            'custody uncertainty in render CLI diagnostics')
    return load(scratch / 'render.stdout')


def log_positions(root):
    # Only inspect logs in this private stack; never an owner log or a sibling.
    # macOS venues and SDK-launched hosts write under data/; the Linux Runtime
    # supervisor drains the pack-host service into XDG_STATE_HOME/astrid-runtime/logs.
    state = Path(os.environ.get('XDG_STATE_HOME') or root / 'home' / '.local' / 'state')
    positions = {}
    for base in (root / 'data', state / 'astrid-runtime' / 'logs'):
        for directory, children, files in os.walk(base, followlinks=False):
            depth = len(Path(directory).relative_to(base).parts)
            children[:] = [c for c in children if depth < 6 and c not in ('objects','media','node_modules','attempts')]
            for name in ('generic-host.log', 'service-pack-host.log'):
                walked = Path(directory) / name
                if name in files and not walked.is_symlink():
                    # One position per file, however the two trees spell it.
                    path = walked.resolve()
                    positions.setdefault(path, (path.stat().st_ino, path.stat().st_size))
    return positions


def attempt_deadline(root, offsets, proof):
    deadlines = []
    for path, (inode, size) in log_positions(root).items():
        old_inode, old_size = offsets.get(path, (inode, 0))
        require(old_inode == inode and size >= old_size, 'host log rotated during render')
        with path.open('rb') as stream:
            stream.seek(old_size)
            for raw in stream:
                line = raw.decode(errors='replace')
                require('owned process identity was reused' not in line and 'cleanup-uncertain' not in line,
                        'custody uncertainty in render host log')
                marker = 'generic host: lease-pump '
                if marker not in line:
                    continue
                row = json.loads(line.split(marker, 1)[1])
                if row.get('task_id') == proof['task_id'] and row.get('attempt_id') == proof['attempt_id']:
                    if row.get('deadline_at') and isinstance(row.get('deadline_remaining_seconds'), (int,float)):
                        deadlines.append(row['elapsed_seconds'] + row['deadline_remaining_seconds'])
    require(deadlines, 'missing exact-attempt effective deadline diagnostics')
    return min(deadlines)


def run(args, report):
    root, app, origin, env, cli, pins = owned_stack(args)
    report['tuple'] = pins
    report['free_disk_before_bytes'] = disk_free(root)
    times = [float(t) for t in args.times.split(',')]
    require(times and len(set(times)) == len(times) and all(math.isfinite(t) and t >= 0 for t in times), 'invalid sample times')
    scratch = Path(tempfile.mkdtemp(prefix='render-parity-', dir=root))
    report['scratch'] = str(scratch)
    env['SAVE_LOOP_SCRATCH'] = str(scratch)
    report['stage'] = 'fixture'
    builder = ['node', 'scripts/save-loop/build-fixture.mjs', '--variant', args.variant]
    if args.clips is not None:
        builder += ['--clips', str(args.clips)]
    if args.content_extent:
        builder += ['--content-extent']
    command(builder, cwd=app, env=env, timeout=7200)
    manifests = list(scratch.glob('manifest-*.json'))
    require(len(manifests) == 1, 'missing unique generated fixture manifest')
    manifest = load(manifests[0])
    require(manifest.get('variant') == args.variant, 'fixture variant mismatch')
    extent = manifest_extent(manifest)
    project, timeline = manifest['project_id'], manifest['timeline_id']
    revision = manifest_revision(manifest)
    report.update(project_id=project, timeline_id=timeline, revision_id=revision, content_extent_seconds=extent)
    witness = manifest_witness(manifest)
    witness_path, witness_sha256 = None, None
    if witness is not None:
        # Large inventories belong in a file, not an environment-variable value.
        witness_path = scratch / 'source-frame-witness.json'
        raw_witness = json.dumps(witness, allow_nan=False, sort_keys=True).encode()
        witness_path.write_bytes(raw_witness)
        witness_sha256 = hashlib.sha256(raw_witness).hexdigest()
    require(all(t + 1 <= extent + 0.001 for t in times), 'sample audio window extends past authored content')
    route = '/v1/projects/' + quote(project, safe='') + '/timelines'
    def check_head():
        heads = [x for x in pages(origin, route) if x.get('timeline_id') == timeline]
        require(len(heads) == 1 and heads[0].get('head_revision_id') == revision, 'accepted fixture revision changed')
        if witness is not None:
            require(heads[0].get('head_publication_id') == witness['accepted']['publication_id'],
                    'accepted witness publication differs from Runtime head')
            current = api(origin, route + '/' + quote(timeline, safe='')
                          + '/composition-revisions/' + quote(revision, safe=''))
            require(current.get('revision_id') == revision
                    and current.get('content_digest') == witness['accepted']['content_digest'],
                    'accepted witness revision/digest differs from Runtime')
    check_head()
    report['stage'] = 'render'
    offsets = log_positions(root)
    result = run_render([str(cli), 'timelines', 'render', '--project', project, timeline, '--wait', '--json', '--timeout-seconds', '3600'], root, env, scratch, report)
    data = result.get('data', {})
    task_id, run_id = data.get('kernel_task_id'), data.get('kernel_run_id')
    require(task_id and run_id, 'render did not return task/run identities')
    report.update(task_id=task_id, run_id=run_id)
    task_path = '/v1/tasks/' + quote(task_id, safe='')
    proof = check_completion(result, api(origin, task_path), run_events(origin, run_id),
                             pages(origin, task_path + '/managed-outputs'), project)
    report.update(proof)
    check_head()
    report.update(check_timing(report['render_wall_seconds'], attempt_deadline(root, offsets, proof), report['peak_sampled_rss_bytes']))
    report['stage'] = 'decode'
    disk_free(root)
    video_path = scratch / 'registered-video.mp4'
    with build_opener(NoRedirect()).open(origin + '/api/runtime/v1/objects/' + quote(proof['video']['object_id'], safe=''), timeout=60) as response, video_path.open('xb') as output:
        shutil.copyfileobj(response, output)
    report['output_sha256'] = check_output(video_path, proof['video'])
    width, height, count, fps = decoded_video(video_path)
    report['decoded_length_seconds'] = check_duration(count, fps, extent)
    report['decoded_frames'] = count
    report['fps'] = str(fps)
    require(witness is None or fps == witness['fps'], 'decoded frame clock differs from fixture witness')
    report['stage'] = 'preview'
    disk_free(root)
    samples = [{'time_seconds':t, 'frame':round(t*fps), 'path':str(scratch / f'preview-{i}.png')} for i,t in enumerate(times)]
    require(all(0 <= sample['frame'] < count for sample in samples), 'sample frame outside decoded output')
    cfg = {'width':width, 'height':height, 'origin':origin, 'project':project, 'timeline':timeline,
           'revision':revision, 'variant':args.variant, 'samples':samples,
           'witness_path':str(witness_path) if witness_path else None, 'witness_sha256':witness_sha256,
           'diagnostics_path':str(scratch / 'preview-diagnostics.json')}
    preview_diagnostics = scratch / 'preview-diagnostics.json'
    try:
        capture = json_command(['node', '--input-type=module', '-'], cwd=app,
                               env={**env, 'RENDER_PARITY_CAPTURE':json.dumps(cfg)}, input=PREVIEW.encode(), timeout=1800)
    except Exception:
        # The capture subprocess's own DOM, console and network evidence is
        # otherwise lost with the runner's temporary directory.
        if preview_diagnostics.exists():
            report['preview_diagnostics'] = json.loads(preview_diagnostics.read_text())
        raise
    require(witness is not None and capture.get('status') == 'pass' and capture.get('schema') == WITNESS_SCHEMA
            and capture.get('accepted') == witness['accepted'] and capture.get('witness_sha256') == witness_sha256
            and len(capture.get('samples', [])) == len(samples)
            and all(row.get('status') == 'pass' and row.get('frame') == sample['frame']
                    for row, sample in zip(capture['samples'], samples)), 'missing independent preview witness receipt')
    check_head()
    report['preview_media_readiness'] = capture
    report['stage'] = 'compare'
    disk_free(root)
    report['rgb_mean_bound'] = RGB_BOUND
    report['samples'] = []
    for sample in samples:
        expected = decode_frame(video_path, width, height, sample['frame'])
        actual = decode_frame(sample['path'], width, height)
        row = {'time_seconds': sample['time_seconds'], 'frame': sample['frame'],
               'rgb_mean_absolute_difference':mean_rgb_difference(expected, actual),
               'audio':audio_db(video_path, sample['time_seconds'])}
        report['samples'].append(row)
        check_frame(expected, actual)
    require(check_output(video_path, proof['video']) == report['output_sha256'], 'output changed during comparison')
    report['free_disk_after_bytes'] = disk_free(root)
    report.update(stage='complete', status='pass')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', type=Path, required=True)
    parser.add_argument('--variant', choices=('standard', 'film-shaped', 'large-shots'), required=True)
    parser.add_argument('--clips', type=int)
    parser.add_argument('--content-extent', action='store_true')
    parser.add_argument('--times', required=True)
    args = parser.parse_args(argv)
    report = {'unit': '87-02', 'variant': args.variant, 'status': 'fail', 'stage': 'preflight',
              'preview_media_readiness': {'status': 'unproven', 'reason':
                  'missing independent accepted-revision active-media and source-frame readback'},
              'non_media_visual_parity': {'status': 'unproven', 'reason':
                  'authored non-media inventory is not independent visual/effect fidelity proof'},
              'audio_level_parity': {'status': 'unproven', 'reason':
                  'decoded dBFS measures output only; missing independent authored expected-level oracle'}}
    try:
        run(args, report)
    except (Exception, KeyboardInterrupt) as exc:
        report['error'] = str(exc) or type(exc).__name__
    print(json.dumps(report, allow_nan=False, sort_keys=True))
    return 0 if report['status'] == 'pass' else 1


if __name__ == '__main__':
    raise SystemExit(main())
