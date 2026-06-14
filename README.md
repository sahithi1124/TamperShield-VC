# TamperShield VC

TamperShield VC is a **XOR-based visual cryptography** system that generates multiple image shares and uses **SHA-256 integrity verification** to detect tampering before reconstruction. A simple Tkinter GUI provides an end-to-end workflow: upload → encrypt (share generation) → integrity check → decrypt (reconstruction).

---

## Project Overview

1. **Encryption (Share Generation)**
   - Convert the input image to grayscale.
   - Generate XOR shares (e.g., `share1.png` and `share2.png`).

2. **Integrity Verification**
   - Compute SHA-256 hashes of generated shares.
   - Store them in `output/hashes/hashes.json`.
   - Verify share hashes before reconstruction.

3. **Decryption (Reconstruction)**
   - If hashes match, reconstruct the original image using XOR.
   - If hashes do not match, **tampering is detected** and reconstruction is blocked.

---

## Features

- XOR-based visual cryptography
- Dynamic share generation
- SHA256 integrity verification
- Tampering detection
- GUI-based interaction
- Secure reconstruction (reconstruction blocked when tampering is detected)

---

## Technologies Used

- Python
- Pillow (image IO)
- NumPy (array operations)
- Tkinter (GUI)
- hashlib / json (SHA-256 + integrity metadata)

---

## Installation Steps

```bash
pip install -r requirements.txt
```

---

## Usage Instructions

### CLI (Default: Encrypt then Decrypt)

```bash
python main.py
```

### Encrypt Only

```bash
python main.py --encrypt
```

### Decrypt Only

```bash
python main.py --decrypt
```

### GUI

Launch the Tkinter app and use:
- **Upload Image**
- **Encrypt** (generates shares + integrity hashes)
- **Decrypt** (verifies integrity before reconstruction)

---

## Project Structure

```text
tamperShieldVC/
  input/
  output/
    hashes/
      hashes.json
  gui.py
  main.py
  encrypt.py
  decrypt.py
  integrity.py
  crypto_multiplex.py
  logger.py
  logs/
    activity.log
```

---

## How Integrity Verification Works

- After share generation, the system computes **SHA-256 hashes** for each produced share file.
- These expected hashes are stored in:
  - `output/hashes/hashes.json`
- During decryption, the current shares are re-hashed.
- If any share hash differs from the stored expected hash, the system flags **Tampering Detected** and blocks reconstruction.

---

## How Tampering Detection Works

- Tampering means: any modification to a share image file.
- SHA-256 is collision-resistant, so even a small change results in a different digest.
- When verification fails, the GUI displays a warning and does not reconstruct the recovered image.

---

## Cybersecurity Applications

- Integrity checking for distributed or stored media
- Tamper-evident workflows for image sharing
- Teaching and experimenting with cryptographic verification concepts
- Building blocks for more advanced multi-party visual cryptography

---

## Future Enhancements

- Support configurable share counts through the GUI/CLI
- Encrypt/secure the integrity metadata itself
- Add digital signatures (asymmetric cryptography) for stronger authenticity guarantees
- Improve multi-share UX with clearer reconstruction steps
- Add unit tests and CI checks

---

## Screenshots

- *Add screenshot placeholders here*  
  1. GUI upload + encrypt
  2. Hash verification success
  3. Hash verification tampering warning
  4. Reconstruction preview