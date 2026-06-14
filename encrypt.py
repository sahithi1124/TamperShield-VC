import os
from typing import Tuple

import numpy as np
from PIL import Image

try:
    from logger import log_event  # type: ignore
except ModuleNotFoundError:
    from tamperShieldVC.logger import log_event



def _load_grayscale_uint8(png_path: str) -> Tuple[np.ndarray, int, int]:
    """Load a PNG and convert it to grayscale uint8 (0..255)."""
    img = Image.open(png_path)
    img_gray = img.convert("L")  # ensure grayscale

    arr = np.array(img_gray, dtype=np.uint8)  # HxW, values 0..255
    height, width = arr.shape
    return arr, width, height


def _save_grayscale_uint8(array_uint8: np.ndarray, out_path: str) -> None:
    """Save a uint8 grayscale array (HxW) as a PNG."""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img = Image.fromarray(array_uint8.astype(np.uint8), mode="L")
    img.save(out_path, format="PNG")


def encrypt_secret_xor(
    input_png_path: str,
    output_dir: str,
    share1_filename: str = "share1.png",
    share2_filename: str = "share2.png",
) -> Tuple[str, str]:
    """Encrypt an input image into two XOR shares.

    Steps (as requested):
      1) Convert input to grayscale
      2) Generate share1 as random pixels
      3) share2 = original_image XOR share1
      4) Save share1.png and share2.png
    """
    if not input_png_path.lower().endswith(".png"):
        raise ValueError("Only PNG input is supported.")

    if not os.path.exists(input_png_path):
        raise FileNotFoundError(f"Input file not found: {input_png_path}")

    original, _width, height = _load_grayscale_uint8(input_png_path)

    # Generate random share1 with same shape as the image.
    rng = np.random.default_rng()
    share1 = rng.integers(0, 256, size=original.shape, dtype=np.uint8)

    # XOR works element-wise for uint8 arrays.
    share2 = np.bitwise_xor(original, share1)

    share1_path = os.path.join(output_dir, share1_filename)
    share2_path = os.path.join(output_dir, share2_filename)

    _save_grayscale_uint8(share1, share1_path)
    _save_grayscale_uint8(share2, share2_path)

    log_event("Shares Generated")
    # Image uploaded/share generation events are logged by caller/GUI; logging only required for shares here.

    return share1_path, share2_path

