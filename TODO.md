# TamperShield VC — Implementation TODO (integration upgrade)

## Plan priorities

1. **Real Multi-Share Support (GUI integration)**
   - Wire `gui.py` to `crypto_multiplex.py`.
   - Add share-count selection (2–5) without redesigning layout.
   - During encryption: call `encrypt_secret_xor_multi(...)`.
   - During reconstruction: call `decrypt_secret_xor_multi(...)`.

2. **Dynamic Share Upload**
   - During decryption: remove auto-usage of `output/share*.png`.
   - Let user upload the selected number of share images.
   - Dynamically create upload controls based on selected share count.

3. **Custom Filenames**
   - Add user inputs for:
     - Share filename prefix (e.g., `share_roacch_`)
     - Recovered image filename (e.g., `recovered_roacch.png`)
   - Ensure encryption outputs match prefix and decryption uses those names for hashing/integrity.

4. **Package Cleanup**
   - Add `tamperShieldVC/__init__.py`.
   - Standardize imports so modules work both as scripts and as a package.

5. **Verification after changes**
   - Validate multi-share encryption/reconstruction for share counts 2–5.
   - Validate SHA-256 integrity verification for all shares.
   - Validate tampering detection (modified share blocks decryption).
   - Validate logging and GUI previews.

---

## Session-bound integrity redesign (new)

6. **Add per-encryption session folders**
   - Create `output/session_<timestamp>_<id>/`

7. **Move hashes into session folders**
   - `hashes.json` inside the same session folder as generated shares.

8. **Bind decryption to a chosen session**
   - GUI decrypt must verify against hashes from the chosen session.

9. **Update logging with session context**
   - Include session_id + encryption timestamp + verification timestamp.

10. **Update README + workflow docs**

---

## Progress

- [x] Step 6: Add per-encryption session folders
- [x] Step 7: Move hashes into session folders
- [ ] Step 8: Bind decryption to a chosen session
- [ ] Step 9: Update logging with session context
- [ ] Step 10: Update README

