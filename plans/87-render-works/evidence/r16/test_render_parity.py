"""CPU-only checks. No stack, installed renderer, browser or GPU is started."""
import base64
import copy
import hashlib
import io
import json
import os
import shutil
from fractions import Fraction
from urllib.parse import parse_qs, urlsplit
import pytest

import render_parity as parity


def test_identical_frames_pass():
    frame = bytes([5, 8, 20]) * 100
    assert parity.check_frame(frame, frame) == 0


def test_magenta_patch_fails():
    expected = bytes([5, 8, 20]) * 100
    actual = bytes([255, 0, 255]) * 10 + expected[30:]
    with pytest.raises(parity.ParityError, match='RGB mean absolute difference'):
        parity.check_frame(expected, actual)


def test_constant_navy_black_offset_fails():
    with pytest.raises(parity.ParityError, match='RGB mean absolute difference'):
        parity.check_frame(bytes([5, 8, 20]) * 100, bytes(300))


def test_truncated_output_fails(tmp_path):
    assert shutil.which('ffmpeg') and shutil.which('ffprobe'), 'ffmpeg and ffprobe required for decoded-media witness'
    output = tmp_path / 'short.mp4'
    parity.command(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
                    'color=black:s=32x32:r=10:d=1', '-c:v', 'mpeg4', str(output)])
    w, h, count, fps = parity.decoded_video(output)
    assert (w, h, count, fps) == (32, 32, 10, Fraction(10))
    assert parity.check_duration(count, fps, 1) == 1
    assert len(parity.decode_frame(output, w, h, 5)) == w*h*3
    with pytest.raises(parity.ParityError, match='decoded length'):
        parity.check_duration(count, fps, 2)


def evidence():
    digest = 'sha256:' + hashlib.sha256(b'film').hexdigest()
    ids = {'task_id': 'task', 'run_id': 'run', 'attempt_id': 'attempt', 'project_id': 'project'}
    cli = {'ok': True, 'data': {'state': 'completed', 'kernel_task_id': 'task',
                               'kernel_run_id': 'run', 'kernel_attempt_id': 'attempt'}}
    objects = [{'digest': digest, 'size': 4, 'kind': 'object', 'name': 'video'}]
    task = {**ids, 'state': 'completed', 'capability_id': 'rendering.render', 'result': {'outputs': objects}}
    events = [{'aggregate_type': 'task', 'aggregate_id': 'task', 'event_type': 'task.completed',
               'event_id': 'receipt', 'payload': {'result': task['result'], 'objects': objects}}]
    outputs = [{**ids, 'output_port': 'video', 'association_id': 'association', 'object_id': 'object',
                'digest': digest, 'size': 4}]
    return cli, task, events, outputs


def test_completion_and_registered_output(tmp_path):
    proof = parity.check_completion(*evidence(), 'project')
    assert proof['completion_event_id'] == 'receipt'
    path = tmp_path / 'output.mp4'
    path.write_bytes(b'film')
    assert parity.check_output(path, proof['video']) == hashlib.sha256(b'film').hexdigest()
    path.write_bytes(b'fake')
    with pytest.raises(parity.ParityError, match='registered output'):
        parity.check_output(path, proof['video'])


def test_missing_completion_receipt_fails():
    cli, task, _, outputs = evidence()
    with pytest.raises(parity.ParityError, match='missing unique completion receipt'):
        parity.check_completion(cli, task, [], outputs, 'project')


def test_run_events_reads_the_newest_row_across_the_runtime_cursor_digit_boundary(monkeypatch):
    """A plain Runtime cursor is a legacy string key.

    Its next request filters `id > key AND CAST(id AS TEXT) > key`, so a row
    whose id has more digits than the key sorts below it and is skipped. The
    terminal receipt is the newest row of its run, so paging that cursor loses
    exactly the event the driver judges: against a run of ids 1..132 it
    answered 99 rows and no task.completed. Page the numeric keyset instead.
    """
    rows = [{'sequence': sequence, 'event_id': str(sequence), 'aggregate_type': 'task',
             'aggregate_id': 'task', 'payload': {},
             'event_type': 'task.completed' if sequence == 132 else 'task.progress'}
            for sequence in range(1, 133)]
    scope = 'events:run'

    def encode(key, numeric):
        value = {'v': 1, 's': scope, 'k': [str(key)]}
        if numeric:
            value['numeric'] = True
        return base64.urlsafe_b64encode(
            json.dumps(value, separators=(',', ':'), sort_keys=True).encode()).decode().rstrip('=')

    def runtime_events_page(origin, path):
        assert origin == 'http://127.0.0.1:2400' and path.startswith('/v1/runs/run/events')
        query = parse_qs(urlsplit(path).query)
        limit, cursor = int(query.get('limit', ['50'])[0]), query.get('cursor', [''])[0]
        after, numeric = 0, False
        if cursor:
            decoded = json.loads(base64.urlsafe_b64decode(cursor + '=' * (-len(cursor) % 4)))
            assert decoded['s'] == scope
            after, numeric = int(decoded['k'][0]), decoded.get('numeric') is True
        selected = [row for row in rows if row['sequence'] > after
                    and (numeric or str(row['sequence']) > str(after))]
        page = selected[:limit]
        has_more = len(selected) > limit
        return {'items': page,
                'next_cursor': encode(page[-1]['sequence'], numeric) if (has_more or (numeric and page))
                else (cursor if numeric else None)}

    monkeypatch.setattr(parity, 'api', runtime_events_page)
    legacy = parity.pages('http://127.0.0.1:2400', '/v1/runs/run/events')
    assert [row['sequence'] for row in legacy] == list(range(1, 100))
    observed = parity.run_events('http://127.0.0.1:2400', 'run')
    assert [row['sequence'] for row in observed] == list(range(1, 133))
    assert observed[-1]['event_type'] == 'task.completed'


def test_swapped_attempt_fails():
    cli, task, events, outputs = evidence()
    outputs[0]['attempt_id'] = 'other'
    with pytest.raises(parity.ParityError, match='attempt_id mismatch'):
        parity.check_completion(cli, task, events, outputs, 'project')


