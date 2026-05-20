"""Analytics module with charts."""
import tkinter as tk
import customtkinter as ctk
import random
import datetime
import math
from config import C, F
from database.db_manager import get_weekly_attendance, get_program_stats
from ui.components import SectionHeader

try:
    import matplotlib
    matplotlib.use("TkAgg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    import numpy as np
    HAS_MPL = True
except Exception:
    HAS_MPL = False


def _mpl_style(fig, axes):
    """Apply dark theme to matplotlib figures."""
    fig.patch.set_facecolor(C["card"])
    for ax in (axes if hasattr(axes, "__iter__") else [axes]):
        ax.set_facecolor(C["card"])
        ax.tick_params(colors=C["txt2"], labelsize=8)
        for spine in ax.spines.values():
            spine.set_color(C["border"])
        ax.xaxis.label.set_color(C["txt2"])
        ax.yaxis.label.set_color(C["txt2"])
        ax.title.set_color(C["txt"])


class AnalyticsPage(ctk.CTkFrame):

    def __init__(self, master, **kw):
        super().__init__(master, fg_color=C["bg"], **kw)
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=28, pady=(22, 14))
        SectionHeader(hdr, "Analytics", "AI-powered attendance insights and trends", "◈").pack(side="left")

        # Time range selector
        tr = ctk.CTkFrame(hdr, fg_color="transparent")
        tr.pack(side="right")
        for label, active in [("7D", True), ("30D", False), ("90D", False), ("1Y", False)]:
            fg = C["blue"] if active else C["card2"]
            tc = C["bg"] if active else C["txt2"]
            ctk.CTkButton(tr, text=label, width=46, height=28,
                          fg_color=fg, text_color=tc, hover_color=C["sidebar_act"],
                          corner_radius=8, font=F["xxs"]).pack(side="left", padx=2)

        # Scrollable content
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                         scrollbar_button_color=C["border"])
        scroll.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        # Row 1: KPI cards
        self._build_kpi_row(scroll)

        # Row 2: Charts
        self._build_charts_row(scroll)

        # Row 3: Program breakdown + hourly
        self._build_bottom_row(scroll)

    def _build_kpi_row(self, parent):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=(0, 14))
        for i in range(4):
            row.columnconfigure(i, weight=1)

        kpis = [
            ("Avg Daily Attendance", "763", "students/day",  C["blue"],   "+8.3% vs last week"),
            ("Peak Hour",            "08:30","AM",            C["cyan"],   "Most registrations"),
            ("Recognition Rate",     "97.3", "%",             C["green"],  "+0.4% improvement"),
            ("Absent Students",      "84",   "today",         C["orange"], "-12 vs yesterday"),
        ]
        for col, (title, val, unit, color, sub) in enumerate(kpis):
            panel = ctk.CTkFrame(row, fg_color=C["card"],
                                  corner_radius=14, border_width=1,
                                  border_color=C["border"])
            panel.grid(row=0, column=col, padx=5, sticky="nsew")
            ctk.CTkLabel(panel, text=title, font=F["xxs"],
                         text_color=C["txt2"]).pack(anchor="w", padx=14, pady=(12, 2))
            ctk.CTkLabel(panel, text=val, font=F["num2"],
                         text_color=color).pack(anchor="w", padx=14)
            ctk.CTkLabel(panel, text=f"{unit}  •  {sub}", font=F["xxs"],
                         text_color=C["txt3"]).pack(anchor="w", padx=14, pady=(0, 12))

    def _build_charts_row(self, parent):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=(0, 14))
        row.columnconfigure(0, weight=3)
        row.columnconfigure(1, weight=2)

        # Line chart – 30-day trend
        left = ctk.CTkFrame(row, fg_color=C["card"],
                             corner_radius=16, border_width=1,
                             border_color=C["border"])
        left.grid(row=0, column=0, padx=(0, 8), sticky="nsew")
        ctk.CTkLabel(left, text="30-Day Attendance Trend", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 4))
        if HAS_MPL:
            self._build_trend_chart(left)
        else:
            ctk.CTkLabel(left, text="Install matplotlib for charts",
                         font=F["xs"], text_color=C["txt3"]).pack(pady=40)

        # Donut chart – status breakdown
        right = ctk.CTkFrame(row, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        right.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(right, text="Attendance Status", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 4))
        if HAS_MPL:
            self._build_donut_chart(right)
        else:
            self._build_fallback_donut(right)

    def _build_trend_chart(self, parent):
        days = 30
        today = datetime.date.today()
        dates = [today - datetime.timedelta(days=i) for i in range(days - 1, -1, -1)]
        base = 720
        vals = [max(550, min(847, base + random.randint(-40, 40) +
                              int(30 * math.sin(i * 0.4))))
                for i in range(days)]

        fig, ax = plt.subplots(figsize=(6.5, 2.8))
        _mpl_style(fig, ax)

        x = np.arange(days)
        ax.fill_between(x, vals, alpha=0.2, color=C["cyan"])
        ax.plot(x, vals, color=C["cyan"], linewidth=2)

        # Target line
        ax.axhline(y=760, color=C["green"], linewidth=1,
                   linestyle="--", alpha=0.7, label="Target")

        # X ticks every 5 days
        tick_positions = list(range(0, days, 5))
        ax.set_xticks(tick_positions)
        ax.set_xticklabels([dates[i].strftime("%d/%m") for i in tick_positions],
                           fontsize=8, color=C["txt2"])
        ax.set_ylim(500, 870)
        ax.grid(axis="y", color=C["border"], linestyle="--", alpha=0.4)
        ax.legend(facecolor=C["card"], labelcolor=C["txt2"], fontsize=8)
        for spine in ax.spines.values():
            spine.set_visible(False)

        fig.tight_layout(pad=0.8)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="x", padx=10, pady=(0, 10))

    def _build_donut_chart(self, parent):
        sizes = [90.1, 7.8, 2.1]
        labels = ["Present", "Absent", "Late"]
        colors = [C["green"], C["red"], C["orange"]]

        fig, ax = plt.subplots(figsize=(3.2, 2.8))
        _mpl_style(fig, ax)

        wedges, texts, autotexts = ax.pie(
            sizes, labels=None, colors=colors,
            autopct="%1.1f%%", pctdistance=0.75,
            wedgeprops={"width": 0.5, "edgecolor": C["card"], "linewidth": 2},
            startangle=90,
        )
        for at in autotexts:
            at.set_color(C["txt"])
            at.set_fontsize(8)

        ax.legend(
            [mpatches.Patch(color=c) for c in colors], labels,
            loc="lower center", ncol=3, framealpha=0,
            labelcolor=C["txt2"], fontsize=8,
        )
        fig.tight_layout(pad=0.5)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(padx=10, pady=(0, 10))

    def _build_fallback_donut(self, parent):
        canvas = tk.Canvas(parent, width=200, height=180,
                           bg=C["card"], highlightthickness=0)
        canvas.pack(pady=20)
        cx, cy, r = 100, 90, 65
        segments = [(90.1, C["green"]), (7.8, C["red"]), (2.1, C["orange"])]
        start = 90
        for pct, col in segments:
            extent = pct / 100 * 360
            canvas.create_arc(cx - r, cy - r, cx + r, cy + r,
                              start=start, extent=extent,
                              fill=col, outline=C["card"], width=2)
            start += extent
        # Donut hole
        canvas.create_oval(cx - r * 0.5, cy - r * 0.5,
                           cx + r * 0.5, cy + r * 0.5,
                           fill=C["card"], outline="")
        canvas.create_text(cx, cy, text="90.1%", fill=C["txt"],
                           font=F["sm"])

    def _build_bottom_row(self, parent):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=(0, 14))
        row.columnconfigure(0, weight=1)
        row.columnconfigure(1, weight=1)

        # Program breakdown
        left = ctk.CTkFrame(row, fg_color=C["card"],
                             corner_radius=16, border_width=1,
                             border_color=C["border"])
        left.grid(row=0, column=0, padx=(0, 8), sticky="nsew")
        ctk.CTkLabel(left, text="Attendance by Program", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 8))
        if HAS_MPL:
            self._build_program_chart(left)
        else:
            self._build_program_bars(left)

        # Hourly distribution
        right = ctk.CTkFrame(row, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        right.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(right, text="Hourly Entry Distribution", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 8))
        if HAS_MPL:
            self._build_hourly_chart(right)
        else:
            self._build_hourly_bars(right)

    def _build_program_chart(self, parent):
        programs = get_program_stats()
        if not programs:
            return
        labels = [p["program"][:12] for p in programs]
        vals = [p["total"] for p in programs]
        colors_list = [C["blue"], C["cyan"], C["purple"],
                       C["green"], C["orange"], C["teal"]]

        fig, ax = plt.subplots(figsize=(4, 2.6))
        _mpl_style(fig, ax)

        bars = ax.barh(labels, vals,
                       color=colors_list[:len(labels)],
                       edgecolor="none", height=0.6)
        ax.set_xlim(0, max(vals) * 1.2)
        ax.grid(axis="x", color=C["border"], linestyle="--", alpha=0.4)
        for bar, val in zip(bars, vals):
            ax.text(val + 1, bar.get_y() + bar.get_height() / 2,
                    str(val), va="center", color=C["txt2"], fontsize=8)
        for spine in ax.spines.values():
            spine.set_visible(False)

        fig.tight_layout(pad=0.8)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="x", padx=10, pady=(0, 10))

    def _build_program_bars(self, parent):
        programs = get_program_stats()
        if not programs:
            return
        max_val = max(p["total"] for p in programs) or 1
        for p in programs:
            row = ctk.CTkFrame(parent, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=3)
            ctk.CTkLabel(row, text=p["program"][:16], font=F["xxs"],
                         text_color=C["txt2"], width=130,
                         anchor="w").pack(side="left")
            bar = ctk.CTkProgressBar(row, height=8, corner_radius=4,
                                      progress_color=C["blue"],
                                      fg_color=C["border"])
            bar.pack(side="left", fill="x", expand=True, padx=(8, 8))
            bar.set(p["total"] / max_val)
            ctk.CTkLabel(row, text=str(p["total"]), font=F["xxs"],
                         text_color=C["cyan"], width=30).pack(side="right")

    def _build_hourly_chart(self, parent):
        hours = list(range(6, 21))
        # Realistic bell curve centered at 8am
        counts = [int(200 * math.exp(-((h - 8.5) ** 2) / 3) +
                      80 * math.exp(-((h - 13) ** 2) / 2) +
                      random.randint(-10, 10))
                  for h in hours]
        counts = [max(0, c) for c in counts]

        fig, ax = plt.subplots(figsize=(4, 2.6))
        _mpl_style(fig, ax)

        x = np.arange(len(hours))
        col_array = [C["cyan"] if v == max(counts) else C["blue"] for v in counts]
        ax.bar(x, counts, color=col_array, edgecolor="none", width=0.7)
        ax.set_xticks(x)
        ax.set_xticklabels([f"{h:02d}h" for h in hours], fontsize=7)
        ax.grid(axis="y", color=C["border"], linestyle="--", alpha=0.4)
        for spine in ax.spines.values():
            spine.set_visible(False)

        fig.tight_layout(pad=0.8)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="x", padx=10, pady=(0, 10))

    def _build_hourly_bars(self, parent):
        hours = list(range(7, 13))
        vals = [120, 210, 180, 95, 60, 30]
        max_v = max(vals)
        canvas = tk.Canvas(parent, height=140, bg=C["card"], highlightthickness=0)
        canvas.pack(fill="x", padx=16, pady=(0, 12))
        bw = 38
        gap = 6
        base_y = 120
        for i, (h, v) in enumerate(zip(hours, vals)):
            x0 = 10 + i * (bw + gap)
            bar_h = int(v / max_v * 90)
            canvas.create_rectangle(x0, base_y - bar_h, x0 + bw, base_y,
                                    fill=C["blue"], outline="")
            canvas.create_text(x0 + bw // 2, base_y + 10,
                               text=f"{h}h", fill=C["txt2"], font=("Segoe UI", 8))
