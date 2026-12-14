"""Test isolation: every pytest run gets a throwaway DB and uploads dir.

Sets BRIDGE_DB/BRIDGE_UPLOAD_DIR before any test module imports `app`/`db`,
so the suite can never pollute (or resurrect rows in) the user's real
bridge.db or delete a live staged upload.
"""

import os
import tempfile

_tmp = tempfile.mkdtemp(prefix="bridge-test-")
os.environ["BRIDGE_DB"] = os.path.join(_tmp, "test.db")
os.environ["BRIDGE_UPLOAD_DIR"] = os.path.join(_tmp, "uploads")