def test_manifest_must_supply_independent_content_extent():
    assert parity.manifest_extent({'measurements': {'content_extent_seconds': 195.967}}) == 195.967
    with pytest.raises(parity.ParityError, match='content_extent_seconds'):
        parity.manifest_extent({'measurement': {'duration_seconds': 196}})


def test_tuple_mismatch_fails():
    agent, runtime, app = 'a'*40, 'b'*40, 'c'*40
    manifest = {'agent': {'sha': agent}, 'runtime': {'sha': runtime}}
    lock = {'source_commit': runtime}
    assert parity.check_tuple(app, manifest, lock, manifest, manifest) == {
        'app': app, 'agent': agent, 'runtime': runtime}
    with pytest.raises(parity.ParityError, match='runtime tuple mismatch'):
        parity.check_tuple(app, manifest, lock, manifest, {'agent': {'sha': agent}, 'runtime': {'sha': 'd'*40}})


def test_attempt_deadline_and_rss_are_required():
    assert parity.check_timing(10, 11, 42)['peak_rss_bytes'] == 42
    with pytest.raises(parity.ParityError, match='attempt deadline'):
        parity.check_timing(12, 11, 42)
    with pytest.raises(parity.ParityError, match='peak RSS'):
        parity.check_timing(10, 11, 0)


def test_audio_window_is_decoded(tmp_path):
    assert shutil.which('ffmpeg') and shutil.which('ffprobe'), 'ffmpeg and ffprobe required for decoded audio witness'
    path = tmp_path / 'tone.wav'
    parity.command(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
                    'sine=frequency=440:sample_rate=48000:duration=1', str(path)])
    result = parity.audio_db(path, 0)
    assert result['samples'] == 48000 and -22 < result['rms_dbfs'] < -20 and not result['silence']
    with pytest.raises(parity.ParityError, match='truncated'):
        parity.audio_db(path, 0.5)


def test_cli_fails_closed_without_live_stack(monkeypatch, capsys):
    monkeypatch.delenv('SAVE_LOOP_ROOT', raising=False)
    assert parity.main(['--app', '.', '--variant', 'film-shaped', '--times', '1']) == 1
    assert '"status": "fail"' in capsys.readouterr().out


