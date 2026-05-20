"""Live Recognition module – AI face scanning simulation."""
import tkinter as tk
import customtkinter as ctk
import random
import datetime
import threading
import math
from config import C, F
from ui.components import ScannerOverlay, PulseIndicator, LiveBadge, SectionHeader

try:
    import cv2
    HAS_CV2 = True
    _CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    _FACE_CASCADE = cv2.CascadeClassifier(_CASCADE_PATH)
except Exception:
    HAS_CV2 = False

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except Exception:
    HAS_PIL = False


DEMO_NAMES = [
    ("CS20220001", "Alejandro Garcia",     "Computer Science",    8),
    ("SE20210032", "Sofia Martinez",       "Software Engineering", 6),
    ("DS20230015", "Carlos Lopez",         "Data Science",        3),
    ("CS20220048", "Valentina Ruiz",       "Computer Science",    7),
    ("CYB20210019","Miguel Torres",        "Cybersecurity",       5),
    ("SE20230027", "Isabella Chen",        "Software Engineering", 4),
    ("DS20220033", "Diego Morales",        "Data Science",        6),
    ("CS20210041", "Camila Reyes",         "Computer Science",    9),
    ("EE20230008", "Andres Silva",         "Electrical Engineering",2),
    ("BI20220057", "Maria Flores",         "Business Informatics", 7),
]

SCAN_STATES = [
    ("INITIALIZING CAMERA...",  C["blue"],   False),
    ("CALIBRATING AI MODEL...", C["cyan"],   False),
    ("SCANNING FOR FACES...",   C["blue"],   False),
    ("FACE DETECTED",           C["yellow"], True),
    ("EXTRACTING FEATURES...",  C["cyan"],   True),
    ("MATCHING IDENTITY...",    C["cyan"],   True),
    ("IDENTITY VERIFIED ✓",     C["green"],  True),
    ("ATTENDANCE REGISTERED ✓", C["green"],  True),
    ("AI SCAN COMPLETE",        C["green"],  True),
]


