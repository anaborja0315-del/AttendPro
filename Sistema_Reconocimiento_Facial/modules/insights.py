"""AI Insights module."""
import tkinter as tk
import customtkinter as ctk
import random
import math
from config import C, F
from ui.components import SectionHeader, LiveBadge, PulseIndicator

try:
    import matplotlib
    matplotlib.use("TkAgg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    import numpy as np
    HAS_MPL = True
except Exception:
    HAS_MPL = False


class InsightsPage(ctk.CTkFrame):

    def __init__(self, master, **kw):
        super().__init__(master, fg_color=C["bg"], **kw)
        self._phase = 0
        self._build()
        self._animate_progress()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=28, pady=(22, 14))
        SectionHeader(hdr, "AI Insights", "Machine learning analytics and predictions", "◎").pack(side="left")
        ctk.CTkFrame(hdr, fg_color=C["purple"] + "33",
                      corner_radius=8, border_width=1,
                      border_color=C["purple"]).pack(side="right")

        # Model info banner
        banner = ctk.CTkFrame(self, fg_color=C["card"],
                               corner_radius=0, border_width=0)
        banner.pack(fill="x", padx=0, pady=(0, 0))
        inner = ctk.CTkFrame(banner, fg_color="transparent")
        inner.pack(fill="x", padx=24, pady=10)
        ctk.CTkLabel(inner, text="◎  AI MODEL: FaceNet v3.2  |  Accuracy: 97.3%  |  "
                                  "Training data: 2.8M faces  |  Last calibration: 2026-05-19  |  "
                                  "Status: OPTIMAL",
                     font=("Consolas", 10), text_color=C["cyan"]).pack(side="left")
        LiveBadge(inner, label="● AI ACTIVE", color=C["green"]).pack(side="right")

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                         scrollbar_button_color=C["border"])
        scroll.pack(fill="both", expand=True, padx=24, pady=(10, 16))

        # Row 1: Predictions
        ctk.CTkLabel(scroll, text="Attendance Predictions", font=F["md"],
                     text_color=C["txt"]).pack(anchor="w", pady=(0, 8))
        self._build_predictions(scroll)

        # Row 2: Model performance
        ctk.CTkLabel(scroll, text="Model Performance", font=F["md"],
                     text_color=C["txt"]).pack(anchor="w", pady=(16, 8))
        self._build_model_perf(scroll)

        # Row 3: Risk analysis
        ctk.CTkLabel(scroll, text="Risk Analysis", font=F["md"],
                     text_color=C["txt"]).pack(anchor="w", pady=(16, 8))
        self._build_risk(scroll)

        # Row 4: Prediction chart
        ctk.CTkLabel(scroll, text="7-Day Forecast", font=F["md"],
                     text_color=C["txt"]).pack(anchor="w", pady=(16, 8))
        if HAS_MPL:
            self._build_forecast_chart(scroll)

    def _build_predictions(self, parent):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=(0, 4))
        for i in range(3):
            row.columnconfigure(i, weight=1)

        preds = [
            ("Tomorrow's Attendance", "789", "students expected",
             C["cyan"], "High confidence: 94.2%", "+3.4% vs today"),
            ("Weekly Projection",     "3,847", "total week attendance",
             C["green"], "Confidence: 91.8%", "On target"),
            ("At-Risk Students",      "23", "below 80% threshold",
             C["orange"], "AI early warning", "Intervention recommended"),
        ]

        for col, (title, val, sub, color, conf, note) in enumerate(preds):
            card = ctk.CTkFrame(row, fg_color=C["card"],
                                corner_radius=14, border_width=1,
                                border_color=color + "44")
            card.grid(row=0, column=col, padx=5, sticky="nsew")

            # Gradient top bar
            bar = tk.Canvas(card, height=3, bg=C["card"], highlightthickness=0)
            bar.pack(fill="x")
            bar.after(10, lambda b=bar, c=color: b.create_line(0, 1, 500, 1, fill=c, width=3))

            ctk.CTkLabel(card, text=title, font=F["xxs"],
                         text_color=C["txt2"]).pack(anchor="w", padx=14, pady=(10, 2))
            ctk.CTkLabel(card, text=val, font=F["num2"],
                         text_color=color).pack(anchor="w", padx=14)
            ctk.CTkLabel(card, text=sub, font=F["xxs"],
                         text_color=C["txt3"]).pack(anchor="w", padx=14)
            ctk.CTkLabel(card, text=conf, font=F["xxs"],
                         text_color=color).pack(anchor="w", padx=14, pady=(4, 0))
            ctk.CTkLabel(card, text=note, font=F["xxs"],
                         text_color=C["txt2"]).pack(anchor="w", padx=14, pady=(0, 12))

    def _build_model_perf(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        panel.pack(fill="x", pady=(0, 4))

        row = ctk.CTkFrame(panel, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(14, 14))
        for i in range(4):
            row.columnconfigure(i, weight=1)

        metrics = [
            ("True Positive Rate",  "99.1%", C["green"]),
            ("False Positive Rate", "0.9%",  C["orange"]),
            ("Precision",           "98.7%", C["cyan"]),
            ("F1 Score",            "98.9%", C["blue"]),
            ("AUC-ROC",             "0.997", C["purple"]),
            ("Liveness Accuracy",   "99.4%", C["teal"]),
            ("Avg Inference",       "340ms", C["yellow"]),
            ("GPU Utilization",     "34%",   C["green"]),
        ]

        self._perf_bars = []
        for i, (label, val, col) in enumerate(metrics):
            cell = ctk.CTkFrame(row, fg_color=C["bg3"],
                                corner_radius=8, border_width=1,
                                border_color=C["border"])
            cell.grid(row=i // 4, column=i % 4, padx=4, pady=4, sticky="nsew")
            ctk.CTkLabel(cell, text=label, font=F["xxs"],
                         text_color=C["txt3"]).pack(pady=(8, 0))
            ctk.CTkLabel(cell, text=val, font=F["sm"],
                         text_color=col).pack()
            pct = float(val.strip("%")) / 100 if "%" in val else 0.85
            pb = ctk.CTkProgressBar(cell, height=4, corner_radius=2,
                                     progress_color=col, fg_color=C["border"])
            pb.pack(fill="x", padx=10, pady=(2, 8))
            pb.set(min(pct, 1.0))

    def _build_risk(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        panel.pack(fill="x", pady=(0, 4))
        panel.columnconfigure(0, weight=1)
        panel.columnconfigure(1, weight=1)

        # At-risk students
        left = ctk.CTkFrame(panel, fg_color="transparent")
        left.grid(row=0, column=0, padx=16, pady=(14, 14), sticky="nsew")
        ctk.CTkLabel(left, text="At-Risk Students (< 80% attendance)",
                     font=F["sm"], text_color=C["txt"]).pack(anchor="w", pady=(0, 8))

        risk_students = [
            ("CS20220034", "Roberto Jimenez",  72.3, C["red"]),
            ("SE20210019", "Paola Gutierrez",  76.8, C["orange"]),
            ("DS20230041", "Victor Castillo",  78.1, C["orange"]),
            ("CYB20210028","Ana Moreno",        79.4, C["orange"]),
            ("EE20220015", "Sergio Herrera",   65.2, C["red"]),
        ]
        for sid, name, pct, col in risk_students:
            r = ctk.CTkFrame(left, fg_color=C["bg3"],
                             corner_radius=8, border_width=1,
                             border_color=col + "44")
            r.pack(fill="x", pady=2)
            ctk.CTkLabel(r, text="◬", font=F["xs"],
                         text_color=col).pack(side="left", padx=8, pady=6)
            ctk.CTkLabel(r, text=name, font=F["xxs"],
                         text_color=C["txt"]).pack(side="left")
            ctk.CTkLabel(r, text=f"{pct}%", font=F["xxs"],
                         text_color=col).pack(side="right", padx=12)

        # Right: AI suggestions
        right = ctk.CTkFrame(panel, fg_color="transparent")
        right.grid(row=0, column=1, padx=(0, 16), pady=(14, 14), sticky="nsew")
        ctk.CTkLabel(right, text="AI Action Recommendations",
                     font=F["sm"], text_color=C["txt"]).pack(anchor="w", pady=(0, 8))

        actions = [
            (C["orange"], "Send automated attendance warning email"),
            (C["blue"],   "Schedule tutor meeting for at-risk group"),
            (C["green"],  "Enable push notifications for missed classes"),
            (C["cyan"],   "Generate parent/guardian report"),
            (C["purple"], "Flag for academic counseling review"),
        ]
        for col, text in actions:
            r = ctk.CTkFrame(right, fg_color=C["bg3"],
                             corner_radius=8, border_width=1,
                             border_color=C["border"])
            r.pack(fill="x", pady=2)
            ctk.CTkLabel(r, text="►", font=F["xxs"],
                         text_color=col).pack(side="left", padx=8, pady=6)
            ctk.CTkLabel(r, text=text, font=F["xxs"],
                         text_color=C["txt2"]).pack(side="left")

    def _build_forecast_chart(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        panel.pack(fill="x", pady=(0, 4))

        import datetime
        today = datetime.date.today()
        days_labels = [(today + datetime.timedelta(days=i)).strftime("%a %d")
                       for i in range(-3, 8)]
        actual = [742, 758, 763, None, None, None, None, None, None, None, None]
        predicted = [None, None, 763, 771, 789, 782, 795, 778, 801, 790, 808]

        fig, ax = plt.subplots(figsize=(10, 2.8))
        fig.patch.set_facecolor(C["card"])
        ax.set_facecolor(C["card"])
        ax.tick_params(colors=C["txt2"], labelsize=8)
        for sp in ax.spines.values():
            sp.set_color(C["border"])

        x = np.arange(len(days_labels))
        # Actual line
        act_vals = [v if v is not None else float("nan") for v in actual]
        ax.plot(x, act_vals, color=C["cyan"], linewidth=2.5,
                marker="o", markersize=5, label="Actual")
        # Prediction
        pred_vals = [v if v is not None else float("nan") for v in predicted]
        ax.plot(x, pred_vals, color=C["purple"], linewidth=2,
                linestyle="--", marker="s", markersize=4, label="AI Forecast")
        # Today vertical line
        ax.axvline(x=2, color=C["orange"], linewidth=1, linestyle=":", alpha=0.8, label="Today")
        # Confidence band
        upper = [v * 1.03 if v else float("nan") for v in pred_vals]
        lower = [v * 0.97 if v else float("nan") for v in pred_vals]
        ax.fill_between(x, lower, upper, alpha=0.12, color=C["purple"])

        ax.set_xticks(x)
        ax.set_xticklabels(days_labels, fontsize=7, color=C["txt2"])
        ax.set_ylim(680, 850)
        ax.grid(axis="y", color=C["border"], linestyle="--", alpha=0.4)
        ax.legend(facecolor=C["card"], labelcolor=C["txt2"], fontsize=8, loc="upper left")

        fig.tight_layout(pad=0.8)
        canvas = FigureCanvasTkAgg(fig, master=panel)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="x", padx=10, pady=(8, 10))

    def _animate_progress(self):
        self._phase += 0.05
        self.after(100, self._animate_progress)
