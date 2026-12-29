#!/usr/bin/env python3
"""Throwaway LS-1 diagnostic wrapper (NOT product code).

Runs ComfyUI 6bfaacc6 unchanged except that ``gc.collect`` is a no-op, so the
A/B run can attribute the periodic ~340 ms wake-latency tail measured on the
real server. ``main.py``'s ``prompt_worker`` calls ``gc.collect()`` and
``comfy.model_management.soft_empty_cache()`` whenever more than
``gc_collect_interval`` (10.0 s) has passed since the last one
(main.py:319-410), in the worker thread. The floor measurement itself uses the
unmodified ``main.py``.
"""

import runpy
import sys
import gc

gc.collect = lambda *args, **kwargs: None  # noqa: E731  - the whole point

sys.path.insert(0, "/opt/ComfyUI")
sys.argv = ["main.py", *sys.argv[1:]]
runpy.run_path("/opt/ComfyUI/main.py", run_name="__main__")
