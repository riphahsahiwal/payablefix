"""Unit-test helpers for the Document AI owned tests.

Adds the repository root to ``sys.path`` so these tests can import the
eval harness (``eval.generator`` / ``eval.runner``), which lives outside
the API package.
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
