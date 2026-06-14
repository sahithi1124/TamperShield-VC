"""Integrity utilities for TamperShield VC.

This module computes SHA256 hashes for generated share PNGs and verifies
those hashes before reconstruction.

Session-bound hashes file:
- <session_dir>/hashes.json


Format:
{
  "share1": "HASH_VALUE",
  "share2": "HASH_VALUE",
  ...
}

Only uses: hashlib, json, os.
"""

from __future__ import annotations

import hashlib
import json
import os
from typing import Dict

try:
    from .logger import log_event, log_exception  # type: ignore
except (ModuleNotFoundError, ImportError):
    from logger import log_event, log_exception



def _sha256_of_file(file_path: str, chunk_size: int = 1024 * 1024) -> str:
    """Compute SHA256 hex digest of a file."""
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def write_hashes_for_shares(
    output_dir: str,
    share_count: int = 2,
    share_prefix: str = "share",
    share_extension: str = ".png",
    hashes_dirname: str = "hashes",
    hashes_filename: str = "hashes.json",
    session_id: str | None = None,
    encryption_timestamp: str | None = None,
) -> str:
    """Generate SHA256 hashes for N shares and persist them to hashes.json.

    If session_id/encryption_timestamp are provided, they are embedded into the JSON
    alongside the per-share hashes.

    Expected JSON format:
      {
        "session_id": "...",
        "encryption_timestamp": "...",
        "hashes": {"share1": "...", "share2": "..."}
      }
    """


    try:
        if share_count < 2:
            raise ValueError("share_count must be >= 2")

        payload: Dict[str, str] = {}
        for i in range(1, share_count + 1):
            fname = f"{share_prefix}{i}{share_extension}"
            fpath = os.path.join(output_dir, fname)
            if not os.path.exists(fpath):
                raise FileNotFoundError(f"Missing share file: {fpath}")
            payload[f"share{i}"] = _sha256_of_file(fpath)


        # Session-bound hashes are stored directly in the session directory.
        # (Backwards compatible parsing for legacy hashes.json remains in _read_expected_hashes.)
        hashes_path = os.path.join(output_dir, hashes_filename)

        out_json: Dict[str, object]

        if session_id is not None or encryption_timestamp is not None:
            out_json = {
                "session_id": session_id,
                "encryption_timestamp": encryption_timestamp,
                "hashes": payload,
            }
        else:
            # Backward compatible: old shape is just the payload dict.
            out_json = payload  # type: ignore[assignment]

        with open(hashes_path, "w", encoding="utf-8") as f:
            json.dump(out_json, f, indent=2)


        log_event("Integrity hashes created")
        return hashes_path
    except Exception as e:
        log_exception(f"Integrity hashes creation failed: {e}")
        raise


def _read_expected_hashes(hashes_path: str) -> Dict[str, str]:

    if not os.path.exists(hashes_path):
        raise FileNotFoundError(f"Missing hashes file: {hashes_path}")

    with open(hashes_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise ValueError("Invalid hashes.json format (expected an object)")

    # Support both formats:
    #   1) legacy: {"share1": "...", "share2": "..."}
    #   2) new: {"session_id": ..., "encryption_timestamp": ..., "hashes": {"share1": "..."}}
    if "hashes" in data and isinstance(data.get("hashes"), dict):
        return data["hashes"]  # type: ignore[return-value]

    return data



def verify_shares_integrity(
    output_dir: str,
    share_count: int = 2,
    share_prefix: str = "share",
    share_extension: str = ".png",
    hashes_dirname: str = "hashes",
    hashes_filename: str = "hashes.json",
) -> bool:
    """Verify current share SHA256 digests against stored expected hashes.

    Returns:
        True if all required shares match stored hashes; else False.
    """

    try:
        if share_count < 2:
            raise ValueError("share_count must be >= 2")

        hashes_path = os.path.join(output_dir, hashes_filename)

        expected = _read_expected_hashes(hashes_path)

        for i in range(1, share_count + 1):
            key = f"share{i}"
            if key not in expected:
                raise ValueError(f"Invalid hashes.json format (missing key: {key})")

            share_fname = f"{share_prefix}{i}{share_extension}"
            share_path = os.path.join(output_dir, share_fname)
            if not os.path.exists(share_path):
                raise FileNotFoundError(f"Missing share file: {share_path}")

            current_hash = _sha256_of_file(share_path)
            if current_hash != expected[key]:
                log_event("Tampering Detected")
                return False

        return True
    except Exception as e:
        log_exception(f"Integrity verification failed: {e}")
        raise

