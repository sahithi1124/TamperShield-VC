# TODO_session_audit.md

- [x] Step 1: Update `gui.py` Encrypt to write `hashes.json` into per-session folder and log session_id.

- [x] Step 2: Update `gui.py` Decrypt: add “Select Session Folder” UI and store selected session dir.

- [x] Step 3: Update `gui.py` Decrypt: verify integrity using selected session folder’s `hashes.json` (no copying into global output).

- [x] Step 4: Update `gui.py` Reconstruction: reconstruct from share files inside selected session folder; save recovered image into same session folder.

- [x] Step 5: Add/adjust logging for session creation/selection/verification/reconstruction/tampering.

- [x] Step 6: Code-level audit: confirm paths/logic in updated `gui.py` match requirements.


