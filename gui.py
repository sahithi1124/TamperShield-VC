"""TamperShield VC - Simple Tkinter GUI

Beginner-friendly GUI for XOR-based visual cryptography.

Workflow:
- Upload a PNG image
- Encrypt -> generates output/share1.png and output/share2.png
- Decrypt -> reconstructs output/recovered.png (only if integrity checks pass)
"""

from __future__ import annotations

import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox

from PIL import Image, ImageTk

try:
    # When running as a script inside tamperShieldVC/.
    from encrypt import encrypt_secret_xor  # type: ignore
    from crypto_multiplex import encrypt_secret_xor_multi  # type: ignore
    from decrypt import decrypt_xor_shares  # type: ignore
    from crypto_multiplex import decrypt_secret_xor_multi  # type: ignore

    from integrity import write_hashes_for_shares, verify_shares_integrity  # type: ignore
except ModuleNotFoundError:
    # When importing as a package.
    from tamperShieldVC.encrypt import encrypt_secret_xor
    from tamperShieldVC.crypto_multiplex import encrypt_secret_xor_multi
    from tamperShieldVC.decrypt import decrypt_xor_shares
    from tamperShieldVC.crypto_multiplex import decrypt_secret_xor_multi

    from tamperShieldVC.integrity import write_hashes_for_shares, verify_shares_integrity


try:
    from logger import log_event, log_exception  # type: ignore
except ModuleNotFoundError:
    from tamperShieldVC.logger import log_event, log_exception


