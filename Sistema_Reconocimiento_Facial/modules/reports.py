"""Reports module."""
import tkinter as tk
import customtkinter as ctk
import datetime
import random
from config import C, F
from ui.components import SectionHeader, GlowButton


class ReportsPage(ctk.CTkFrame):

    def __init__(self, master, **kw):
        super().__init__(master, fg_color=C["bg"], **kw)
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=28, pady=(22, 14))
        SectionHeader(hdr, "Reports", "Generate and export attendance reports", "◫").pack(side="left")

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                         scrollbar_button_color=C["border"])
        scroll.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        # Report templates
        ctk.CTkLabel(scroll, text="Report Templates", font=F["md"],
                     text_color=C["txt"]).pack(anchor="w", pady=(0, 10))

        templates = ctk.CTkFrame(scroll, fg_color="transparent")
        templates.pack(fill="x", pady=(0, 20))
        for i in range(3):
            templates.columnconfigure(i, weight=1)

        report_types = [
            ("◧ Daily Attendance", "Full attendance report\nfor a specific date",
             C["blue"], "Generate Daily"),
            ("◈ Weekly Summary", "Aggregated weekly\nattendance statistics",
             C["cyan"], "Generate Weekly"),
            ("◎ Monthly Report", "Monthly breakdown by\nstudent and program",
             C["green"], "Generate Monthly"),
            ("◬ Absence Report", "List all absences and\nlate arrivals",
             C["orange"], "Generate Report"),
            ("◈ AI Analytics", "AI-powered insights\nand predictions",
             C["purple"], "Generate Analysis"),
            ("◫ Custom Range", "Define custom date\nrange and filters",
             C["teal"], "Configure"),
        ]

        for i, (title, desc, col, btn_text) in enumerate(report_types):
            card = ctk.CTkFrame(templates, fg_color=C["card"],
                                corner_radius=14, border_width=1,
                                border_color=C["border"])
            card.grid(row=i // 3, column=i % 3, padx=6, pady=6, sticky="nsew")

            ctk.CTkLabel(card, text=title, font=F["sm"],
                         text_color=col).pack(anchor="w", padx=16, pady=(14, 4))
            ctk.CTkLabel(card, text=desc, font=F["xxs"],
                         text_color=C["txt2"], justify="left").pack(anchor="w", padx=16)
            ctk.CTkButton(card, text=btn_text,
                          fg_color=col + "22", text_color=col,
                          hover_color=col + "33", border_width=1, border_color=col,
                          corner_radius=8, height=32, font=F["xs"],
                          command=lambda t=title: self._generate(t)).pack(
                fill="x", padx=16, pady=(10, 14))

        # Custom report builder
        ctk.CTkLabel(scroll, text="Custom Report Builder", font=F["md"],
                     text_color=C["txt"]).pack(anchor="w", pady=(10, 10))

        builder = ctk.CTkFrame(scroll, fg_color=C["card"],
                                corner_radius=16, border_width=1,
                                border_color=C["border"])
        builder.pack(fill="x", pady=(0, 16))
        self._build_custom_builder(builder)

        # Recent exports
        ctk.CTkLabel(scroll, text="Recent Exports", font=F["md"],
                     text_color=C["txt"]).pack(anchor="w", pady=(10, 10))
        self._build_recent_exports(scroll)

    def _build_custom_builder(self, parent):
        ctk.CTkLabel(parent, text="Configure Report Parameters", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 8))

        row1 = ctk.CTkFrame(parent, fg_color="transparent")
        row1.pack(fill="x", padx=16, pady=(0, 8))
        for i in range(4):
            row1.columnconfigure(i, weight=1)

        # Date from
        ctk.CTkLabel(row1, text="Date From", font=F["xxs"],
                     text_color=C["txt2"]).grid(row=0, column=0, sticky="w", pady=(0, 2))
        d_from = (datetime.date.today() - datetime.timedelta(days=30))
        e_from = ctk.CTkEntry(row1, fg_color=C["bg3"], border_color=C["border"],
                              text_color=C["txt"], height=34, font=F["xs"],
                              corner_radius=8)
        e_from.insert(0, str(d_from))
        e_from.grid(row=1, column=0, padx=(0, 8), sticky="ew")

        # Date to
        ctk.CTkLabel(row1, text="Date To", font=F["xxs"],
                     text_color=C["txt2"]).grid(row=0, column=1, sticky="w", pady=(0, 2))
        e_to = ctk.CTkEntry(row1, fg_color=C["bg3"], border_color=C["border"],
                            text_color=C["txt"], height=34, font=F["xs"],
                            corner_radius=8)
        e_to.insert(0, str(datetime.date.today()))
        e_to.grid(row=1, column=1, padx=(0, 8), sticky="ew")

        # Program
        ctk.CTkLabel(row1, text="Program", font=F["xxs"],
                     text_color=C["txt2"]).grid(row=0, column=2, sticky="w", pady=(0, 2))
        ctk.CTkOptionMenu(
            row1, values=["All Programs", "Computer Science",
                          "Software Engineering", "Data Science",
                          "Cybersecurity", "Electrical Engineering"],
            fg_color=C["bg3"], button_color=C["border"],
            button_hover_color=C["border2"], text_color=C["txt"],
            dropdown_fg_color=C["bg3"], height=34,
        ).grid(row=1, column=2, padx=(0, 8), sticky="ew")

        # Format
        ctk.CTkLabel(row1, text="Export Format", font=F["xxs"],
                     text_color=C["txt2"]).grid(row=0, column=3, sticky="w", pady=(0, 2))
        ctk.CTkOptionMenu(
            row1, values=["PDF Report", "Excel (.xlsx)", "CSV Data", "JSON"],
            fg_color=C["bg3"], button_color=C["border"],
            button_hover_color=C["border2"], text_color=C["txt"],
            dropdown_fg_color=C["bg3"], height=34,
        ).grid(row=1, column=3, sticky="ew")

        # Checkboxes
        opts_row = ctk.CTkFrame(parent, fg_color="transparent")
        opts_row.pack(fill="x", padx=16, pady=(0, 8))
        for label in ["Include charts", "Include AI summary",
                      "Include absent list", "Include signatures"]:
            ctk.CTkCheckBox(opts_row, text=label, font=F["xxs"],
                            text_color=C["txt2"],
                            fg_color=C["blue"], hover_color=C["cyan"],
                            checkmark_color=C["bg"]).pack(side="left", padx=(0, 16))

        # Generate button
        btn_row = ctk.CTkFrame(parent, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(0, 14))
        ctk.CTkButton(btn_row, text="◎  Generate Custom Report",
                      fg_color=C["blue"], hover_color="#0088dd",
                      corner_radius=10, height=38, font=F["sm"],
                      command=lambda: self._generate("Custom")).pack(side="left", padx=(0, 8))
        ctk.CTkButton(btn_row, text="↗  Schedule Report",
                      fg_color=C["card2"], border_width=1, border_color=C["border"],
                      hover_color=C["bg3"], text_color=C["txt2"],
                      corner_radius=10, height=38, font=F["xs"]).pack(side="left")

        self._gen_status = ctk.CTkLabel(parent, text="", font=F["xs"],
                                         text_color=C["txt3"])
        self._gen_status.pack(anchor="w", padx=16, pady=(0, 6))

    def _build_recent_exports(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        panel.pack(fill="x")

        cols = [("Report Name", 220), ("Type", 140), ("Date", 110),
                ("Size", 80), ("Format", 90), ("Status", 90)]
        hdr = ctk.CTkFrame(panel, fg_color=C["bg3"], corner_radius=8)
        hdr.pack(fill="x", padx=8, pady=(8, 2))
        for label, w in cols:
            ctk.CTkLabel(hdr, text=label, font=F["xxs"],
                         text_color=C["txt2"], width=w, anchor="w").pack(
                side="left", padx=6, pady=8)

        exports = [
            ("Daily_Report_2026-05-19", "Daily",   "2026-05-19", "248 KB", "PDF",   C["green"]),
            ("Weekly_Summary_W20",      "Weekly",  "2026-05-18", "1.2 MB", "Excel", C["green"]),
            ("Monthly_Report_Apr",      "Monthly", "2026-04-30", "3.8 MB", "PDF",   C["green"]),
            ("Absence_Report_May",      "Absence", "2026-05-15", "182 KB", "CSV",   C["green"]),
            ("AI_Analytics_Q2",         "Analytics","2026-04-15","5.1 MB", "PDF",   C["orange"]),
        ]

        body = ctk.CTkScrollableFrame(panel, fg_color="transparent",
                                       height=140, scrollbar_button_color=C["border"])
        body.pack(fill="x", padx=6, pady=(0, 8))

        for i, (name, rtype, date, size, fmt, status_col) in enumerate(exports):
            bg = C["card"] if i % 2 == 0 else C["card2"]
            row = ctk.CTkFrame(body, fg_color=bg, corner_radius=6)
            row.pack(fill="x", pady=1)
            for val, w, col in [
                (name,  220, C["txt"]),
                (rtype, 140, C["blue"]),
                (date,  110, C["txt2"]),
                (size,   80, C["txt3"]),
                (fmt,    90, C["cyan"]),
            ]:
                ctk.CTkLabel(row, text=val, font=F["xxs"],
                             text_color=col, width=w, anchor="w").pack(
                    side="left", padx=6, pady=6)
            ctk.CTkLabel(row, text="✓ Ready", font=F["xxs"],
                         text_color=status_col, width=90).pack(side="left", padx=6)

    def _generate(self, report_type):
        self._gen_status.configure(
            text=f"⟳  Generating {report_type} report...",
            text_color=C["cyan"],
        )
        self.after(1800, lambda: self._gen_status.configure(
            text=f"✓  Report generated successfully  —  report_{report_type.lower().replace(' ', '_')}.pdf",
            text_color=C["green"],
        ))
