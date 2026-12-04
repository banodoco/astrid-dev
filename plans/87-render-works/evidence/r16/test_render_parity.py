"""CPU-only checks. No stack, installed renderer, browser or GPU is started."""
import hashlib
import io
import json
import os
import shutil
from fractions import Fraction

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
    selector.endsWith('.__remotion-player') ? node : null};
const page = {goto:async()=>{}, getByTestId:()=>({waitFor:async()=>{}}),
  locator:()=>({screenshot:async({path})=>writeFileSync(path, Buffer.from([5,8,20]))}),
  evaluate:async(fn,arg)=>fn(arg), waitForFunction:async(fn,arg)=>{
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
    assert json.loads(observation.read_text()) == {'requested': 30, 'source': 0, 'waits': 2}
    assert code == 1 and report['status'] == 'fail' and report['stage'] == 'preview'
    assert 'missing independent source-frame witness' in report['error']
    assert f'observed canvases={int(media_kind == "canvas")}, native videos={int(media_kind == "video")}' in report['error']
    assert 'samples' not in report
    assert not list(tmp_path.glob('render-parity-*/preview-*.png'))
    assert report['preview_media_readiness']['status'] == 'unproven'
    assert report['audio_level_parity']['status'] == 'unproven'
    assert 'independent authored' in report['audio_level_parity']['reason']
