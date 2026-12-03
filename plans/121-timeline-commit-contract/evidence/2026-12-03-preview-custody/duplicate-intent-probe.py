import copy
import json
from concurrent.futures import ThreadPoolExecutor
from threading import Event
import pytest
from astrid_runtime_client import ApiError
from astrid.sdk.timeline.sync import CommitRefused
from astrid.sdk.timeline import retry as retry_module
from tests.sdk.test_timeline_sync import connected, open_session
from tests.sdk.test_timeline_open_commit_v2 import opened


def test_preview_queue_then_real_commit_and_pending_retry(connected, monkeypatch):
    session = open_session(connected)
    _, generated, path = connected
    original = generated.commit_timeline
    entered, release = Event(), Event()
    calls = []
    def respond(*args, **kwargs):
        calls.append((copy.deepcopy(args[2]), kwargs['idempotency_key']))
        if len(calls) == 1:
            entered.set()
            assert release.wait(10)
            raise ApiError(400, 'protocol_error', 'refused', details={'outcome': 'refused'})
        return original(*args, **kwargs)
    monkeypatch.setattr(generated, 'commit_timeline', respond)
    command = session.queue_move('parent/clip:a', 5)
    with ThreadPoolExecutor(max_workers=1) as pool:
        first = pool.submit(session.flush, dry_run=True, idempotency_key='preview-key')
        try:
            assert entered.wait(10)
            session.flush(dry_run=True, idempotency_key='preview-key')
        finally:
            release.set()
        with pytest.raises(CommitRefused) as late:
            first.result(timeout=10)
    state = json.loads(path.read_text())
    record = state['pending_changes'][late.value.pending_id]
    assert state['pending'] == [command] == record['parts'][0]['commands']
    session.flush(idempotency_key='real-key')
    assert len(generated.accepted) == 1
    assert json.loads(path.read_text())['pending_changes'][late.value.pending_id]['state'] == 'pending'
    tl = opened(connected)
    monkeypatch.setattr(retry_module, '_probe', lambda _session, request: {'would_status': 'accepted', 'evaluated_head': copy.deepcopy(generated.head)})
    monkeypatch.setattr(retry_module, '_preview_diff', lambda *_: {'changes': []})
    preview = tl.retry(late.value.pending_id)
    assert preview['status'] == 'preview'
    assert preview['data']['commands'] == [command]
    print('queue committed once; duplicate pending retry offered:', preview['status'])


def test_function_preview_then_real_commit_and_refused_retry(connected, monkeypatch):
    tl = opened(connected)
    _, generated, path = connected
    original = generated.commit_timeline
    entered, release = Event(), Event()
    calls = []
    def respond(*args, **kwargs):
        calls.append((copy.deepcopy(args[2]), kwargs['idempotency_key']))
        if len(calls) == 1:
            entered.set()
            assert release.wait(10)
            raise ApiError(400, 'protocol_error', 'refused', details={'outcome': 'refused'})
        return original(*args, **kwargs)
    monkeypatch.setattr(generated, 'commit_timeline', respond)
    evaluations = []
    def edit(working):
        before = next(c['at'] for c in working.bundle['parent']['clips'] if c['id'] == 'a')
        evaluations.append(before)
        working.move('parent/clip:a', before + 1)
    with ThreadPoolExecutor(max_workers=1) as pool:
        first = pool.submit(tl.commit, edit, dry_run=True)
        try:
            assert entered.wait(10)
            tl.session.flush(dry_run=True, idempotency_key=calls[0][1])
        finally:
            release.set()
        with pytest.raises(CommitRefused) as late:
            first.result(timeout=10)
    opened(connected).commit(edit, idempotency_key='real-key')
    assert len(generated.accepted) == 1
    assert json.loads(path.read_text())['pending_changes'][late.value.pending_id]['state'] == 'pending'
    monkeypatch.setattr(retry_module.clash, '_history', lambda *args: (copy.deepcopy(generated.head), []))
    from astrid.sdk.timeline import commit_session
    monkeypatch.setattr(commit_session, '_function_rerun_conflict', lambda *args: None)
    result = opened(connected).retry(late.value)
    assert result['status'] in {'accepted', 'merged', 'rebased'}
    assert len(generated.accepted) == 2
    print('two accepted publications; evaluations=', evaluations)
