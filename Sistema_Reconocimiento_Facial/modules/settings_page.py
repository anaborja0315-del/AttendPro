"""Settings module."""
import tkinter as tk
import customtkinter as ctk
from config import C, F, APP_NAME, APP_VERSION
from ui.components import SectionHeader


class SettingsPage(ctk.CTkFrame):

    def __init__(self, master, **kw):
        super().__init__(master, fg_color=C["bg"], **kw)
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=28, pady=(22, 14))
        SectionHeader(hdr, "Settings", "System configuration and preferences", "◉").pack(side="left")

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                         scrollbar_button_color=C["border"])
        scroll.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        scroll.columnconfigure(0, weight=1)
        scroll.columnconfigure(1, weight=1)

        # AI & Recognition
        self._section(scroll, "AI & Recognition", [
            ("Recognition Threshold", "slider", 0.93, C["blue"]),
            ("Liveness Detection",    "toggle", True,  C["green"]),
            ("Anti-Spoofing",         "toggle", True,  C["green"]),
            ("Multi-Face Detection",  "toggle", False, C["cyan"]),
            ("GPU Acceleration",      "toggle", True,  C["purple"]),
            ("Model Version",         "menu",   "FaceNet v3.2 (Recommended)", C["cyan"]),
        ], 0, 0)

        # Notifications
        self._section(scroll, "Notifications", [
            ("Email Alerts",          "toggle", True,  C["blue"]),
            ("SMS Notifications",     "toggle", False, C["orange"]),
            ("Push Notifications",    "toggle", True,  C["cyan"]),
            ("Alert Threshold (%)",   "slider", 0.80,  C["orange"]),
            ("Daily Digest",          "toggle", True,  C["green"]),
            ("Alert Severity Level",  "menu",   "Warning & Above", C["orange"]),
        ], 0, 1)

        # Camera
        self._section(scroll, "Camera Configuration", [
            ("Resolution",            "menu",   "1080p HD (Recommended)", C["cyan"]),
            ("Frame Rate (FPS)",      "slider", 0.50,  C["blue"]),
            ("Night Vision",          "toggle", False, C["purple"]),
            ("Auto Exposure",         "toggle", True,  C["green"]),
            ("Compression Quality",   "slider", 0.85,  C["cyan"]),
            ("Recording Buffer",      "toggle", True,  C["orange"]),
        ], 1, 0)

        # System
        self._section(scroll, "System", [
            ("Auto Backup",           "toggle", True,  C["green"]),
            ("Backup Interval",       "menu",   "Daily at 02:00 AM", C["blue"]),
            ("Data Retention (days)", "slider", 0.90,  C["teal"]),
            ("Performance Mode",      "menu",   "Balanced", C["cyan"]),
            ("Debug Logging",         "toggle", False, C["orange"]),
            ("API Access",            "toggle", True,  C["purple"]),
        ], 1, 1)

        # About
        about = ctk.CTkFrame(scroll, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        about.grid(row=2, column=0, columnspan=2, padx=0, pady=(14, 0), sticky="ew")
        ctk.CTkLabel(about, text="About AttendPro", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 8))
        row = ctk.CTkFrame(about, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(0, 14))
        for label, val in [
            ("Version", APP_VERSION), ("Build", "20260519-stable"),
            ("License", "Educational Edition"), ("Support", "support@attendpro.ai"),
        ]:
            cell = ctk.CTkFrame(row, fg_color=C["bg3"],
                                corner_radius=8, border_width=1,
                                border_color=C["border"])
            cell.pack(side="left", padx=(0, 8))
            ctk.CTkLabel(cell, text=label, font=F["xxs"],
                         text_color=C["txt3"]).pack(padx=12, pady=(6, 0))
            ctk.CTkLabel(cell, text=val, font=F["xs"],
                         text_color=C["blue"]).pack(padx=12, pady=(0, 6))

    def _section(self, parent, title, items, grid_row, grid_col):
        panel = ctk.CTkFrame(parent, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        panel.grid(row=grid_row, column=grid_col,
                   padx=(0 if grid_col == 1 else 0, 8 if grid_col == 0 else 0),
                   pady=(0, 10), sticky="nsew")
        ctk.CTkLabel(panel, text=title, font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 6))

        for label, widget_type, value, color in items:
            row = ctk.CTkFrame(panel, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=4)
            ctk.CTkLabel(row, text=label, font=F["xs"],
                         text_color=C["txt2"]).pack(side="left")

            if widget_type == "toggle":
                sw = ctk.CTkSwitch(row, text="", width=44,
                                   progress_color=color,
                                   button_color=C["txt"],
                                   button_hover_color=C["txt"])
                sw.pack(side="right")
                if value:
                    sw.select()
                else:
                    sw.deselect()

            elif widget_type == "slider":
                sl = ctk.CTkSlider(row, from_=0, to=1,
                                   progress_color=color,
                                   button_color=color,
                                   button_hover_color=color,
                                   fg_color=C["border"], width=130)
                sl.pack(side="right")
                sl.set(value)
                lbl = ctk.CTkLabel(row, text=f"{value * 100:.0f}%", font=F["xxs"],
                                   text_color=color, width=38)
                lbl.pack(side="right", padx=4)

            elif widget_type == "menu":
                ctk.CTkOptionMenu(
                    row, values=[value, "Option B", "Option C"],
                    fg_color=C["bg3"], button_color=C["border"],
                    button_hover_color=C["border2"], text_color=C["txt"],
                    dropdown_fg_color=C["bg3"], width=220, height=28,
                ).pack(side="right")

        # Save button
        ctk.CTkButton(panel, text="Save Changes",
                      fg_color=C["blue"], hover_color="#0088dd",
                      corner_radius=8, height=32, font=F["xs"],
                      command=lambda t=title: self._save(t)).pack(
            anchor="e", padx=16, pady=(6, 14))

    def _save(self, section):
        pass
