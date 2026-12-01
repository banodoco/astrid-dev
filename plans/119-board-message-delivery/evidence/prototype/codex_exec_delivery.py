"""Supervise a standalone Codex CLI session and deliver board comments to it."""

import json
import os
import signal
import subprocess
import tempfile
from time import monotonic, sleep


def started_session(log):
    if not log.exists():
        return None
    session = None
    with log.open() as stream:
        for line in stream:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get('type') == 'thread.started':
                session = event['thread_id']
            if event.get('type') == 'turn.started':
                return session
    return None


class CodexExecDelivery:
    def __init__(self, codex, prompt_file, directory, cursor, interrupt):
        self.codex = codex
        self.directory = directory
        self.interrupt = interrupt
        self.process = None
        self.logs = cursor.with_name(cursor.name + '.exec')
        self.logs.mkdir(mode=0o700, exist_ok=True)
        session_file = self.logs / 'session.json'
        startup_log = self.logs / 'initial.jsonl'
        if session_file.exists():
            self.session = json.loads(session_file.read_text())['session']
            return
        self.session = started_session(startup_log)
        if self.session is None:
            try:
                self.session = self.launch(prompt_file.read_text(), startup_log)
            except BaseException:
                self.close()
                raise
        with session_file.open('x') as stream:
            json.dump({'session': self.session}, stream)
        print(f'managing codex exec session {self.session}, logs in {self.logs}', flush=True)

    def launch(self, prompt, log, session=None):
        command = [self.codex, 'exec']
        if session:
            command.append('resume')
        command += ['--json', '--skip-git-repo-check']
        if session:
            command.append(session)
        command.append('-')
        with tempfile.TemporaryFile(mode='w+') as input_file, log.open('w') as stdout, \
                log.with_suffix('.stderr').open('w') as stderr:
            input_file.write(prompt)
            input_file.seek(0)
            self.process = subprocess.Popen(command, cwd=self.directory, stdin=input_file,
                                            stdout=stdout, stderr=stderr, start_new_session=True)
        deadline = monotonic() + 20
        while monotonic() < deadline:
            started = started_session(log)
            if started and session in (None, started):
                return started
            exit_code = self.process.poll()
            if exit_code is not None:
                # The process can finish between checking its log and checking its status.
                started = started_session(log)
                if started and session in (None, started):
                    return started
                raise RuntimeError(f'codex exec exited with {exit_code} before starting a turn; see {log.with_suffix(".stderr")}')
            sleep(0.1)
        self.close()
        raise RuntimeError(f'codex exec did not confirm startup; see {log}')

    def close(self):
        if self.process is None or self.process.poll() is not None:
            return False
        self.process.send_signal(signal.SIGINT)
        try:
            self.process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            # Only the process group created by this watcher is within scope.
            os.killpg(self.process.pid, signal.SIGTERM)
            self.process.wait(timeout=5)
        return True

    def deliver(self, batch, remember_target):
        log = self.logs / f'comment-{batch["through"]}.jsonl'
        if started_session(log) == self.session:
            return 'already started a CLI turn for'
        if self.process is not None and self.process.poll() is None:
            if not (self.interrupt and batch['interrupt']):
                return None
            if self.close():
                print(f'interrupted owned codex exec process for session {self.session}', flush=True)
        remember_target(None)
        self.launch(batch['prompt'], log, self.session)
        return 'resumed codex exec for'
