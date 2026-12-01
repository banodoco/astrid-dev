"""Deliver board messages to a session on the local Codex daemon."""

import json
import subprocess
import sys
from contextlib import contextmanager
from time import monotonic


class CodexDelivery:
    def __init__(self, codex, thread_id, interrupt):
        version = subprocess.run([codex, 'app-server', 'daemon', 'version'],
                                 capture_output=True, text=True, check=True, timeout=15)
        daemon = json.loads(version.stdout)
        if daemon.get('status') != 'running':
            raise RuntimeError('the local Codex daemon is not running')
        self.binary = daemon.get('managedCodexPath') or codex
        self.socket = daemon.get('socketPath')
        self.thread = {'threadId': thread_id}
        self.interrupt = interrupt
        help_text = subprocess.run([self.binary, 'queue', '--help'], capture_output=True,
                                   text=True, check=True, timeout=15).stdout
        if '--resume' not in help_text:
            raise RuntimeError(f'{self.binary} does not support codex queue --resume')
        if interrupt:
            if not self.socket:
                raise RuntimeError('interrupt mode requires a local Codex daemon socket')
            websocket_client()

    def deliver(self, batch, remember_target):
        if self.interrupt and batch['interrupt']:
            action = self.interrupt_and_start(batch, remember_target)
            if action is not None:
                return action
        subprocess.run([self.binary, 'queue', '--resume', '--thread', self.thread['threadId'],
                        '--message', batch['prompt']], check=True)
        return 'queued'

    def interrupt_and_start(self, batch, remember_target):
        thread_id = self.thread['threadId']
        with connect(self.socket) as request:
            status, current_turn = active_turn(request, thread_id)
            if 'turn_id' in batch:
                if has_recent_prompt(request, thread_id, batch['prompt']):
                    return 'already delivered'
                target_turn = batch['turn_id']
            else:
                target_turn = current_turn
                remember_target(target_turn)
            if target_turn and target_turn == current_turn:
                request('turn/interrupt', {**self.thread, 'turnId': target_turn})
                print(f'interrupt accepted for turn {target_turn}', flush=True)
                status, _ = active_turn(request, thread_id)
            elif status == 'notLoaded':
                print('active turn unavailable on the shared daemon; using normal queue delivery',
                      file=sys.stderr, flush=True)
            if status != 'idle':
                return None
            turn = request('turn/start', {**self.thread, 'input': [{'type': 'text', 'text': batch['prompt']}]})['turn']
            return f'started turn {turn["id"]} for'


def websocket_client():
    try:
        from websockets.exceptions import WebSocketException
        from websockets.sync.client import unix_connect
    except ImportError as exc:
        raise RuntimeError('interrupt mode requires Python websockets >= 12') from exc
    return unix_connect, WebSocketException


@contextmanager
def connect(socket_path):
    unix_connect, WebSocketException = websocket_client()
    try:
        socket = unix_connect(path=socket_path, open_timeout=5, close_timeout=1)
    except WebSocketException as exc:
        raise RuntimeError(f'Codex daemon connection failed: {exc}') from exc

    with socket:
        request_id = 0

        def request(method, params):
            nonlocal request_id
            request_id += 1
            try:
                socket.send(json.dumps({'id': request_id, 'method': method, 'params': params}))
                deadline = monotonic() + 15
                while True:
                    message = json.loads(socket.recv(max(0, deadline - monotonic())))
                    if message.get('id') == request_id and 'method' not in message:
                        if 'error' in message:
                            raise RuntimeError(f'{method}: {message["error"]["message"]}')
                        return message['result']
            except WebSocketException as exc:
                raise RuntimeError(f'Codex daemon connection lost during {method}: {exc}') from exc

        request('initialize', {'clientInfo': {'name': 'github_board_watcher', 'version': '1'}})
        socket.send(json.dumps({'method': 'initialized'}))
        yield request


def active_turn(request, thread_id):
    thread = request('thread/read', {'threadId': thread_id})['thread']
    status = thread['status']['type']
    if status != 'active':
        return status, None
    turns = request('thread/turns/list', {'threadId': thread_id, 'limit': 1,
                                         'sortDirection': 'desc', 'itemsView': 'notLoaded'})['data']
    if turns and turns[0]['status'] == 'inProgress':
        return status, turns[0]['id']
    return status, None


def has_recent_prompt(request, thread_id, prompt):
    turns = request('thread/turns/list', {'threadId': thread_id, 'limit': 5, 'itemsView': 'full'})['data']
    return any(content.get('text') == prompt for turn in turns for item in turn['items']
               if item.get('type') == 'userMessage' for content in item['content'])
