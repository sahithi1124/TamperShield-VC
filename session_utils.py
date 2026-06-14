"""Session utilities for TamperShield VC.

Creates per-encryption session directories under output/.

Session layout:
  output/session_<YYYYMMDD_HHMMSS>_<session_id>/

The session directory is used to store:
- share images (share_prefix1.png, share_prefix2.png, ...)
- hashes.json for that exact share set
- session metadata
"""

from __future__ import annotations

import os
import time
import uuid
from typing import Tuple


def create_session_dir(
    output_dir: str,
    prefix: str = "session",
) -> Tuple[str, str, str]:
    """Create a unique session directory.

    Returns:
        (session_dir, session_id, timestamp_str)
    """
    timestamp_str = time.strftime("%Y%m%d_%H%M%S")
    session_id = uuid.uuid4().hex[:10]
    session_name = f"{prefix}_{timestamp_str}_{session_id}"
    session_dir = os.path.join(output_dir, session_name)
    os.makedirs(session_dir, exist_ok=False)
    return session_dir, session_id, timestamp_str

