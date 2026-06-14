import os
from typing import Tuple

import numpy as np
from PIL import Image

try:
    from logger import log_event  # type: ignore
except ModuleNotFoundError:
    from tamperShieldVC.logger import log_event



def _load_grayscale_uint8(png_path: str) -> Tuple[np.ndarray, int, int]:
    """Load a grayscale PNG as uint8 array (0..255)."""
    if not os.path.exists(png_path):
        raise FileNotFoundError(f"Share file not found: {png_path}")

    img = Image.open(png_path).convert("L")
    arr = np.array(img, dtype=np.uint8)
    height, width = arr.shape
    return arr, width, height


def _save_grayscale_uint8(array_uint8: np.ndarray, out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    Image.fromarray(array_uint8.astype(np.uint8), mode="L").save(out_path, format="PNG")


def decrypt_xor_shares(
    share1_path: str,
    share2_path: str,
    output_dir: str,
    recovered_filename: str = "recovered.png",
) -> str:
    """Reconstruct the original image using:

        recovered = share1 XOR share2

    Assumes share1/share2 are grayscale uint8 images of the same dimensions.
    """
    s1, _w1, _h1 = _load_grayscale_uint8(share1_path)
    s2, _w2, _h2 = _load_grayscale_uint8(share2_path)

    if s1.shape != s2.shape:
        raise ValueError(f"Share dimension mismatch: {s1.shape} vs {s2.shape}")

    recovered = np.bitwise_xor(s1, s2)

    recovered_path = os.path.join(output_dir, recovered_filename)
    _save_grayscale_uint8(recovered, recovered_path)

    log_event("Reconstruction Successful")
    return recovered_path

