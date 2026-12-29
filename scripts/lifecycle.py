"""Compatibility alias for the registered Dev lifecycle source path."""
import sys

# Keep a single patch target across the Otto core extraction and pin rollout.
try:
    from otto.core import lifecycle as _lifecycle
except ImportError:
    from otto.packs.delivery import lifecycle as _lifecycle

# Keep only the registered source path and the shared module patch target.
sys.modules[__name__] = _lifecycle
