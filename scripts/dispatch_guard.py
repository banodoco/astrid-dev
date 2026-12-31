"""Carry a dispatcher's live check through synchronous runner and Otto effects.

Otto applies effects after planning, often from an adapter loaded by path in a
scratch clone. Bind the check in the calling context, not on an adapter module
or in the environment. Standalone tools have no dispatcher authority. Each worker
thread binds its own check; a native process must rebind from its offer.
"""
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import replace
import subprocess


_current = ContextVar("dispatch_guard", default=None)
_spawn = ContextVar("dispatch_spawn_guard", default=None)


@contextmanager
def checking(authorize):
    token = _current.set(authorize)
    try:
        yield
    finally:
        _current.reset(token)


@contextmanager
def spawning(guard):
    """Bind a stricter check that runs only at the moment a worker process is about to start."""
    token = _spawn.set(guard)
    try:
        yield
    finally:
        _spawn.reset(token)


class Refused(ValueError):
    """Distinguish a refused launch from a worker that may have incurred a charge."""


def check():
    authorize = _current.get()
    if authorize is not None:
        try:
            authorize()
        except ValueError as exc:
            raise Refused(str(exc)) from exc
        except (OSError, KeyError, TypeError, subprocess.SubprocessError) as exc:
            raise Refused(f"could not verify dispatch permission: {type(exc).__name__}") from exc


def check_spawn():
    """The check at the process start itself: the dispatch permission, then whatever else the
    dispatcher bound to this moment (the attempt's own reservation generation). A worker never
    starts on a check made earlier, before the start acknowledgement returned."""
    check()
    guard = _spawn.get()
    if guard is not None:
        try:
            guard()
        except ValueError as exc:
            raise Refused(str(exc)) from exc
        except (OSError, KeyError, TypeError, subprocess.SubprocessError) as exc:
            raise Refused(f"could not verify the reservation: {type(exc).__name__}") from exc


def guarded(effect):
    """Keep Otto's original target, identity and probes; fence only application."""
    authorize = _current.get()
    if authorize is None:
        return effect

    def apply():
        authorize()
        return effect.apply()

    return replace(effect, apply=apply)
