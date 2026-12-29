"""Compatibility alias for the registered Dev lifecycle source path."""
import sys

try:  # Otto ≥ P3-F1a lifted the vocabulary out of the delivery pack.
    from otto.core import lifecycle as _lifecycle
except ImportError:  # the released pin still keeps it under ``otto.packs.delivery``.
    from otto.packs.delivery import lifecycle as _lifecycle

# Keep only the registered source path and the shared module patch target.
sys.modules[__name__] = _lifecycle