class TamperShieldGUI:
    def rebuild_share_upload_controls(self) -> None:
        """Build/destroy share upload entries based on current share count."""
        for child in list(self.share_uploads_frame.winfo_children()):
            child.destroy()

        share_count = int(self.share_count_var.get())
        self.share_upload_path_vars = {}

        tk.Label(self.share_uploads_frame, text=f"Select {share_count} share files (.png):").pack(anchor="w")

        for i in range(1, share_count + 1):
            row = tk.Frame(self.share_uploads_frame)
            row.pack(fill="x", pady=(8, 0))

            tk.Label(row, text=f"Share {i}:").pack(side="left")

            path_var = tk.StringVar(value="")
            self.share_upload_path_vars[i] = ""

            entry = tk.Entry(row, textvariable=path_var, width=28)
            entry.pack(side="left", padx=(8, 8))

            def make_pick_handler(idx: int, var: tk.StringVar) -> None:
                def handler() -> None:
                    fp = filedialog.askopenfilename(
                        title=f"Select share {idx}",
                        filetypes=[("PNG images", "*.png"), ("All files", "*.*")],
                    )
                    if not fp:
                        return
                    if not fp.lower().endswith(".png"):
                        messagebox.showerror("Invalid file", "Please select a PNG image (.png).")
                        return
                    self.share_upload_path_vars[idx] = fp
                    var.set(os.path.basename(fp))

                return handler

            tk.Button(row, text="Browse", command=make_pick_handler(i, path_var)).pack(side="left")

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("TamperShield VC")

        project_root = os.path.dirname(os.path.abspath(__file__))
        self.input_dir = os.path.join(project_root, "input")
        self.output_dir = os.path.join(project_root, "output")

        # Encryption input image
        self.selected_image_path: str | None = None
        self.temp_input_path: str | None = None

        # Session-bound decryption
        self.selected_session_dir: str | None = None
        self.selected_session_hashes_path: str | None = None

        padding = {"padx": 10, "pady": 8}

        frame = tk.Frame(root)
        frame.pack(fill="both", expand=True, **padding)

        header = tk.Frame(frame)
        header.pack(fill="x", pady=(0, 6))

        title = tk.Label(header, text="TamperShield VC", font=("Arial", 22, "bold"))
        title.pack(anchor="w")

        subtitle = tk.Label(header, text="Secure Visual Cryptography System", font=("Arial", 11, "italic"))
        subtitle.pack(anchor="w", pady=(2, 0))

        content = tk.Frame(frame)
        content.pack(fill="both", expand=True, pady=(10, 0))

        previews = tk.Frame(content)
        previews.pack(side="left", fill="both", expand=True, padx=(0, 12))

        # Preview panels
        self.upload_preview_imgtk: ImageTk.PhotoImage | None = None
        self.recovered_preview_imgtk: ImageTk.PhotoImage | None = None

        self.upload_preview_frame = tk.LabelFrame(previews, text="Uploaded Image", padx=10, pady=10)
        self.upload_preview_frame.pack(fill="both", expand=True, pady=(0, 10))

        self.upload_preview_label = tk.Label(self.upload_preview_frame, text="No image selected")
        self.upload_preview_label.pack(fill="both", expand=True)

        self.recovered_preview_frame = tk.LabelFrame(previews, text="Recovered Image", padx=10, pady=10)
        self.recovered_preview_frame.pack(fill="both", expand=True)

        self.recovered_preview_label = tk.Label(self.recovered_preview_frame, text="Run Decrypt to recover")
        self.recovered_preview_label.pack(fill="both", expand=True)

        # Controls
        controls = tk.Frame(content)
        controls.pack(side="right", fill="y")

        # Multi-share controls (2..5) + filenames (custom)
        share_controls = tk.LabelFrame(controls, text="Multi-share Settings", padx=10, pady=10)
        share_controls.pack(fill="x", pady=(0, 10))

        tk.Label(share_controls, text="Share count (2-5):").pack(anchor="w")
        self.share_count_var = tk.IntVar(value=2)
        share_count_scale = tk.Scale(
            share_controls,
            from_=2,
            to=5,
            orient="horizontal",
            variable=self.share_count_var,
            command=lambda _val: self.rebuild_share_upload_controls(),
        )
        share_count_scale.pack(fill="x")

        tk.Label(share_controls, text="Share filename prefix:").pack(anchor="w", pady=(10, 0))
        self.share_prefix_var = tk.StringVar(value="share")
        tk.Entry(share_controls, textvariable=self.share_prefix_var).pack(fill="x")

        tk.Label(share_controls, text="Recovered filename:").pack(anchor="w", pady=(10, 0))
        self.recovered_filename_var = tk.StringVar(value="recovered.png")
        tk.Entry(share_controls, textvariable=self.recovered_filename_var).pack(fill="x")

        self.image_path_label = tk.Label(
            controls,
            text="Selected File: None",
            anchor="w",
            wraplength=260,
            justify="left",
        )
        self.image_path_label.pack(fill="x", pady=(0, 10))

        def make_btn(parent: tk.Widget, text: str, cmd) -> tk.Button:
            return tk.Button(parent, text=text, command=cmd, padx=12, pady=10, font=("Arial", 11, "bold"))

        make_btn(controls, "Upload Image", self.upload_image).pack(fill="x", pady=(0, 10))
        make_btn(controls, "Encrypt", self.encrypt).pack(fill="x", pady=(0, 10))
        make_btn(controls, "Decrypt", self.decrypt).pack(fill="x")

        # Session selection
        session_frame = tk.LabelFrame(controls, text="Session (session-based integrity)", padx=10, pady=10)
        session_frame.pack(fill="x", pady=(12, 0))

        self.session_id_label = tk.Label(session_frame, text="No session selected")
        self.session_id_label.pack(fill="x")

        make_btn(session_frame, "Select Session Folder", self.select_session_folder).pack(fill="x", pady=(8, 0))

        # Decrypt share upload area (dynamic controls; kept for compatibility)
        self.share_uploads_frame = tk.LabelFrame(controls, text="Upload Shares (optional)", padx=10, pady=10)
        self.share_uploads_frame.pack(fill="x", pady=(12, 0))

        self.share_upload_path_vars: dict[int, str] = {}
        self.rebuild_share_upload_controls()

        self.status_label = tk.Label(controls, text="Status: Ready", anchor="w", font=("Arial", 10, "bold"))
        self.status_label.pack(fill="x", pady=(14, 0))

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        log_event("GUI started")

    def on_close(self) -> None:
        try:
            if self.temp_input_path:
                input_dir_abs = os.path.abspath(self.input_dir)
                temp_abs = os.path.abspath(self.temp_input_path)

                if temp_abs.startswith(input_dir_abs) and os.path.exists(self.temp_input_path):
                    try:
                        os.remove(self.temp_input_path)
                    except Exception:
                        pass
        finally:
            try:
                log_event("GUI closed")
            except Exception:
                pass
            self.root.destroy()

    def _load_preview(self, image_path: str, target_label: tk.Label) -> None:
        if not os.path.exists(image_path):
            return

        img = Image.open(image_path).convert("RGB")

        panel_w = max(200, target_label.winfo_width())
        panel_h = max(160, target_label.winfo_height())
        max_w = panel_w - 20
        max_h = panel_h - 20

        img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
        imgtk = ImageTk.PhotoImage(img)
        target_label.configure(image=imgtk, text="")

        if target_label is self.upload_preview_label:
            self.upload_preview_imgtk = imgtk
        else:
            self.recovered_preview_imgtk = imgtk

    def set_status(self, message: str) -> None:
        self.status_label.config(text=f"Status: {message}")
        self.root.update_idletasks()

    def select_session_folder(self) -> None:
        try:
            folder = filedialog.askdirectory(title="Select session folder")
            if not folder:
                return

            folder = os.path.abspath(folder)
            hashes_path = os.path.join(folder, "hashes.json")
            if not os.path.exists(hashes_path):
                messagebox.showerror("Invalid session", "hashes.json not found in the selected session folder.")
                return

            self.selected_session_dir = folder
            self.selected_session_hashes_path = hashes_path

            # session_id is optionally embedded; keep it simple and display folder name.
            self.session_id_label.config(text=f"Selected session: {os.path.basename(folder)}")
            log_event(f"Session selected: {folder}")
            self.set_status("Session selected")

        except Exception as e:
            log_exception(f"Session selection error: {e}")
            messagebox.showerror("Session selection error", "Unable to select session folder.")

    def upload_image(self) -> None:
        try:
            file_path = filedialog.askopenfilename(
                title="Select a PNG image",
                filetypes=[("PNG images", "*.png"), ("All files", "*.*")],
            )
            if not file_path:
                return

            if not file_path.lower().endswith(".png"):
                messagebox.showerror("Invalid file", "Please select a PNG image (.png).")
                return

            os.makedirs(self.input_dir, exist_ok=True)

            filename = os.path.basename(file_path)
            dest_path = os.path.join(self.input_dir, filename)

            if self.temp_input_path and os.path.abspath(self.temp_input_path).startswith(os.path.abspath(self.input_dir)):
                if os.path.exists(self.temp_input_path):
                    try:
                        os.remove(self.temp_input_path)
                    except Exception:
                        pass

            if os.path.exists(dest_path):
                stem, ext = os.path.splitext(filename)
                i = 1
                while True:
                    candidate = os.path.join(self.input_dir, f"{stem}_{i}{ext}")
                    if not os.path.exists(candidate):
                        dest_path = candidate
                        break
                    i += 1

            shutil.copy2(file_path, dest_path)

            self.temp_input_path = dest_path
            self.selected_image_path = dest_path

            self.image_path_label.config(text=f"Selected File: {os.path.basename(dest_path)}")
            self.upload_preview_label.configure(text="")
            self._load_preview(dest_path, self.upload_preview_label)
            self.set_status("Image ready. Click Encrypt.")
            log_event("Image uploaded")

        except Exception as e:
            log_exception(f"Upload error: {e}")
            messagebox.showerror("Upload error", "Unable to upload the image. Please try again.")
            self.set_status("Error during upload")

    def encrypt(self) -> None:
        if not self.selected_image_path or not self.temp_input_path:
            messagebox.showwarning("No image", "Upload an image first.")
            return

        try:
            share_count = int(self.share_count_var.get())
            share_prefix = self.share_prefix_var.get().strip() or "share"

            if share_count < 2 or share_count > 5:
                messagebox.showerror("Invalid share count", "Share count must be between 2 and 5.")
                return

            from session_utils import create_session_dir

            session_dir, session_id, timestamp_str = create_session_dir(self.output_dir)
            log_event(f"Session created: session_id={session_id}, timestamp={timestamp_str}, dir={session_dir}")

            self.set_status("Encrypting...")

            share_filenames = [f"{share_prefix}{i}.png" for i in range(1, share_count + 1)]

            encrypt_secret_xor_multi(
                input_png_path=self.temp_input_path,
                output_dir=session_dir,
                share_count=share_count,
                share_filenames=share_filenames,
            )

            # Session-bound hashes
            write_hashes_for_shares(
                session_dir,
                share_count=share_count,
                share_prefix=share_prefix,
                session_id=session_id,
                encryption_timestamp=timestamp_str,
            )

            self.set_status("Shares generated and session hashes saved")
            messagebox.showinfo(
                "Encryption complete",
                f"Generated {share_count} shares and hashes.json inside:\n{session_dir}\n",
            )

        except Exception as e:
            log_exception(f"Encryption error: {e}")
            messagebox.showerror("Encryption error", "Encryption failed. Check logs/activity.log for details.")
            self.set_status("Encryption failed")

    def decrypt(self) -> None:
        try:
            self.set_status("Decrypting...")

            if not self.selected_session_dir:
                messagebox.showwarning("No session", "Select a session folder first.")
                self.set_status("Decryption blocked - no session")
                return

            session_dir = self.selected_session_dir

            share_count = int(self.share_count_var.get())
            share_prefix = self.share_prefix_var.get().strip() or "share"
            recovered_filename = self.recovered_filename_var.get().strip() or "recovered.png"

            # (Compatibility) If user uploaded shares manually, copy them into the session folder
            # using expected filenames so integrity verification can succeed.
            for i in range(1, share_count + 1):
                src_path = self.share_upload_path_vars.get(i)
                if not src_path:
                    continue
                dst_path = os.path.join(session_dir, f"{share_prefix}{i}.png")
                shutil.copy2(src_path, dst_path)

            # Verify integrity using hashes.json inside the selected session folder.
            ok = verify_shares_integrity(
                session_dir,
                share_count=share_count,
                share_prefix=share_prefix,
            )

            if not ok:
                log_event(f"Tampering detected for session={os.path.basename(session_dir)}")
                messagebox.showwarning("WARNING", "WARNING: Tampering Detected")
                self.set_status("Tampering detected - reconstruction blocked")
                return

            log_event(f"Integrity verified for session={os.path.basename(session_dir)}")

            share_paths = [os.path.join(session_dir, f"{share_prefix}{i}.png") for i in range(1, share_count + 1)]

            recovered_path = decrypt_secret_xor_multi(
                share_paths=share_paths,
                output_dir=session_dir,
                recovered_filename=recovered_filename,
            )

            log_event(f"Reconstruction complete: {recovered_path}")

            self.set_status("Recovered Image Ready")
            self.recovered_preview_label.configure(text="")
            self._load_preview(recovered_path, self.recovered_preview_label)
            messagebox.showinfo("Decryption complete", f"Generated: {recovered_path}")

        except Exception as e:
            log_exception(f"Decryption error: {e}")
            messagebox.showerror("Decryption error", "Decryption failed. Check logs/activity.log for details.")
            self.set_status("Decryption failed")


def main() -> None:
    root = tk.Tk()
    TamperShieldGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

