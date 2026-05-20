"""Main Dashboard module."""
import tkinter as tk
import customtkinter as ctk
import random
import datetime
import math
from config import C, F, DEMO
from database.db_manager import (
    get_dashboard_stats, get_weekly_attendance, get_recent_recognitions
)
from ui.components import (
    StatCard, PulseIndicator, ActivityFeed, LiveBadge, SectionHeader
)

try:
    import matplotlib
    matplotlib.use("TkAgg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    import numpy as np
    HAS_MPL = True
except Exception:
    HAS_MPL = False


class DashboardPage(ctk.CTkFrame):

    def __init__(self, master, **kw):
        super().__init__(master, fg_color=C["bg"], **kw)
        self._stats = {}
        self._build()
        self._start_live_updates()

    def _build(self):
        # ── Header ──────────────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=28, pady=(22, 14))

        left = ctk.CTkFrame(hdr, fg_color="transparent")
        left.pack(side="left")
        ctk.CTkLabel(left, text="System Dashboard", font=F["lg"],
                     text_color=C["txt"]).pack(anchor="w")
        ctk.CTkLabel(left, text="Real-time AI attendance monitoring", font=F["xs"],
                     text_color=C["txt2"]).pack(anchor="w")

        right = ctk.CTkFrame(hdr, fg_color="transparent")
        right.pack(side="right")
        LiveBadge(right, label="● AI RUNNING", color=C["green"]).pack(side="right", padx=4)
        LiveBadge(right, label="◈ CAMERAS 12/12", color=C["blue"]).pack(side="right", padx=4)

        # ── Stat Cards Row ───────────────────────────────────────
        stats = get_dashboard_stats()
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.pack(fill="x", padx=24, pady=(0, 16))
        for i in range(6):
            cards_frame.columnconfigure(i, weight=1)

        card_data = [
            ("Total Students",  stats["total_students"],  "",   "◈", C["blue"],  "+12 this month"),
            ("Present Today",   stats["present_today"],   "",   "◉", C["green"], f"+{random.randint(3,15)} vs yesterday"),
            ("Absent Today",    stats["absent_today"],    "",   "◬", C["orange"],f"-{random.randint(1,5)} vs yesterday"),
            ("AI Accuracy",     stats["accuracy"],        "%",  "◎", C["cyan"],  "+0.2% this week"),
            ("Recognitions",    stats["recognitions"],    "/day","⬡", C["purple"],f"~{stats.get('avg_time_ms', 340)}ms avg"),
            ("Active Cameras",  stats["active_cameras"],  "/12","◧", C["teal"],  "All systems nominal"),
        ]

        self._stat_cards = []
        for col, (title, val, unit, icon, color, trend) in enumerate(card_data):
            card = StatCard(cards_frame, title=title, value=val, unit=unit,
                            icon=icon, color=color, trend=trend)
            card.grid(row=0, column=col, padx=5, pady=4, sticky="nsew")
            self._stat_cards.append((card, col))

        # ── Middle Row ──────────────────────────────────────────
        mid = ctk.CTkFrame(self, fg_color="transparent")
        mid.pack(fill="both", expand=True, padx=24, pady=(0, 12))
        mid.columnconfigure(0, weight=3)
        mid.columnconfigure(1, weight=2)
        mid.rowconfigure(0, weight=1)

        # Chart panel
        chart_panel = ctk.CTkFrame(mid, fg_color=C["card"],
                                   corner_radius=16, border_width=1,
                                   border_color=C["border"])
        chart_panel.grid(row=0, column=0, padx=(0, 8), sticky="nsew")
        self._build_chart(chart_panel)

        # Right column
        right_col = ctk.CTkFrame(mid, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew")
        right_col.rowconfigure(0, weight=1)
        right_col.rowconfigure(1, weight=1)

        # Attendance rate ring
        ring_panel = ctk.CTkFrame(right_col, fg_color=C["card"],
                                  corner_radius=16, border_width=1,
                                  border_color=C["border"])
        ring_panel.grid(row=0, column=0, pady=(0, 8), sticky="nsew")
        self._build_ring(ring_panel, stats["attendance_rate"])

        # Camera status grid
        cam_panel = ctk.CTkFrame(right_col, fg_color=C["card"],
                                 corner_radius=16, border_width=1,
                                 border_color=C["border"])
        cam_panel.grid(row=1, column=0, sticky="nsew")
        self._build_camera_grid(cam_panel)

        # ── Bottom Row ──────────────────────────────────────────
        bot = ctk.CTkFrame(self, fg_color="transparent")
        bot.pack(fill="x", padx=24, pady=(0, 16))
        bot.columnconfigure(0, weight=1)
        bot.columnconfigure(1, weight=1)

        # Activity feed
        self._feed = ActivityFeed(bot)
        self._feed.grid(row=0, column=0, padx=(0, 8), sticky="nsew")

        # Recognition log
        self._build_recognition_log(bot)

        # Seed activity feed
        self._seed_feed()

    def _build_chart(self, parent):
        hdr = ctk.CTkFrame(parent, fg_color="transparent")
        hdr.pack(fill="x", padx=16, pady=(14, 6))
        ctk.CTkLabel(hdr, text="Weekly Attendance Trend", font=F["sm"],
                     text_color=C["txt"]).pack(side="left")
        ctk.CTkLabel(hdr, text="Last 7 days", font=F["xxs"],
                     text_color=C["txt2"]).pack(side="right")

        if HAS_MPL:
            data = get_weekly_attendance()
            days = [d["day"] for d in data]
            counts = [d["count"] for d in data]

            fig, ax = plt.subplots(figsize=(5.5, 2.8), facecolor=C["card"])
            ax.set_facecolor(C["card"])
            ax.spines[:].set_color(C["border"])
            ax.tick_params(colors=C["txt2"], labelsize=9)

            x = np.arange(len(days))
            # Gradient fill
            ax.fill_between(x, counts, alpha=0.25, color=C["cyan"])
            ax.plot(x, counts, color=C["cyan"], linewidth=2.5, marker="o",
                    markersize=6, markerfacecolor=C["blue"], markeredgecolor=C["cyan"])
            ax.set_xticks(x)
            ax.set_xticklabels(days, color=C["txt2"])
            ax.set_yticks([0, max(counts) // 2, max(counts)] if counts else [0])
            ax.set_ylim(0, max(counts) * 1.15 if counts else 10)
            ax.grid(axis="y", color=C["border"], linestyle="--", alpha=0.5)
            for spine in ax.spines.values():
                spine.set_visible(False)
            ax.spines["bottom"].set_visible(True)
            ax.spines["bottom"].set_color(C["border"])

            # Add value labels
            for xi, yi in zip(x, counts):
                ax.annotate(str(yi), (xi, yi), textcoords="offset points",
                            xytext=(0, 8), ha="center", color=C["txt2"], fontsize=8)

            fig.tight_layout(pad=1.0)
            canvas = FigureCanvasTkAgg(fig, master=parent)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(0, 10))
        else:
            self._fallback_bar_chart(parent)

    def _fallback_bar_chart(self, parent):
        data = get_weekly_attendance()
        if not data:
            return
        max_val = max(d["count"] for d in data) or 1
        c_widget = tk.Canvas(parent, bg=C["card"], highlightthickness=0, height=160)
        c_widget.pack(fill="x", padx=16, pady=(0, 12))
        bar_w = 42
        gap = 8
        base_y = 130
        chart_h = 100
        for i, d in enumerate(data):
            x0 = 20 + i * (bar_w + gap)
            h = int((d["count"] / max_val) * chart_h)
            y0 = base_y - h
            c_widget.create_rectangle(x0, y0, x0 + bar_w, base_y,
                                      fill=C["blue"], outline="")
            c_widget.create_text(x0 + bar_w // 2, base_y + 10,
                                  text=d["day"], fill=C["txt2"], font=("Segoe UI", 9))
            c_widget.create_text(x0 + bar_w // 2, y0 - 8,
                                  text=str(d["count"]), fill=C["cyan"], font=("Segoe UI", 8))

    def _build_ring(self, parent, rate):
        ctk.CTkLabel(parent, text="Attendance Rate", font=F["sm"],
                     text_color=C["txt"]).pack(pady=(14, 4))

        canvas = tk.Canvas(parent, width=140, height=140,
                           bg=C["card"], highlightthickness=0)
        canvas.pack()

        cx = cy = 70
        r = 55
        extent = (rate / 100) * 360
        canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                           outline=C["border2"], width=10)
        canvas.create_arc(cx - r, cy - r, cx + r, cy + r,
                          start=90, extent=-extent,
                          outline=C["green"], width=10, style="arc")
        canvas.create_text(cx, cy, text=f"{rate:.1f}%",
                           fill=C["txt"], font=F["num2"])

        ctk.CTkLabel(parent, text=f"Target: 90.0%  |  Status: On Track",
                     font=F["xxs"], text_color=C["green"]).pack(pady=(4, 14))

    def _build_camera_grid(self, parent):
        ctk.CTkLabel(parent, text="Camera Network", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 6))
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="x", padx=10, pady=(0, 10))
        cams = [
            ("CAM-01", "online"), ("CAM-02", "online"), ("CAM-03", "online"),
            ("CAM-04", "online"), ("CAM-05", "online"), ("CAM-06", "online"),
            ("CAM-07", "online"), ("CAM-08", "online"), ("CAM-09", "offline"),
            ("CAM-10", "online"), ("CAM-11", "online"), ("CAM-12", "online"),
        ]
        for i, (name, status) in enumerate(cams):
            col = i % 4
            row_n = i // 4
            grid.columnconfigure(col, weight=1)
            color = C["green"] if status == "online" else C["red"]
            cell = ctk.CTkFrame(grid, fg_color=C["bg3"],
                                corner_radius=6, border_width=1,
                                border_color=color)
            cell.grid(row=row_n, column=col, padx=3, pady=3, sticky="nsew")
            ctk.CTkLabel(cell, text="●", font=F["xxs"],
                         text_color=color).pack(side="left", padx=6, pady=5)
            ctk.CTkLabel(cell, text=name, font=F["xxs"],
                         text_color=C["txt2"]).pack(side="left")

    def _build_recognition_log(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        panel.grid(row=0, column=1, padx=(8, 0), sticky="nsew")

        hdr = ctk.CTkFrame(panel, fg_color="transparent")
        hdr.pack(fill="x", padx=16, pady=(14, 6))
        ctk.CTkLabel(hdr, text="Recent Recognitions", font=F["sm"],
                     text_color=C["txt"]).pack(side="left")
        LiveBadge(hdr, label="● LIVE", color=C["cyan"]).pack(side="right")

        self._rec_box = ctk.CTkScrollableFrame(panel, fg_color="transparent",
                                               scrollbar_button_color=C["border"])
        self._rec_box.pack(fill="both", expand=True, padx=6, pady=(0, 6))

        recs = get_recent_recognitions(12)
        self._rec_rows = []
        for rec in recs:
            self._add_rec_row(rec)

    def _add_rec_row(self, rec):
        name = rec.get("full_name") or rec.get("student_id", "Unknown")
        conf = float(rec.get("confidence", 0))
        ts = str(rec.get("timestamp", ""))[-8:] if rec.get("timestamp") else "--:--:--"
        col = C["green"] if conf >= 90 else C["orange"]

        row = ctk.CTkFrame(self._rec_box, fg_color=C["bg3"],
                           corner_radius=6, border_width=1,
                           border_color=C["border"])
        row.pack(fill="x", pady=2, padx=2)
        ctk.CTkLabel(row, text="◉", font=F["xxs"],
                     text_color=col).pack(side="left", padx=8, pady=5)
        ctk.CTkLabel(row, text=name[:22], font=F["xxs"],
                     text_color=C["txt"]).pack(side="left")
        ctk.CTkLabel(row, text=f"{conf:.1f}%", font=F["xxs"],
                     text_color=col).pack(side="right", padx=6)
        ctk.CTkLabel(row, text=ts, font=("Consolas", 9),
                     text_color=C["txt3"]).pack(side="right", padx=4)
        self._rec_rows.append(row)
        if len(self._rec_rows) > 15:
            oldest = self._rec_rows.pop(0)
            oldest.destroy()

    def _seed_feed(self):
        events = [
            ("◉ Alejandro Garcia verified — CAM-01", C["green"], "●"),
            ("◉ Sofia Martinez verified — CAM-03", C["green"], "●"),
            ("◬ Late arrival: Carlos Lopez — CAM-02", C["orange"], "◬"),
            ("◉ Isabella Chen verified — CAM-05", C["green"], "●"),
            ("◈ AI model recalibrated — confidence 97.3%", C["blue"], "◈"),
            ("◉ 47 students processed last scan", C["cyan"], "◎"),
            ("◬ Attendance threshold alert: Group B", C["orange"], "◬"),
            ("◉ Miguel Torres verified — CAM-04", C["green"], "●"),
        ]
        for text, color, icon in events:
            self._feed.add_event(text, color, icon)

    def _start_live_updates(self):
        self._update_live()

    def _update_live(self):
        names = [
            "Alejandro Garcia","Sofia Martinez","Carlos Lopez",
            "Valentina Ruiz","Miguel Torres","Isabella Chen",
            "Diego Morales","Camila Reyes","Andres Silva","Maria Flores",
        ]
        name = random.choice(names)
        conf = round(random.uniform(91, 99.8), 1)
        col = C["green"] if conf >= 93 else C["cyan"]
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self._feed.add_event(
            f"{name} verified  [{conf}%]  {ts}", col, "◉"
        )
        # New synthetic rec row
        self._add_rec_row({
            "full_name": name,
            "confidence": conf,
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "student_id": "DEMO",
        })
        delay = random.randint(3500, 7000)
        self.after(delay, self._update_live)
