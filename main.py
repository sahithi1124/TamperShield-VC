import argparse
import os
import sys

from decrypt import decrypt_xor_shares
from encrypt import encrypt_secret_xor


try:
    from logger import log_event, log_exception  # type: ignore
except ModuleNotFoundError:
    from tamperShieldVC.logger import log_event, log_exception



def _project_paths() -> dict:
    """Centralize input/output paths to keep the project beginner-friendly."""
    project_root = os.path.dirname(os.path.abspath(__file__))
    input_dir = os.path.join(project_root, "input")
    output_dir = os.path.join(project_root, "output")

    return {
        "input_secret": os.path.join(input_dir, "secret.png"),
        "output_dir": output_dir,
    }


def main() -> int:
    paths = _project_paths()

    parser = argparse.ArgumentParser(
        description="TamperShield VC - XOR-based visual cryptography (CLI)"
    )
    parser.add_argument(
        "--encrypt",
        action="store_true",
        help="Generate share1.png and share2.png from input/secret.png",
    )
    parser.add_argument(
        "--decrypt",
        action="store_true",
        help="Reconstruct recovered.png from output/share1.png and output/share2.png",
    )

    args = parser.parse_args()

    # Default behavior: encrypt then decrypt (unless user selects only one).
    if not args.encrypt and not args.decrypt:
        do_encrypt = True
        do_decrypt = True
    else:
        do_encrypt = bool(args.encrypt)
        do_decrypt = bool(args.decrypt)

    try:
        if do_encrypt:
            print("Encrypting input/secret.png -> output/share1.png, output/share2.png ...")
            encrypt_secret_xor(
                input_png_path=paths["input_secret"],
                output_dir=paths["output_dir"],
            )
            print("Encryption complete.")

        if do_decrypt:
            share1_path = os.path.join(paths["output_dir"], "share1.png")
            share2_path = os.path.join(paths["output_dir"], "share2.png")
            print("Decrypting shares -> output/recovered.png ...")
            recovered_path = decrypt_xor_shares(
                share1_path=share1_path,
                share2_path=share2_path,
                output_dir=paths["output_dir"],
            )
            print(f"Reconstruction complete: {recovered_path}")

        return 0
    except Exception as e:
        try:
            log_exception(f"CLI error: {e}")
        except Exception:
            pass
        print("Error: operation failed. Check logs/activity.log for details.", file=sys.stderr)
        return 1



if __name__ == "__main__":
    raise SystemExit(main())

