"""Smart Alerts module."""
import tkinter as tk
import customtkinter as ctk
import datetime
from config import C, F
from database.db_manager import get_alerts, mark_alert_read
from ui.components import SectionHeader


SEVERITY_COLORS = {
    "error":   C["red"],
    "warning": C["orange"],
    "info":    C["blue"],
    "success": C["green"],
}

SEVERITY_ICONS = {
    "error":   "◬",
    "warning": "◬",
    "info":    "◈",
    "success": "◉",
}


class AlertsPage(ctk.CTkFrame):

    def __init__(self, master, **kw):
        super().__init__(master, fg_color=C["bg"], **kw)
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=28, pady=(22, 14))
        SectionHeader(hdr, "Smart Alerts", "AI-generated system notifications", "◬").pack(side="left")

        # Controls
        ctrl = ctk.CTkFrame(self, fg_color="transparent")
        ctrl.pack(fill="x", padx=24, pady=(0, 10))
        ctk.CTkButton(ctrl, text="+ Add Test Alert",
                      fg_color=C["card2"], border_width=1, border_color=C["border"],
                      hover_color=C["bg3"], text_color=C["txt2"],
                      corner_radius=8, height=32, font=F["xs"],
                      command=self._add_test).pack(side="left")
        ctk.CTkButton(ctrl, text="Mark All Read",
                      fg_color=C["card2"], border_width=1, border_color=C["border"],
                      hover_color=C["bg3"], text_color=C["txt2"],
                      corner_radius=8, height=32, font=F["xs"],
                      command=self._mark_all_read).pack(side="left", padx=8)

        self._count_lbl = ctk.CTkLabel(ctrl, text="", font=F["xs"],
                                        text_color=C["txt2"])
        self._count_lbl.pack(side="right")

        # Content
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        content.columnconfigure(0, weight=2)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        # Alert list
        list_panel = ctk.CTkFrame(content, fg_color=C["card"],
                                   corner_radius=16, border_width=1,
                                   border_color=C["border"])
        list_panel.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        ctk.CTkLabel(list_panel, text="Active Alerts", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 6))

        self._alert_scroll = ctk.CTkScrollableFrame(
            list_panel, fg_color="transparent",
            scrollbar_button_color=C["border"],
        )
        self._alert_scroll.pack(fill="both", expand=True, padx=6, pady=(0, 6))

        # Right panel – AI Recommendations
        right = ctk.CTkFrame(content, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")

        self._build_ai_recs(right)
        self._build_stats_panel(right)

        self._load_alerts()

    def _load_alerts(self):
        for w in self._alert_scroll.winfo_children():
            w.destroy()

        alerts = get_alerts()
        self._count_lbl.configure(
            text=f"{len([a for a in alerts if not a['is_read']])} unread  •  {len(alerts)} total"
        )

        for alert in alerts:
            self._render_alert(alert)

    def _render_alert(self, alert):
        sev = alert.get("severity", "info")
        col = SEVERITY_COLORS.get(sev, C["blue"])
        icon = SEVERITY_ICONS.get(sev, "◈")
        is_read = bool(alert.get("is_read"))
        bg = C["card2"] if is_read else C["bg3"]
        border = C["border"] if is_read else col + "55"

        card = ctk.CTkFrame(self._alert_scroll, fg_color=bg,
                             corner_radius=10, border_width=1,
                             border_color=border)
        card.pack(fill="x", pady=4, padx=4)

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=(10, 4))

        sev_badge = ctk.CTkFrame(top, fg_color=col + "22",
                                  corner_radius=6, border_width=1,
                                  border_color=col)
        sev_badge.pack(side="left")
        ctk.CTkLabel(sev_badge, text=f"{icon} {sev.upper()}", font=F["xxs"],
                     text_color=col).pack(padx=8, pady=2)

        if not is_read:
            ctk.CTkLabel(top, text="● NEW", font=F["xxs"],
                         text_color=C["cyan"]).pack(side="left", padx=8)

        ts = alert.get("created_at", "")[:16]
        ctk.CTkLabel(top, text=ts, font=("Consolas", 9),
                     text_color=C["txt3"]).pack(side="right")

        ctk.CTkLabel(card, text=alert.get("title", ""), font=F["xs"],
                     text_color=C["txt"]).pack(anchor="w", padx=12, pady=(0, 2))
        ctk.CTkLabel(card, text=alert.get("message", ""), font=F["xxs"],
                     text_color=C["txt2"], wraplength=420,
                     justify="left").pack(anchor="w", padx=12)

        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(fill="x", padx=12, pady=(6, 10))
        ctk.CTkButton(btn_row, text="Mark Read", width=90, height=26,
                      fg_color=col + "22", text_color=col,
                      hover_color=col + "33", border_width=1, border_color=col,
                      corner_radius=6, font=F["xxs"],
                      command=lambda a=alert: self._mark_read(a["id"])).pack(side="left")
        ctk.CTkButton(btn_row, text="Dismiss", width=80, height=26,
                      fg_color=C["card"], text_color=C["txt2"],
                      hover_color=C["bg3"], border_width=1, border_color=C["border"],
                      corner_radius=6, font=F["xxs"]).pack(side="left", padx=6)

    def _mark_read(self, alert_id):
        mark_alert_read(alert_id)
        self._load_alerts()

    def _mark_all_read(self):
        for alert in get_alerts(unread_only=True):
            mark_alert_read(alert["id"])
        self._load_alerts()

    def _add_test(self):
        import random
        from database.db_manager import get_conn
        conn = get_conn()
        c = conn.cursor()
        sev = random.choice(["info", "warning", "error"])
        c.execute(
            "INSERT INTO alerts (type,title,message,severity) VALUES (?,?,?,?)",
            (sev, f"Test Alert {random.randint(100,999)}",
             "This is a system-generated test notification.", sev),
        )
        conn.commit()
        conn.close()
        self._load_alerts()

    def _build_ai_recs(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        panel.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(panel, text="AI Recommendations", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 8))

        recs = [
            (C["orange"], "Schedule reminder for Group B — attendance 78%"),
            (C["blue"],   "Enable auto-notification for late arrivals"),
            (C["green"],  "Computer Science group on track (94.2%)"),
            (C["cyan"],   "Peak hours: 08:00–09:00 — consider extra cameras"),
            (C["purple"], "Data Science attendance improving +6.3% this week"),
        ]

        for col, text in recs:
            row = ctk.CTkFrame(panel, fg_color=C["bg3"],
                               corner_radius=8, border_width=1,
                               border_color=C["border"])
            row.pack(fill="x", padx=12, pady=3)
            ctk.CTkLabel(row, text="►", font=F["xxs"],
                         text_color=col).pack(side="left", padx=8, pady=7)
            ctk.CTkLabel(row, text=text, font=F["xxs"],
                         text_color=C["txt2"], wraplength=200,
                         justify="left").pack(side="left", pady=4)

        ctk.CTkLabel(panel, text="").pack(pady=4)

    def _build_stats_panel(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        panel.pack(fill="both", expand=True)
        ctk.CTkLabel(panel, text="Alert Statistics", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 8))

        for label, val, col in [
            ("Total This Month", "47", C["blue"]),
            ("Critical",         "3",  C["red"]),
            ("Warnings",         "18", C["orange"]),
            ("Info",             "26", C["cyan"]),
            ("Resolved",         "44", C["green"]),
            ("Avg Response",     "12m", C["purple"]),
        ]:
            row = ctk.CTkFrame(panel, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=2)
            ctk.CTkLabel(row, text=label, font=F["xxs"],
                         text_color=C["txt2"]).pack(side="left")
            ctk.CTkLabel(row, text=val, font=F["xs"],
                         text_color=col).pack(side="right")
