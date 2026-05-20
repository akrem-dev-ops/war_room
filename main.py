import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import subprocess
import os
import sys

# ------------------------------
# Modern transparent UI
# ------------------------------
class TargetInputApp:
    def __init__(self, root):
        self.root = root
        root.title("OSINT Digital War Room – Target Configuration")
        root.geometry("720x640")
        root.configure(bg="#0a0a0a")
        # Transparency effect (Windows)
        try:
            root.attributes('-alpha', 0.93)
        except:
            pass

        # Style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TLabel", background="#0a0a0a", foreground="#00FF00", font=("Courier", 11))
        style.configure("TEntry", fieldbackground="#111111", foreground="#00FF00", insertcolor="#00FF00", font=("Courier", 11))
        style.configure("TButton", background="#003300", foreground="#00FF00", font=("Courier", 12, "bold"), borderwidth=0)
        style.map("TButton", background=[("active", "#004400")])
        style.configure("TNotebook", background="#0a0a0a", borderwidth=0)
        style.configure("TNotebook.Tab", background="#111111", foreground="#00FF00", padding=[12,6], font=("Courier", 11, "bold"))
        style.map("TNotebook.Tab", background=[("selected", "#003300")])
        style.configure("TProgressbar", thickness=10, background="#00FF00", troughcolor="#111111")

        # Main frame
        main_frame = ttk.Frame(root, padding=10)
        main_frame.pack(expand=True, fill="both")

        # Title
        title = ttk.Label(main_frame, text="DIGITAL WAR ROOM", font=("Courier", 20, "bold"), foreground="#00FF00")
        title.pack(pady=5)
        subtitle = ttk.Label(main_frame, text="Developed by Akrem Chikhaoui", font=("Courier", 10), foreground="#FFFF00")
        subtitle.pack(pady=0)

        # Notebook (tabs)
        notebook = ttk.Notebook(main_frame)
        notebook.pack(pady=10, expand=True, fill="both")

        # ----- Tab 1: Basic Info -----
        tab1 = ttk.Frame(notebook)
        notebook.add(tab1, text=" Basic Info ")
        self.setup_basic_tab(tab1)

        # ----- Tab 2: Image Search -----
        tab2 = ttk.Frame(notebook)
        notebook.add(tab2, text=" Image Search ")
        self.setup_image_tab(tab2)

        # ----- Tab 3: Social Links -----
        tab3 = ttk.Frame(notebook)
        notebook.add(tab3, text=" Social Links ")
        self.setup_social_tab(tab3)

        # ----- Tab 4: Advanced -----
        tab4 = ttk.Frame(notebook)
        notebook.add(tab4, text=" Advanced ")
        self.setup_advanced_tab(tab4)

        # ----- Bottom controls -----
        bottom = ttk.Frame(main_frame)
        bottom.pack(pady=10, fill="x")

        # Scan mode
        mode_frame = ttk.Frame(bottom)
        mode_frame.pack(side="left", padx=10)
        ttk.Label(mode_frame, text="Mode:").pack(side="left")
        self.scan_mode = tk.StringVar(value="quick")
        ttk.Radiobutton(mode_frame, text="Quick", variable=self.scan_mode, value="quick").pack(side="left", padx=5)
        ttk.Radiobutton(mode_frame, text="Deep", variable=self.scan_mode, value="deep").pack(side="left", padx=5)

        # Start button
        self.start_btn = ttk.Button(bottom, text="INITIATE SCAN", command=self.start_scan)
        self.start_btn.pack(side="left", padx=20)

        # Open PDF button
        self.pdf_btn = ttk.Button(bottom, text="Open PDF", command=self.open_pdf, state="disabled")
        self.pdf_btn.pack(side="left", padx=10)

        # Progress bar
        self.progress = ttk.Progressbar(bottom, mode="indeterminate", length=150)
        self.progress.pack(side="right", padx=10)

        # Fullscreen checkbox
        self.fullscreen_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(bottom, text="Fullscreen", variable=self.fullscreen_var).pack(side="right", padx=5)

        self.pdf_generated = False

    def setup_basic_tab(self, parent):
        fields = [("Username:", "entry_username"),
                  ("Email:", "entry_email"),
                  ("Phone:", "entry_phone")]
        self.entries = {}
        for i, (label, varname) in enumerate(fields):
            ttk.Label(parent, text=label).grid(row=i, column=0, sticky="e", padx=5, pady=8)
            ent = ttk.Entry(parent, width=45)
            ent.grid(row=i, column=1, pady=8)
            self.entries[varname] = ent

    def setup_image_tab(self, parent):
        ttk.Label(parent, text="Image File Path:").grid(row=0, column=0, sticky="e", padx=5, pady=8)
        self.entry_image_path = ttk.Entry(parent, width=45)
        self.entry_image_path.grid(row=0, column=1, pady=8)
        ttk.Button(parent, text="Browse", command=self.browse_image).grid(row=0, column=2, padx=5)

        ttk.Label(parent, text="Image URL:").grid(row=1, column=0, sticky="e", padx=5, pady=8)
        self.entry_image_url = ttk.Entry(parent, width=45)
        self.entry_image_url.grid(row=1, column=1, pady=8)

        ttk.Label(parent, text="Face Engine:").grid(row=2, column=0, sticky="e", padx=5, pady=8)
        self.face_engine = tk.StringVar(value="search4faces")
        engines = ttk.Combobox(parent, textvariable=self.face_engine, values=["search4faces", "yandex", "google", "all"], state="readonly")
        engines.grid(row=2, column=1, pady=8)

    def setup_social_tab(self, parent):
        fields = [("Instagram URL:", "entry_instagram"),
                  ("Facebook URL:", "entry_facebook"),
                  ("TikTok URL:", "entry_tiktok")]
        self.social_entries = {}
        for i, (label, varname) in enumerate(fields):
            ttk.Label(parent, text=label).grid(row=i, column=0, sticky="e", padx=5, pady=8)
            ent = ttk.Entry(parent, width=45)
            ent.grid(row=i, column=1, pady=8)
            self.social_entries[varname] = ent

    def setup_advanced_tab(self, parent):
        ttk.Label(parent, text="Additional Dorks (one per line):").pack(anchor="w", pady=5)
        self.dorks_text = tk.Text(parent, width=50, height=5, bg="#111111", fg="#00FF00", insertbackground="#00FF00", font=("Courier", 10))
        self.dorks_text.pack(pady=5)

    def browse_image(self):
        path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")])
        if path:
            self.entry_image_path.delete(0, tk.END)
            self.entry_image_path.insert(0, path)

    def start_scan(self):
        data = {
            "username": self.entries["entry_username"].get().strip(),
            "email": self.entries["entry_email"].get().strip(),
            "phone": self.entries["entry_phone"].get().strip(),
            "instagram": self.social_entries["entry_instagram"].get().strip(),
            "facebook": self.social_entries["entry_facebook"].get().strip(),
            "tiktok": self.social_entries["entry_tiktok"].get().strip(),
            "image_path": self.entry_image_path.get().strip(),
            "image_url": self.entry_image_url.get().strip(),
            "face_engine": self.face_engine.get(),
            "scan_mode": self.scan_mode.get(),
            "fullscreen": self.fullscreen_var.get(),
            "extra_dorks": self.dorks_text.get("1.0", tk.END).strip().splitlines(),
        }
        if not any([data["username"], data["email"], data["phone"],
                    data["instagram"], data["facebook"], data["tiktok"],
                    data["image_path"], data["image_url"]]):
            messagebox.showwarning("No Data", "Please fill at least one field.")
            return

        # Disable start button, show progress
        self.start_btn.config(state="disabled")
        self.progress.start()
        self.root.update()

        # Run scan in separate thread to keep UI responsive
        def scan_thread():
            try:
                from war_room import WarRoomUI
                ui = WarRoomUI(data)
                # Wait until scan finishes (war_room.run blocks until window closed)
                ui.start_scan()
                ui.run()
                # After run, PDF should be ready
                self.root.after(0, self.scan_finished)
            except Exception as e:
                messagebox.showerror("Error", str(e))
                self.root.after(0, self.scan_failed)

        threading.Thread(target=scan_thread, daemon=True).start()

    def scan_finished(self):
        self.progress.stop()
        self.start_btn.config(state="normal")
        self.pdf_btn.config(state="normal")
        self.pdf_generated = True
        messagebox.showinfo("Success", "Scan completed. PDF dossier generated.")

    def scan_failed(self):
        self.progress.stop()
        self.start_btn.config(state="normal")
        messagebox.showwarning("Failed", "Scan encountered an error.")

    def open_pdf(self):
        pdf_path = os.path.join(os.path.dirname(__file__), "CLASSIFIED_DOSSIER.pdf")
        if os.path.exists(pdf_path):
            if sys.platform == "win32":
                os.startfile(pdf_path)
            else:
                subprocess.call(["xdg-open", pdf_path])
        else:
            messagebox.showinfo("Not Found", "PDF dossier not found. Complete a scan first.")

if __name__ == "__main__":
    root = tk.Tk()
    app = TargetInputApp(root)
    root.mainloop()