class RecognitionPage(ctk.CTkFrame):

    def __init__(self, master, **kw):
        super().__init__(master, fg_color=C["bg"], **kw)
        self._running = True
        self._camera_active = False
        self._cap = None
        self._scan_phase = 0
        self._scan_loop_id = None
        self._last_result = None
        self._build()

    def _build(self):
        # ── Header ─────────────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=28, pady=(22, 10))
        SectionHeader(hdr, "Live Recognition", "Real-time AI facial identification", "◉").pack(side="left")
        LiveBadge(hdr, label="● AI ACTIVE", color=C["green"]).pack(side="right", padx=6)
        LiveBadge(hdr, label="◈ CAMERA READY", color=C["cyan"]).pack(side="right", padx=6)

        # ── Main Content ────────────────────────────────────────
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        content.columnconfigure(0, weight=2)
        content.columnconfigure(1, weight=3)
        content.rowconfigure(0, weight=1)

        # Left column – scanner + controls
        left = ctk.CTkFrame(content, fg_color="transparent")
        left.grid(row=0, column=0, padx=(0, 12), sticky="nsew")

        # Camera panel
        cam_panel = ctk.CTkFrame(left, fg_color=C["card"],
                                  corner_radius=16, border_width=1,
                                  border_color=C["border"])
        cam_panel.pack(fill="x", pady=(0, 12))

        cam_hdr = ctk.CTkFrame(cam_panel, fg_color="transparent")
        cam_hdr.pack(fill="x", padx=16, pady=(12, 6))
        ctk.CTkLabel(cam_hdr, text="Camera Feed", font=F["sm"],
                     text_color=C["txt"]).pack(side="left")
        self._cam_badge = LiveBadge(cam_hdr, label="● DEMO MODE", color=C["orange"])
        self._cam_badge.pack(side="right")

        # Video frame / scanner
        self._video_frame = ctk.CTkFrame(cam_panel, fg_color=C["bg3"],
                                          corner_radius=12, height=320)
        self._video_frame.pack(fill="x", padx=12, pady=(0, 12))
        self._video_frame.pack_propagate(False)

        self._scanner = ScannerOverlay(self._video_frame, size=290)
        self._scanner.pack(expand=True, pady=10)

        # Camera controls
        ctrl = ctk.CTkFrame(left, fg_color=C["card"],
                             corner_radius=16, border_width=1,
                             border_color=C["border"])
        ctrl.pack(fill="x")
        ctk.CTkLabel(ctrl, text="Controls", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(12, 8))

        btn_row = ctk.CTkFrame(ctrl, fg_color="transparent")
        btn_row.pack(fill="x", padx=12, pady=(0, 12))

        self._start_btn = ctk.CTkButton(
            btn_row, text="▶  Start AI Scan",
            fg_color=C["blue"], hover_color="#0088cc",
            corner_radius=10, height=38, font=F["sm"],
            command=self._start_demo_scan,
        )
        self._start_btn.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self._stop_btn = ctk.CTkButton(
            btn_row, text="■  Stop",
            fg_color=C["card2"], hover_color=C["bg3"],
            border_width=1, border_color=C["border"],
            corner_radius=10, height=38, font=F["sm"],
            text_color=C["txt2"],
            command=self._stop_scan, state="disabled",
        )
        self._stop_btn.pack(side="left", fill="x", expand=True)

        # Camera selector
        cam_sel_row = ctk.CTkFrame(ctrl, fg_color="transparent")
        cam_sel_row.pack(fill="x", padx=12, pady=(0, 12))
        ctk.CTkLabel(cam_sel_row, text="Camera:", font=F["xxs"],
                     text_color=C["txt2"]).pack(side="left")
        self._cam_var = ctk.StringVar(value="Demo Mode (Simulation)")
        ctk.CTkOptionMenu(
            cam_sel_row,
            values=["Demo Mode (Simulation)", "CAM-01 (Main Entrance)",
                    "CAM-02 (Library)", "CAM-03 (Lab 101)"],
            variable=self._cam_var,
            fg_color=C["card2"], button_color=C["border"],
            button_hover_color=C["border2"], text_color=C["txt"],
            dropdown_fg_color=C["bg3"],
        ).pack(side="left", padx=8, fill="x", expand=True)

        # Right column – info panels
        right = ctk.CTkFrame(content, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")

        # AI Status panel
        self._ai_panel = self._build_ai_panel(right)
        self._ai_panel.pack(fill="x", pady=(0, 10))

        # Identity result
        self._id_panel = self._build_identity_panel(right)
        self._id_panel.pack(fill="x", pady=(0, 10))

        # Log
        self._build_scan_log(right)

    def _build_ai_panel(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        ctk.CTkLabel(panel, text="AI System Status", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 8))

        grid = ctk.CTkFrame(panel, fg_color="transparent")
        grid.pack(fill="x", padx=12, pady=(0, 12))
        for i in range(3):
            grid.columnconfigure(i, weight=1)

        metrics = [
            ("Model",     "FaceNet v3.2",   C["cyan"]),
            ("Confidence","97.3%",           C["green"]),
            ("Latency",   "~340ms",          C["blue"]),
            ("Mode",      "Real-time",       C["purple"]),
            ("Faces/sec", "12.4",            C["teal"]),
            ("GPU Accel", "Active",          C["green"]),
        ]

        for i, (lbl, val, col) in enumerate(metrics):
            cell = ctk.CTkFrame(grid, fg_color=C["bg3"],
                                corner_radius=8, border_width=1,
                                border_color=C["border"])
            cell.grid(row=i // 3, column=i % 3, padx=4, pady=4, sticky="nsew")
            ctk.CTkLabel(cell, text=lbl, font=F["xxs"],
                         text_color=C["txt2"]).pack(pady=(6, 0))
            ctk.CTkLabel(cell, text=val, font=F["xs"],
                         text_color=col).pack(pady=(0, 6))

        # Progress bars
        bars_frame = ctk.CTkFrame(panel, fg_color="transparent")
        bars_frame.pack(fill="x", padx=16, pady=(0, 14))

        for label, val, col in [
            ("Feature Extraction", 0.94, C["cyan"]),
            ("Face Matching",      0.97, C["green"]),
            ("Liveness Detection", 0.89, C["blue"]),
        ]:
            row = ctk.CTkFrame(bars_frame, fg_color="transparent")
            row.pack(fill="x", pady=3)
            ctk.CTkLabel(row, text=label, font=F["xxs"],
                         text_color=C["txt2"], width=140,
                         anchor="w").pack(side="left")
            ctk.CTkProgressBar(row, progress_color=col,
                                fg_color=C["border"], height=6,
                                corner_radius=3).pack(side="left",
                                                      fill="x", expand=True)
            # Set value after creation
            bars_frame.after(100, lambda r=row, v=val: self._set_bar(r, v))
            ctk.CTkLabel(row, text=f"{val*100:.0f}%", font=F["xxs"],
                         text_color=col, width=38).pack(side="right")

        return panel

    @staticmethod
    def _set_bar(row_frame, value):
        for w in row_frame.winfo_children():
            if isinstance(w, ctk.CTkProgressBar):
                w.set(value)
                break

    def _build_identity_panel(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        ctk.CTkLabel(panel, text="Identity Result", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 8))

        self._id_avatar = tk.Canvas(panel, width=72, height=72,
                                     bg=C["card"], highlightthickness=0)
        self._id_avatar.pack(padx=16, pady=(0, 4), anchor="w", side="left")
        self._draw_avatar(self._id_avatar)

        info = ctk.CTkFrame(panel, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True, padx=12, pady=8)

        self._id_name_lbl = ctk.CTkLabel(info, text="Scanning...", font=F["md"],
                                          text_color=C["txt"])
        self._id_name_lbl.pack(anchor="w")
        self._id_sid_lbl = ctk.CTkLabel(info, text="ID: —", font=F["xs"],
                                         text_color=C["txt2"])
        self._id_sid_lbl.pack(anchor="w")
        self._id_prog_lbl = ctk.CTkLabel(info, text="Program: —", font=F["xxs"],
                                          text_color=C["txt3"])
        self._id_prog_lbl.pack(anchor="w")
        self._id_conf_lbl = ctk.CTkLabel(info, text="Confidence: —", font=F["xxs"],
                                          text_color=C["cyan"])
        self._id_conf_lbl.pack(anchor="w")
        self._id_status_lbl = ctk.CTkLabel(info, text="● Awaiting scan", font=F["xs"],
                                            text_color=C["orange"])
        self._id_status_lbl.pack(anchor="w", pady=(4, 0))

        return panel

    @staticmethod
    def _draw_avatar(canvas, color=None):
        color = color or C["border2"]
        canvas.delete("all")
        # Circle background
        canvas.create_oval(4, 4, 68, 68, fill=C["bg3"], outline=color, width=2)
        # Head
        canvas.create_oval(22, 10, 50, 38, fill=color, outline="")
        # Body
        canvas.create_arc(10, 30, 62, 80, start=0, extent=180,
                          fill=color, outline="")

    def _build_scan_log(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        panel.pack(fill="both", expand=True)

        hdr = ctk.CTkFrame(panel, fg_color="transparent")
        hdr.pack(fill="x", padx=16, pady=(14, 6))
        ctk.CTkLabel(hdr, text="Scan Log", font=F["sm"],
                     text_color=C["txt"]).pack(side="left")
        ctk.CTkButton(hdr, text="Clear", width=60, height=24,
                      fg_color=C["bg3"], text_color=C["txt2"],
                      hover_color=C["border"], font=F["xxs"],
                      corner_radius=6,
                      command=self._clear_log).pack(side="right")

        self._log_box = ctk.CTkScrollableFrame(panel, fg_color="transparent",
                                               scrollbar_button_color=C["border"])
        self._log_box.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self._log_entries = []

    def _log(self, text, color=None):
        color = color or C["txt2"]
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        row = ctk.CTkFrame(self._log_box, fg_color="transparent")
        row.pack(fill="x", pady=1)
        ctk.CTkLabel(row, text=ts, font=("Consolas", 9),
                     text_color=C["txt3"], width=55).pack(side="left")
        ctk.CTkLabel(row, text=text, font=("Consolas", 9),
                     text_color=color).pack(side="left")
        self._log_entries.append(row)
        if len(self._log_entries) > 50:
            self._log_entries.pop(0).destroy()

    def _clear_log(self):
        for r in self._log_entries:
            r.destroy()
        self._log_entries.clear()

    def _start_demo_scan(self):
        self._start_btn.configure(state="disabled")
        self._stop_btn.configure(state="normal")
        self._scan_phase = 0
        self._log("[ AI SCAN STARTED ]", C["blue"])
        self._log("Loading neural network weights...", C["cyan"])
        self._cam_badge.configure(text="● SCANNING")
        self._run_scan_sequence()

    def _run_scan_sequence(self):
        if self._scan_phase >= len(SCAN_STATES):
            self._scan_phase = 3  # loop from "scanning for faces"
            self._schedule_next_recognition()
            return

        text, color, detected = SCAN_STATES[self._scan_phase]
        self._scanner.set_status(text, color)
        self._scanner.set_detected(detected)
        self._log(text, color)

        if self._scan_phase == 7:
            self._show_identity()
        elif self._scan_phase == 8:
            delay = 4000
            self._scan_phase += 1
            self._scan_loop_id = self.after(delay, self._run_scan_sequence)
            return

        delay = random.randint(800, 1500)
        self._scan_phase += 1
        self._scan_loop_id = self.after(delay, self._run_scan_sequence)

    def _schedule_next_recognition(self):
        delay = random.randint(4000, 8000)
        self._scan_loop_id = self.after(delay, self._new_recognition_cycle)

    def _new_recognition_cycle(self):
        self._scan_phase = 3
        self._run_scan_sequence()

    def _show_identity(self):
        student = random.choice(DEMO_NAMES)
        sid, name, prog, sem = student
        conf = round(random.uniform(93.2, 99.7), 1)
        self._last_result = student

        self._id_name_lbl.configure(text=name)
        self._id_sid_lbl.configure(text=f"ID: {sid}")
        self._id_prog_lbl.configure(text=f"{prog}  •  Semester {sem}")
        self._id_conf_lbl.configure(text=f"Confidence: {conf}%")
        self._id_status_lbl.configure(text="● ATTENDANCE REGISTERED", text_color=C["green"])
        self._draw_avatar(self._id_avatar, C["green"])
        self._log(f"VERIFIED: {name}  [{conf}%]", C["green"])
        self._log(f"Attendance recorded at {datetime.datetime.now().strftime('%H:%M:%S')}", C["cyan"])

    def _stop_scan(self):
        if self._scan_loop_id:
            self.after_cancel(self._scan_loop_id)
            self._scan_loop_id = None
        self._scanner.set_status("SYSTEM STANDBY", C["txt3"])
        self._scanner.set_detected(False)
        self._start_btn.configure(state="normal")
        self._stop_btn.configure(state="disabled")
        self._cam_badge.configure(text="● STANDBY")
        self._log("Scan stopped.", C["txt3"])
        self._id_name_lbl.configure(text="Scanning...")
        self._id_status_lbl.configure(text="● System standby", text_color=C["txt3"])
        self._draw_avatar(self._id_avatar)

    def destroy(self):
        self._running = False
        if self._scan_loop_id:
            try:
                self.after_cancel(self._scan_loop_id)
            except Exception:
                pass
        super().destroy()
