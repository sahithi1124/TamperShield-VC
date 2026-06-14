"""Multi-share XOR cryptography (scalable architecture).

Implements a simple multi-share XOR scheme for grayscale images.

Core idea:
- Split image into N shares such that XOR of all N shares equals the original.
- For N=2 this is identical to the existing scheme:
    share1 = random
    share2 = original XOR share1
- For N>2:
    choose share1..share(N-1) randomly
    shareN = original XOR share1 XOR ... XOR share(N-1)

Requirements:
- No watermarking, databases, cloud storage.
- Only uses the existing project's numpy/PIL approach for image IO.

Notes:
- Integrity verification is handled in `integrity.py` (SHA256 of the share files).
"""

from __future__ import annotations

import os
from typing import List

import numpy as np
from PIL import Image


def _load_grayscale_uint8(png_path: str) -> np.ndarray:
    if not os.path.exists(png_path):
        raise FileNotFoundError(f"Input file not found: {png_path}")

    img = Image.open(png_path).convert("L")
    return np.array(img, dtype=np.uint8)


def _save_grayscale_uint8(array_uint8: np.ndarray, out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    Image.fromarray(array_uint8.astype(np.uint8), mode="L").save(out_path, format="PNG")


def encrypt_secret_xor_multi(
    input_png_path: str,
    output_dir: str,
    share_count: int,
    share_filenames: List[str] | None = None,
) -> List[str]:
    """Generate `share_count` XOR shares.

    Args:
        input_png_path: Path to PNG image.
        output_dir: Output directory for shares.
        share_count: Number of shares (2..5 expected by GUI).
        share_filenames: Optional list of filenames length == share_count.

    Returns:
        List of generated share paths.
    """
    if share_count < 2:
        raise ValueError("share_count must be >= 2")
    if share_count > 99:
        # Hard stop for safety; GUI restricts to 2..5.
        raise ValueError("share_count too large")
    if not input_png_path.lower().endswith(".png"):
        raise ValueError("Only PNG input is supported.")

    original = _load_grayscale_uint8(input_png_path)

    h, w = original.shape
    rng = np.random.default_rng()

    if share_filenames is None:
        share_filenames = [f"share{i}.png" for i in range(1, share_count + 1)]

    if len(share_filenames) != share_count:
        raise ValueError("share_filenames length must match share_count")

    # Generate share1..share(N-1) randomly
    shares: List[np.ndarray] = []
    for _ in range(share_count - 1):
        shares.append(rng.integers(0, 256, size=(h, w), dtype=np.uint8))

    # shareN = original XOR all previous shares
    xor_acc = original.copy()
    for s in shares:
        xor_acc = np.bitwise_xor(xor_acc, s)
    shares.append(xor_acc)

    out_paths: List[str] = []
    for arr, fname in zip(shares, share_filenames):
        out_path = os.path.join(output_dir, fname)
        _save_grayscale_uint8(arr, out_path)
        out_paths.append(out_path)

    return out_paths


def decrypt_secret_xor_multi(
    share_paths: List[str],
    output_dir: str,
    recovered_filename: str = "recovered.png",
) -> str:
    """Reconstruct original by XOR-ing all provided shares."""
    if len(share_paths) < 2:
        raise ValueError("Need at least 2 shares")

    arrays: List[np.ndarray] = []
    shape = None
    for p in share_paths:
        arr = _load_grayscale_uint8(p)
        if shape is None:
            shape = arr.shape
        elif arr.shape != shape:
            raise ValueError(f"Share dimension mismatch: {arr.shape} vs {shape}")
        arrays.append(arr)

    recovered = arrays[0]
    for arr in arrays[1:]:
        recovered = np.bitwise_xor(recovered, arr)

    recovered_path = os.path.join(output_dir, recovered_filename)
    _save_grayscale_uint8(recovered, recovered_path)
    return recovered_path