def test_standard_missing_extent_refuses_before_render(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(parity, 'owned_stack', lambda args: (tmp_path, tmp_path, 'http://127.0.0.1:2400', {}, tmp_path / 'astrid', {}))
    monkeypatch.setattr(parity, 'disk_free', lambda path: parity.DISK_FLOOR)

    def build(args, *, cwd, env, **kwargs):
        assert args[1] == 'scripts/save-loop/build-fixture.mjs'
        scratch = parity.Path(env['SAVE_LOOP_SCRATCH'])
        (scratch / 'manifest-one.json').write_text(json.dumps({'variant': 'standard', 'measurement': {'duration_seconds': 196}}))
        return b''

    monkeypatch.setattr(parity, 'command', build)
    monkeypatch.setattr(parity, 'run_render', lambda *args: pytest.fail('render called without independent extent'))
    assert parity.main(['--app', '.', '--variant', 'standard', '--times', '1']) == 1
    report = json.loads(capsys.readouterr().out)
    assert report['stage'] == 'fixture' and report['status'] == 'fail' and 'content_extent_seconds' in report['error']


def test_missing_or_changed_completion_payload_refuses():
    cli, task, events, outputs = evidence()
    events[0]['payload'] = {'result': task['result'], 'objects': []}
    with pytest.raises(parity.ParityError, match='does not bind registered video'):
        parity.check_completion(cli, task, events, outputs, 'project')


@pytest.mark.parametrize('media_kind', ['canvas', 'video', 'absent'])
def test_stale_ready_preview_cannot_pass(tmp_path, monkeypatch, capsys, media_kind):
    # Execute the real embedded Node capture, including its original readiness
    # predicates. The fake browser advances PlayerRef but never the source
    # frame; its stale screenshot would match the fake decoded output exactly.
    assert shutil.which('node'), 'Node required for embedded capture regression'
    browser = tmp_path / 'stale-browser.mjs'
    browser.write_text(r'''
import {writeFileSync} from 'node:fs';
const cfg = JSON.parse(process.env.RENDER_PARITY_CAPTURE);
const kind = process.env.STALE_MEDIA_KIND;
let requested = 0, waits = 0;
const source = {frame: 0, readyState: 4, seeking: false, currentTime: 0};
const ref = {pause() {}, seekTo(frame) {requested=frame;}, setVolume() {},
  getCurrentFrame:()=>requested, isPlaying:()=>false, getScale:()=>1,
  getContainerNode:()=>({dataset:{}})};
const label = {'__reactFiber$test':{memoizedState:{memoizedState:{current:ref}}}};
const node = {getBoundingClientRect:()=>({width:cfg.width,height:cfg.height}),
  querySelectorAll:selector=>selector===kind ? [source] : []};
globalThis.window = globalThis;
globalThis.devicePixelRatio = 1;
globalThis.CSS = {escape:value=>value};
globalThis.requestAnimationFrame = fn=>setImmediate(fn);
globalThis.document = {fonts:{ready:Promise.resolve()}, getElementById:()=>true,
  querySelector:selector=>selector==='[data-testid="preview-revision-label"]' ? label :
    selector.startsWith('[data-preview-revision=') ? label :
    selector==='[data-testid="video-editor-preview-surface"]' ? node : null};
const page = {goto:async()=>{}, getByTestId:()=>({waitFor:async()=>{}}),
  locator:()=>({screenshot:async({path})=>writeFileSync(path, Buffer.from([5,8,20]))}),
  evaluate:async(fn,arg)=>fn(arg), on:()=>{}, waitForFunction:async(fn,arg)=>{
    if (!await fn(arg)) throw Error('old readiness predicate did not pass');
    waits++;
  }};
export const chromium = {launch:async()=>({newPage:async()=>page, close:async()=>{
  writeFileSync(process.env.STALE_OBSERVATION, JSON.stringify({requested, source:source.frame, waits}));
}})};
''')
    observation = tmp_path / 'observation.json'
    env = {**os.environ, 'SAVE_LOOP_PLAYWRIGHT': browser.as_uri(),
           'STALE_MEDIA_KIND': media_kind, 'STALE_OBSERVATION': str(observation)}
    monkeypatch.setattr(parity, 'owned_stack', lambda args: (
        tmp_path, tmp_path, 'http://127.0.0.1:2400', env, tmp_path / 'astrid', {}))
    monkeypatch.setattr(parity, 'disk_free', lambda path: parity.DISK_FLOOR)
    original_command = parity.command

    def command(args, *, cwd, env, **kwargs):
        if args[1] == 'scripts/save-loop/build-fixture.mjs':
            (parity.Path(env['SAVE_LOOP_SCRATCH']) / 'manifest-one.json').write_text(json.dumps({
                'variant': 'film-shaped', 'project_id': 'project', 'timeline_id': 'timeline',
                'accepted_head': {'revision_id': 'revision'}, 'measurements': {'content_extent_seconds': 3}}))
            return b''
        return original_command(args, cwd=cwd, env=env, **kwargs)

    monkeypatch.setattr(parity, 'command', command)
    cli, task, events, outputs = evidence()
    monkeypatch.setattr(parity, 'api', lambda *args: task)
    monkeypatch.setattr(parity, 'pages', lambda origin, route: (
        events if route.endswith('/events') else outputs if route.endswith('/managed-outputs') else
        [{'timeline_id': 'timeline', 'head_revision_id': 'revision'}]))
    monkeypatch.setattr(parity, 'log_positions', lambda root: {})
    monkeypatch.setattr(parity, 'attempt_deadline', lambda *args: 10)

    def render(args, root, env, scratch, report):
        report.update(render_wall_seconds=1, peak_sampled_rss_bytes=42)
        return cli

    monkeypatch.setattr(parity, 'run_render', render)
    monkeypatch.setattr(parity, 'build_opener', lambda *args: type('Opener', (), {
        'open': lambda *args, **kwargs: io.BytesIO(b'film')})())
    monkeypatch.setattr(parity, 'decoded_video', lambda path: (1, 1, 90, Fraction(30)))
    monkeypatch.setattr(parity, 'decode_frame', lambda *args: bytes([5, 8, 20]))
    monkeypatch.setattr(parity, 'audio_db', lambda *args: {'rms_dbfs': -21})
    code = parity.main(['--app', '.', '--variant', 'film-shaped', '--times', '1'])
    report = json.loads(capsys.readouterr().out)
    assert json.loads(observation.read_text()) == {'requested': 30, 'source': 0, 'waits': 3}
    assert code == 1 and report['status'] == 'fail' and report['stage'] == 'preview'
    assert 'missing independent source-frame witness' in report['error']
    assert f'observed canvases={int(media_kind == "canvas")}, native videos={int(media_kind == "video")}' in report['error']
    assert 'samples' not in report
    assert not list(tmp_path.glob('render-parity-*/preview-*.png'))
    assert report['preview_media_readiness']['status'] == 'unproven'
    assert report['audio_level_parity']['status'] == 'unproven'
    assert 'independent authored' in report['audio_level_parity']['reason']


@pytest.fixture(scope='module')
def app_witness(tmp_path_factory):
    """Use the merged producer, with actual FFmpeg-verified source pixels.

    The browser adapter below exercises the driver's real capture and the App's
    three real witness exports. It does not claim installed/browser/live proof.
    """
    app = parity.Path(os.environ.get('RENDER_PARITY_TEST_APP', '')).resolve()
    assert os.environ.get('RENDER_PARITY_TEST_APP'), (
        'RENDER_PARITY_TEST_APP must name the clean App witness checkout at '
        '6a17ab1de42656db86e721df935763a4f132bfc3')
    assert parity.command(['git', 'rev-parse', 'HEAD'], cwd=app).decode().strip() == (
        '6a17ab1de42656db86e721df935763a4f132bfc3')
    assert not parity.command(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=app).strip()
    assert shutil.which('node') and shutil.which('ffmpeg') and shutil.which('ffprobe')
    directory = tmp_path_factory.mktemp('verified-app-witness')
    setup = r'''
import {spawnSync} from 'node:child_process';
import path from 'node:path';
import {createFixtureWitness, fixtureMarkerFilter, verifyFixtureSource}
  from './scripts/save-loop/build-fixture.mjs';
const dir = process.env.P87_SOURCE_DIR;
function run(args) {
  const result = spawnSync('ffmpeg', ['-v', 'error', ...args], {maxBuffer: 8 * 1024 ** 2});
  if (result.status !== 0 || result.error || result.stderr.length) throw Error(String(result.stderr || result.error));
  return result.stdout;
}
function source(name, marker_id, kind, fps=30) {
  const file = path.join(dir, name), frame_count = kind === 'image' ? 1 : fps * 3;
  run(['-f', 'lavfi', '-i', 'testsrc2=s=640x96:r=' + fps + ':d=3',
    '-vf', fixtureMarkerFilter({markerId:marker_id, framesPerAsset:frame_count, image:kind==='image'}),
    '-frames:v', String(frame_count),
    ...(kind === 'image' ? [] : ['-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p']),
    '-threads', '1', '-y', file]);
  return {...verifyFixtureSource(file, {kind, marker_id, width:640, height:96, fps, frame_count}), file};
}
const sources = [source('video.mp4', 100001, 'video'), source('image.png', 100002, 'image'),
  source('other.mp4', 100003, 'video'), source('child.mp4', 100004, 'video', 15)];
const audio = {kind:'audio', object_id:'sha256:' + 'a'.repeat(64)};
const accepted = {project_id:'project', timeline_id:'timeline', revision_id:'revision',
  publication_id:'publication', content_digest:'sha256:' + 'd'.repeat(64)};
const assets = Object.fromEntries([...sources, audio].map((s, i)=>['asset-' + i, {media_id:s.object_id, type:s.kind}]));
const tracks = [{id:'V', kind:'visual'}, {id:'A', kind:'audio'}];
const document = {project_id:'project', timeline_id:'timeline',
  parent_revision:{revision_id:accepted.revision_id, content_digest:accepted.content_digest, payload:{
    config:{output:{fps:30}}, tracks, registry:{assets},
    clips:[
      {id:'moved', asset:'asset-0', track:'V', at:1/30, from:0.2, hold:1},
      {id:'image', asset:'asset-1', track:'V', at:3, hold:0.5},
      {id:'other', asset:'asset-2', track:'V', at:4, from:0, hold:1},
      {id:'audio', asset:'asset-4', track:'A', at:6, from:0, hold:1}],
    occurrences:[{occurrence_id:'placed', shot_id:'shot', shot_revision_id:'shot-r1',
      placement:{start_ms:10000}, duration_ms:4000, source_offset:0, speed:1}]}},
  shot_revisions:[{shot_id:'shot', revision_id:'shot-r1', content_digest:'shot-digest',
    internal_timeline_revision_id:'child-r1'}],
  internal_timeline_revisions:[{revision_id:'child-r1', content_digest:'child-digest',
    payload:{tracks, registry:{assets}, clips:[
      {id:'child', asset:'asset-3', track:'V', at:1, from:0.4, hold:2}]}}]};
const witness = createFixtureWitness(document, accepted, [...sources.map(({file,...s})=>s), audio]);
function pixels(index, frame) {
  const bytes = run(['-i', sources[index].file, '-vf',
    'select=eq(n\\,' + frame + '),crop=600:24:0:0,scale=50:1:flags=neighbor',
    '-frames:v', '1', '-pix_fmt', 'rgba', '-f', 'rawvideo', 'pipe:1']);
  if (bytes.length !== 200) throw Error('missing independent source pixels');
  return Array.from(bytes);
}
process.stdout.write(JSON.stringify({witness, pixels:{current:pixels(0,18), stale:pixels(0,0),
  wrong_frame:pixels(0,19), wrong_object:pixels(2,18), image:pixels(1,0), child:pixels(3,9)}}));
'''
    value = parity.json_command(['node', '--input-type=module', '-'], cwd=app,
                                env={**os.environ, 'P87_SOURCE_DIR': str(directory)},
                                input=setup.encode(), timeout=60)
    assert value['witness']['content_extent_seconds'] == 13
    assert [s.get('verified_frames') for s in value['witness']['sources']] == [90, 1, 90, 45, None]
    return app, value


@pytest.fixture
def joined_driver(tmp_path, monkeypatch, capsys, app_witness):
    app, source = app_witness
    browser = tmp_path / 'witness-browser.mjs'
    browser.write_text(r'''
import {writeFileSync} from 'node:fs';
const cfg = JSON.parse(process.env.RENDER_PARITY_CAPTURE);
const state = JSON.parse(process.env.P87_BROWSER_STATE);
let requested = 0, waits = 0, screenshots = 0, readbacks = 0;
const media = state.media.map(row=>({tagName:row.kind.toUpperCase(), width:640, height:96,
  videoWidth:640, videoHeight:96, naturalWidth:640, naturalHeight:96,
  complete:true, readyState:4, seeking:false, marker:row.marker}));
const ref = {pause(){}, seekTo(frame){requested=frame;}, setVolume(){},
  getCurrentFrame:()=>requested, isPlaying:()=>false, getScale:()=>1,
  getContainerNode:()=>({dataset:{}})};
const label = {'__reactFiber$test':{memoizedState:{memoizedState:{current:ref}}}};
const node = {getBoundingClientRect:()=>({width:cfg.width,height:cfg.height}),
  closest:()=>({getAttribute:()=>state.revision || cfg.revision}),
  querySelectorAll:selector=>media.filter(row=>selector.split(',').includes(row.tagName.toLowerCase()))};
globalThis.window = globalThis;
globalThis.devicePixelRatio = 1;
globalThis.CSS = {escape:value=>value};
globalThis.requestAnimationFrame = fn=>setImmediate(fn);
globalThis.document = {fonts:{ready:Promise.resolve()}, getElementById:()=>true,
  querySelector:selector=>selector==='[data-testid="preview-revision-label"]' ? label :
    selector.startsWith('[data-preview-revision=') ? label :
    selector==='[data-testid="video-editor-preview-surface"]' ? node : null,
  querySelectorAll:selector=>selector.endsWith('.__remotion-player') ? [node] : [],
  createElement:tag=>{
    if(tag!=='canvas') throw Error('unexpected element');
    let drawn;
    return {getContext:()=>({drawImage:source=>{drawn=source;},
      getImageData:()=>{readbacks++; return {data:drawn.marker};}})};
  }};
const page = {goto:async url=>{globalThis.location={href:url};},
  getByTestId:()=>({waitFor:async()=>{}}),
  locator:()=>({screenshot:async({path})=>{
    screenshots++; writeFileSync(path, Buffer.from([5,8,20]));
    if (state.after) media[0].marker=state.after;
  }}),
  evaluate:async(fn,arg)=>fn(arg), on:()=>{}, waitForFunction:async(fn,arg)=>{
    if(!await fn(arg)) throw Error('existing readiness predicate did not pass');
    waits++;
  }};
export const chromium = {launch:async()=>({newPage:async()=>page, close:async()=>{
  writeFileSync(process.env.P87_OBSERVATION, JSON.stringify({requested, waits, screenshots, readbacks}));
}})};
''')
    original_command = parity.command
    cli, task, events, outputs = evidence()
    observations = tmp_path / 'observation.json'
    state = {'media': []}
    calls = {'render': 0}
    manifest = {'variant': 'standard', 'project_id': 'project', 'timeline_id': 'timeline',
                'measurement': {'content_extent_seconds': 13,
                                'actual_head': copy.deepcopy(source['witness']['accepted']),
                                'runtime_object_ids': [s['object_id'] for s in source['witness']['sources']],
                                'source_frame_witness': copy.deepcopy(source['witness'])}}
    head = {'timeline_id': 'timeline', 'head_revision_id': 'revision', 'head_publication_id': 'publication'}
    revision = {'revision_id': 'revision', 'content_digest': 'sha256:' + 'd'*64}
    env = {**os.environ, 'SAVE_LOOP_PLAYWRIGHT': browser.as_uri(), 'P87_OBSERVATION': str(observations)}
    monkeypatch.setattr(parity, 'owned_stack', lambda args: (
        tmp_path, app, 'http://127.0.0.1:2400', {**env, 'P87_BROWSER_STATE': json.dumps(state)},
        tmp_path / 'astrid', {'app': '6a17ab1de42656db86e721df935763a4f132bfc3'}))
    monkeypatch.setattr(parity, 'disk_free', lambda path: parity.DISK_FLOOR)

    def command(args, *, cwd, env, **kwargs):
        if args[1] == 'scripts/save-loop/build-fixture.mjs':
            (parity.Path(env['SAVE_LOOP_SCRATCH']) / 'manifest-one.json').write_text(json.dumps(manifest))
            return b''
        return original_command(args, cwd=cwd, env=env, **kwargs)

    monkeypatch.setattr(parity, 'command', command)
    monkeypatch.setattr(parity, 'api', lambda origin, route: revision if '/composition-revisions/' in route else task)
    monkeypatch.setattr(parity, 'pages', lambda origin, route: (
        events if route.endswith('/events') else outputs if route.endswith('/managed-outputs') else [head]))
    monkeypatch.setattr(parity, 'log_positions', lambda root: {})
    monkeypatch.setattr(parity, 'attempt_deadline', lambda *args: 10)

    def render(args, root, env, scratch, report):
        calls['render'] += 1
        report.update(render_wall_seconds=1, peak_sampled_rss_bytes=42)
        return cli

    monkeypatch.setattr(parity, 'run_render', render)
    monkeypatch.setattr(parity, 'build_opener', lambda *args: type('Opener', (), {
        'open': lambda *args, **kwargs: io.BytesIO(b'film')})())
    monkeypatch.setattr(parity, 'decoded_video', lambda path: (640, 96, 390, Fraction(30)))
    monkeypatch.setattr(parity, 'decode_frame', lambda *args: bytes([5, 8, 20]) * (640 * 96))
    monkeypatch.setattr(parity, 'audio_db', lambda *args: {'rms_dbfs': -21})

    def run(frame=13, pixels='current', kind='canvas', variant='standard', extra=False, after=False, media=None):
        manifest['variant'] = variant
        state['media'] = [] if pixels is None else [{'kind': kind, 'marker': source['pixels'][pixels]}]
        if media is not None:
            state['media'] = copy.deepcopy(media)
        if extra:
            state['media'].append({'kind': 'canvas', 'marker': source['pixels']['current']})
        if after:
            state['after'] = source['pixels']['stale']
        code = parity.main(['--app', str(app), '--variant', variant, '--times', str(frame/30)])
        report = json.loads(capsys.readouterr().out)
        observed = json.loads(observations.read_text()) if observations.exists() else None
        return code, report, observed

    return run, manifest, head, revision, state, calls


@pytest.mark.parametrize('frame,pixels,kind,variant,empty,source_frame', [
    (13, 'current', 'canvas', 'standard', False, 18),
    (13, 'current', 'video', 'standard', False, 18),
    (95, 'image', 'img', 'standard', False, 0),
    (60, None, 'canvas', 'standard', True, None),
    (190, None, 'canvas', 'standard', True, None),
    (336, 'child', 'canvas', 'large-shots', False, 9),
])
def test_verified_app_witness_joins_driver(joined_driver, frame, pixels, kind, variant, empty, source_frame):
    run, _, _, _, _, _ = joined_driver
    code, report, observed = run(frame, pixels, kind, variant)
    assert code == 0 and report['status'] == 'pass', report
    proof = report['preview_media_readiness']
    assert proof['status'] == 'pass' and proof['schema'] == 'p87-object32-frame16-v1'
    assert proof['accepted']['publication_id'] == 'publication'
    sample = proof['samples'][0]
    assert sample['frame'] == frame and sample['expected_empty_visual'] is empty
    assert sample['expected_empty'] is (frame == 60)
    assert observed == {'requested': frame, 'waits': 3, 'screenshots': 1, 'readbacks': 0 if empty else 2}
    if source_frame is not None:
        assert sample['active_media'][0]['source_frame'] == source_frame
        assert sample['active_media'][0]['object_id'].startswith('sha256:')
        assert sample['before']['media'] == sample['after']['media']
    if variant == 'large-shots':
        assert sample['active_media'][0]['occurrence_id'] == 'placed'
        assert sample['active_media'][0]['source_pts_seconds'] == 0.6
    assert report['samples'][0]['rgb_mean_absolute_difference'] == 0
    assert report['audio_level_parity']['status'] == 'unproven'
    assert 'independent authored' in report['audio_level_parity']['reason']


@pytest.mark.parametrize('frame,pixels,kind,extra,after,error', [
    (13, 'stale', 'canvas', False, False, 'object-bound source frame'),
    (13, 'stale', 'video', False, False, 'object-bound source frame'),
    (13, 'wrong_frame', 'canvas', False, False, 'object-bound source frame'),
    (13, 'wrong_object', 'canvas', False, False, 'object-bound source frame'),
    (13, None, 'canvas', False, False, 'missing or unexpected preview media'),
    (13, 'current', 'canvas', True, False, 'missing or unexpected preview media'),
    (60, 'stale', 'canvas', False, False, 'missing or unexpected preview media'),
    (13, 'current', 'canvas', False, True, 'object-bound source frame'),
])
def test_join_refuses_invalid_preview_evidence(joined_driver, frame, pixels, kind, extra, after, error):
    run, _, _, _, _, _ = joined_driver
    code, report, observed = run(frame, pixels, kind, extra=extra, after=after)
    assert code == 1 and report['status'] == 'fail' and report['stage'] == 'preview'
    assert error in report['error']
    assert observed['waits'] == 3 and observed['screenshots'] == int(after)
    assert 'samples' not in report
    assert report['preview_media_readiness']['status'] == 'unproven'
    assert report['audio_level_parity']['status'] == 'unproven'


@pytest.mark.parametrize('field', ['project_id', 'timeline_id', 'revision_id', 'publication_id', 'content_digest'])
def test_join_refuses_witness_from_different_accepted_head(joined_driver, field):
    run, manifest, _, _, _, calls = joined_driver
    manifest['measurement']['source_frame_witness']['accepted'][field] = 'other'
    code, report, observed = run()
    assert code == 1 and report['stage'] == 'fixture'
    assert 'witness accepted ' + field in report['error']
    assert calls['render'] == 0 and observed is None


@pytest.mark.parametrize('changed', ['publication', 'digest'])
def test_join_rechecks_witness_against_runtime_head(joined_driver, changed):
    run, _, head, revision, _, calls = joined_driver
    if changed == 'publication':
        head['head_publication_id'] = 'different-publication'
    else:
        revision['content_digest'] = 'sha256:' + 'e'*64
    code, report, observed = run()
    assert code == 1 and report['stage'] == 'fixture'
    assert 'accepted witness' in report['error']
    assert calls['render'] == 0 and observed is None


def test_join_requires_decoded_clock_to_match_independent_witness(joined_driver, monkeypatch):
    run, _, _, _, _, _ = joined_driver
    monkeypatch.setattr(parity, 'decoded_video', lambda path: (640, 96, 325, Fraction(25)))
    code, report, observed = run()
    assert code == 1 and report['stage'] == 'decode'
    assert 'frame clock differs from fixture witness' in report['error']
    assert observed is None


@pytest.mark.parametrize('missing', ['schema', 'extent', 'verified_frames', 'clips', 'object_inventory', 'witness'])
def test_join_requires_complete_independent_inventory(joined_driver, missing):
    run, manifest, _, _, _, calls = joined_driver
    measurement = manifest['measurement']
    witness = measurement['source_frame_witness']
    if missing == 'schema':
        witness['schema'] = 'unverified'
    elif missing == 'extent':
        witness['content_extent_seconds'] = 999
    elif missing == 'verified_frames':
        witness['sources'][0]['verified_frames'] = 0
    elif missing == 'clips':
        witness['clips'] = []
    elif missing == 'object_inventory':
        measurement['runtime_object_ids'].pop()
    else:
        measurement['source_frame_witness'] = None
    code, report, observed = run()
    assert code == 1 and report['stage'] == 'fixture'
    assert calls['render'] == 0 and observed is None
    assert report['preview_media_readiness']['status'] == 'unproven'


def test_join_refuses_stale_preview_revision(joined_driver):
    run, _, _, _, state, _ = joined_driver
    state['revision'] = 'old-revision'
    code, report, observed = run()
    assert code == 1 and report['stage'] == 'preview'
    assert 'accepted sample revision/frame' in report['error']
    assert observed['waits'] == 3 and observed['screenshots'] == 0


@pytest.fixture(scope='module')
def film_witness(tmp_path_factory, app_witness):
    """Use the real film producer with controlled canonical Runtime responses.

    FFmpeg generates and independently decodes the source markers. Neither the
    canonical response nor the browser adapter claims an installed/live render.
    """
    app, _ = app_witness
    directory = tmp_path_factory.mktemp('verified-film-witness')
    setup = r'''
import {spawnSync} from 'node:child_process';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import path from 'node:path';
import {attachFilmFixtureWitness, filmWitnessMedia, verifyFixtureSource, sampleFixtureWitness}
  from './scripts/save-loop/build-fixture.mjs';
import {filmFixtureShape, checkFilmMediaSizes} from './scripts/save-loop/film-shape.mjs';
import {prepareFilmImport, planFilmImport, revisionDigest} from './scripts/save-loop/film-import.mjs';
const dir = process.env.P87_SOURCE_DIR;
function run(args) {
  const result = spawnSync('ffmpeg', ['-v', 'error', ...args], {maxBuffer: 8 * 1024 ** 2});
  if (result.status !== 0 || result.error || result.stderr.length) throw Error(String(result.stderr || result.error));
  return result.stdout;
}
const shape = filmFixtureShape(23);
const media = {image:[0,1].map(n=>path.join(dir, 'image-' + n + '.png')),
  video:[0,1].map(n=>path.join(dir, 'video-' + n + '.mp4')), audio:[path.join(dir, 'audio.wav')]};
const recipe = filmWitnessMedia({media, shape, mediaSize:{width:640,height:96}, markerBase:400230});
for (const command of recipe.commands) run(command);
checkFilmMediaSizes(Object.values(media).flat());
const pool = recipe.recipes.map(({file,...descriptor})=>({...verifyFixtureSource(file, descriptor),file}));
pool.push({kind:'audio', object_id:'sha256:' + createHash('sha256').update(readFileSync(media.audio[0])).digest('hex'),
  file:media.audio[0], duration_seconds:recipe.audioDuration});
const pins = pool.map((s,i)=>({asset:'film-asset-' + i, generation_id:'film-generation-' + i,
  variant_id:'film-variant-' + i, object_id:s.object_id,
  metadata:s.kind==='audio' ? {duration_seconds:s.duration_seconds} : {width:s.width,height:s.height,
    ...(s.kind==='video' ? {duration_seconds:s.frame_count/s.fps} : {})}}));
const collection = {id:'am-type',source:'collection',collection:'fixture-collection',version:'1'};
const projectElement = {id:'fixture-project-element',source:'project',document_id:'fixture-pack',version:1};
const prepared = prepareFilmImport({projectId:'project',timelineId:'timeline',shape,
  selections:pins.slice(2,4),mediaSize:{width:640,height:96},collectionElement:collection,
  legacyWord:{documentId:'film-transcript',text:'w0001',at:0.1,
    content:{schema:'media.transcript/v1',media_id:pins[4].object_id,source_id:'film-line'}},
  narration:{selection:pins[4],image:pins[0],overlayImage:pins[1],
    words:[{text:'w0001',at:0.1},{text:'w0002',at:1.1},{text:'repeat',at:0.01},{text:'repeat',at:0.05}],
    splitAt:{gapStart:0.2,gapEnd:0.7},end:1.2}});
const pub = prepared.publication, parent = pub.parent_composition;
// Match the accepted anchor/pack changes, not their pre-import positions.
parent.clips.find(row=>row.id==='element-built-in').at = 4.3;
Object.assign(parent.clips.find(row=>row.id==='element-project-pack'),
  {clipType:projectElement.id,elementRef:projectElement});
const document = {project_id:'project',timeline_id:'timeline',
  parent_revision:{revision_id:'film-accepted-r1',content_digest:revisionDigest(parent),payload:parent},
  shot_revisions:pub.shot_revisions,internal_timeline_revisions:pub.internal_timeline_revisions,
  dependency_manifest:pub.dependency_manifest};
const head = {revision_id:document.parent_revision.revision_id,publication_id:'film-accepted-publication',
  content_digest:document.parent_revision.content_digest};
const measurement = {project_id:'project',timeline_id:'timeline',accepted_head:head,
  _canonical_document:document,render_verified:false,
  measurements:{...planFilmImport(prepared),duration_seconds:planFilmImport(prepared).occurrence_extent_seconds},
  media:pool.map((s,i)=>({kind:s.kind,selection:pins[i],receipt_id:'film-import-' + i})),
  packs:{collection:{element:collection},project:{element:projectElement}}};
const verified = structuredClone({project_id:'project',timeline_id:'timeline',head,canonical_document:document});
const descriptors = pool.map(({file,duration_seconds,...s})=>s);
const manifest = {variant:'film-shaped',...attachFilmFixtureWitness(measurement,verified,descriptors)};
function pixels(index, frame) {
  const bytes = run(['-i',pool[index].file,'-vf',
    'select=eq(n\\,' + frame + '),crop=600:24:0:0,scale=50:1:flags=neighbor',
    '-frames:v','1','-pix_fmt','rgba','-f','rawvideo','pipe:1']);
  if (bytes.length !== 200) throw Error('missing independent film source pixels');
  return Array.from(bytes);
}
const frames = [18,128,129,130,148,180,188,189,389,390,420,449,450,479,480,510,539,540];
process.stdout.write(JSON.stringify({manifest,pixels:{video0:pixels(2,9),video1:pixels(3,9),
  stale:pixels(2,0),wrong_frame:pixels(2,10),image0:pixels(0,0),image1:pixels(1,0)},
  samples:frames.map(frame=>sampleFixtureWitness(manifest.measurements.source_frame_witness,frame))}));
'''
    value = parity.json_command(['node', '--input-type=module', '-'], cwd=app,
                                env={**os.environ, 'P87_SOURCE_DIR': str(directory)},
                                input=setup.encode(), timeout=120)
    manifest = value['manifest']
    witness = manifest['measurements']['source_frame_witness']
    assert 'measurement' not in manifest and manifest['render_verified'] is False
    assert manifest['measurements']['content_extent_seconds'] == 18
    assert manifest['measurements']['occurrence_extent_seconds'] == 195.967
    assert len(witness['clips']) == 20 and len(witness['non_media_clips']) == 3
    assert [s.get('verified_frames') for s in witness['sources']] == [1, 1, 2880, 2880, None]
    return value


@pytest.fixture
def joined_film_driver(joined_driver, film_witness, monkeypatch):
    base_run, manifest, head, revision, state, calls = joined_driver
    manifest.clear()
    manifest.update(copy.deepcopy(film_witness['manifest']))
    accepted = manifest['accepted_head']
    head.update(head_revision_id=accepted['revision_id'], head_publication_id=accepted['publication_id'])
    revision.update(revision_id=accepted['revision_id'], content_digest=accepted['content_digest'])
    monkeypatch.setattr(parity, 'decoded_video', lambda path: (640, 96, 540, Fraction(30)))

    def run(frame=18, pixels=('video0', 'video1'), kind='canvas'):
        media = [{'kind': kind, 'marker': film_witness['pixels'][key]} for key in pixels]
        return base_run(frame, pixels=None, variant='film-shaped', media=media)

    return run, manifest, head, revision, state, calls


@pytest.mark.parametrize('frame,pixels,kind,non_media,empty,empty_visual', [
    (18, ('video0', 'video1'), 'canvas', [], False, False),
    (18, ('video0', 'video1'), 'video', [], False, False),
    (130, ('image0', 'image1'), 'img', ['element-built-in'], False, False),
    (128, (), 'canvas', [], False, True),
    (180, (), 'canvas', ['element-built-in'], False, False),
    (420, (), 'canvas', ['element-collection-pack'], False, False),
    (510, (), 'canvas', ['element-project-pack'], False, False),
    (189, (), 'canvas', [], True, True),
    (450, (), 'canvas', [], True, True),
])
def test_film_witness_joins_authored_media_and_non_media(
        joined_film_driver, frame, pixels, kind, non_media, empty, empty_visual):
    run, manifest, _, _, _, _ = joined_film_driver
    code, report, observed = run(frame, pixels, kind)
    assert code == 0 and report['status'] == 'pass', report
    assert report['content_extent_seconds'] == 18 and report['decoded_length_seconds'] == 18
    proof = report['preview_media_readiness']
    assert proof['status'] == 'pass'
    assert proof['accepted'] == {'project_id': 'project', 'timeline_id': 'timeline', **manifest['accepted_head']}
    sample = proof['samples'][0]
    assert sample['expected_empty'] is empty and sample['expected_empty_visual'] is empty_visual
    assert [row['clip_id'] for row in sample['active_non_media']] == non_media
    assert sample['verified_visual_media'] == len(pixels)
    assert observed == {'requested': frame, 'waits': 3, 'screenshots': 1, 'readbacks': 2 * len(pixels)}
    assert sample['before']['media'] == sample['after']['media']
    if frame == 18:
        assert [row['source_frame'] for row in sample['active_media']] == [9, 9]
        assert [row['source_pts_seconds'] for row in sample['active_media']] == [0.6, 0.6]
        assert {row['occurrence_id'] for row in sample['active_media']} == {'timeline-occ-0'}
        assert len({row['object_id'] for row in sample['active_media']}) == 2
    if frame == 128:
        assert [row['kind'] for row in sample['active_media']] == ['audio']
    if frame in (180, 420, 510) or empty:
        assert sample['active_media'] == []
    assert report['samples'][0]['rgb_mean_absolute_difference'] == 0
    assert sample['non_media_visual_parity'].startswith('unproven:')
    assert report['non_media_visual_parity']['status'] == 'unproven'
    assert 'visual/effect fidelity' in report['non_media_visual_parity']['reason']
    assert report['audio_level_parity']['status'] == 'unproven'
    assert 'independent authored' in report['audio_level_parity']['reason']


def test_film_contract_uses_authored_half_open_boundaries(film_witness):
    samples = {row['frame']: row for row in film_witness['samples']}
    controls = [
        (128, [], False, True),
        (129, ['element-built-in'], False, False),
        (188, ['element-built-in'], False, False),
        (189, [], True, True),
        (389, [], True, True),
        (390, ['element-collection-pack'], False, False),
        (449, ['element-collection-pack'], False, False),
        (450, [], True, True),
        (479, [], True, True),
        (480, ['element-project-pack'], False, False),
        (539, ['element-project-pack'], False, False),
        (540, [], True, True),
    ]
    witness = film_witness['manifest']['measurements']['source_frame_witness']
    assert [row['frame'] for row in witness['expected_empty_samples']] == [189, 450, 540]
    for frame, non_media, empty, empty_visual in controls:
        sample = samples[frame]
        assert sample['accepted'] == witness['accepted']
        assert [row['clip_id'] for row in sample['active_non_media']] == non_media, frame
        assert sample['expected_empty'] is empty and sample['expected_empty_visual'] is empty_visual, frame
        if empty:
            assert sample['active_media'] == []
    narration = [row for row in samples[148]['active_media'] if row['kind'] == 'audio']
    assert len(narration) == 1 and narration[0]['clip_id'] == 'narration-later'
    assert narration[0]['start_frame'] == 147 and narration[0]['source_from_seconds'] == 0.7


def test_film_terminal_empty_does_not_bypass_audio_window(joined_film_driver):
    run, _, _, _, _, calls = joined_film_driver
    code, report, observed = run(540, ())
    assert code == 1 and report['stage'] == 'fixture'
    assert 'sample audio window extends past authored content' in report['error']
    assert calls['render'] == 0 and observed is None


@pytest.mark.parametrize('missing', ['absent', 'empty', 'omitted_element', 'duplicate',
                                  'malformed', 'invalid_interval', 'missing_id', 'missing_type',
                                  'child_placement', 'missing_count', 'wrong_count'])
def test_film_requires_complete_non_media_inventory(joined_film_driver, missing):
    run, manifest, _, _, _, calls = joined_film_driver
    measurement = manifest['measurements']
    witness = measurement['source_frame_witness']
    non_media = witness['non_media_clips']
    if missing == 'absent':
        del witness['non_media_clips']
    elif missing == 'empty':
        witness['non_media_clips'] = []
    elif missing == 'omitted_element':
        non_media.pop(1)
    elif missing == 'duplicate':
        non_media[1] = copy.deepcopy(non_media[0])
    elif missing == 'malformed':
        non_media[1] = None
    elif missing == 'invalid_interval':
        non_media[1]['end_frame'] = non_media[1]['start_frame']
    elif missing == 'missing_id':
        non_media[1]['clip_id'] = ''
    elif missing == 'missing_type':
        non_media[1]['clip_type'] = ''
    elif missing == 'child_placement':
        non_media[1]['occurrence_id'] = 'unwitnessed-child'
    elif missing == 'missing_count':
        del measurement['parent_clips']
    else:
        measurement['child_clips'] += 1
    code, report, observed = run(420, ())
    assert code == 1 and report['status'] == 'fail' and report['stage'] == 'fixture'
    assert 'film witness' in report['error']
    assert calls['render'] == 0 and observed is None
    assert 'samples' not in report
    assert report['preview_media_readiness']['status'] == 'unproven'


@pytest.mark.parametrize('frame,pixels,kind,error', [
    (18, ('stale', 'video1'), 'canvas', 'object-bound source frame'),
    (18, ('stale', 'video1'), 'video', 'object-bound source frame'),
    (18, ('wrong_frame', 'video1'), 'canvas', 'object-bound source frame'),
    (18, ('video1', 'video1'), 'canvas', 'object-bound source frame'),
    (18, ('video0',), 'canvas', 'missing or unexpected preview media'),
    (420, ('image0',), 'img', 'missing or unexpected preview media'),
    (450, ('image0',), 'img', 'missing or unexpected preview media'),
])
def test_film_join_refuses_invalid_media_readback(joined_film_driver, frame, pixels, kind, error):
    run, _, _, _, _, _ = joined_film_driver
    code, report, observed = run(frame, pixels, kind)
    assert code == 1 and report['stage'] == 'preview'
    assert error in report['error']
    assert observed['waits'] == 3 and observed['screenshots'] == 0
    assert 'samples' not in report
    assert report['preview_media_readiness']['status'] == 'unproven'
    assert report['audio_level_parity']['status'] == 'unproven'


def test_film_join_refuses_absent_source_witness(joined_film_driver):
    run, manifest, _, _, _, _ = joined_film_driver
    del manifest['measurements']['source_frame_witness']
    code, report, observed = run(420, ())
    assert code == 1 and report['stage'] == 'preview'
    assert 'missing independent source-frame witness' in report['error']
    assert observed['waits'] == 3 and observed['screenshots'] == 0
    assert 'samples' not in report
    assert report['preview_media_readiness']['status'] == 'unproven'


@pytest.mark.parametrize('changed', ['manifest_digest', 'runtime_publication', 'runtime_digest'])
def test_film_join_binds_accepted_head_and_runtime(joined_film_driver, changed):
    run, manifest, head, revision, _, calls = joined_film_driver
    if changed == 'manifest_digest':
        manifest['accepted_head']['content_digest'] = 'sha256:' + 'e'*64
    elif changed == 'runtime_publication':
        head['head_publication_id'] = 'different-publication'
    else:
        revision['content_digest'] = 'sha256:' + 'e'*64
    code, report, observed = run(420, ())
    assert code == 1 and report['stage'] == 'fixture'
    assert 'accepted' in report['error']
    assert calls['render'] == 0 and observed is None
