"""Pytest bootstrap for bridge tests.

Ensures `lab/bridges/` is importable (`middleware.*`) regardless of pytest's
rootdir/import-mode resolution, which differs between local runs and CI.
"""

import os
import sys

_BRIDGES_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _BRIDGES_ROOT not in sys.path:
    sys.path.insert(0, _BRIDGES_ROOT)
