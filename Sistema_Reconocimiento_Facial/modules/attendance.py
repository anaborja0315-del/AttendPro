"""Attendance Records module."""
import tkinter as tk
import customtkinter as ctk
import datetime
from config import C, F
from database.db_manager import get_attendance_records, get_students
from ui.components import SectionHeader, LiveBadge


class AttendancePage(ctk.CTkFrame):

    def __init__(self, master, **kw):
        super().__init__(master, fg_color=C["bg"], **kw)
        self._all_records = []
        self._filtered = []
        self._build()
        self._load()

    def _build(self):
        # Header
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=28, pady=(22, 14))
        SectionHeader(hdr, "Attendance Records", "View and manage daily attendance logs", "◧").pack(side="left")

        # Filter bar
        filters = ctk.CTkFrame(self, fg_color=C["card"],
                                corner_radius=16, border_width=1,
                                border_color=C["border"])
        filters.pack(fill="x", padx=24, pady=(0, 10))

        row = ctk.CTkFrame(filters, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=10)

        # Date picker (manual input)
        ctk.CTkLabel(row, text="Date:", font=F["xxs"],
                     text_color=C["txt2"]).pack(side="left", padx=(0, 6))
        self._date_var = ctk.StringVar(value=str(datetime.date.today()))
        ctk.CTkEntry(row, textvariable=self._date_var,
                     width=120, fg_color=C["bg3"],
                     border_color=C["border"], text_color=C["txt"],
                     height=32, font=F["xs"],
                     corner_radius=8).pack(side="left", padx=(0, 12))

        ctk.CTkLabel(row, text="Status:", font=F["xxs"],
                     text_color=C["txt2"]).pack(side="left", padx=(0, 6))
        self._status_var = ctk.StringVar(value="All")
        ctk.CTkOptionMenu(
            row, values=["All", "Present", "Absent", "Late"],
            variable=self._status_var,
            fg_color=C["bg3"], button_color=C["border"],
            button_hover_color=C["border2"], text_color=C["txt"],
            dropdown_fg_color=C["bg3"], width=120, height=32,
        ).pack(side="left", padx=(0, 12))

        ctk.CTkLabel(row, text="Search:", font=F["xxs"],
                     text_color=C["txt2"]).pack(side="left", padx=(0, 6))
        self._search_var = ctk.StringVar()
        self._search_var.trace("w", lambda *_: self._apply_filter())
        ctk.CTkEntry(row, textvariable=self._search_var,
                     placeholder_text="Name or ID...",
                     width=160, fg_color=C["bg3"],
                     border_color=C["border"], text_color=C["txt"],
                     height=32, font=F["xs"],
                     corner_radius=8).pack(side="left", padx=(0, 12))

        ctk.CTkButton(row, text="Apply Filter",
                      fg_color=C["blue"], hover_color="#0088dd",
                      corner_radius=8, height=32, font=F["xs"],
                      command=self._load).pack(side="left", padx=(0, 8))

        ctk.CTkButton(row, text="↺ Reset",
                      fg_color=C["card2"], border_width=1,
                      border_color=C["border"],
                      hover_color=C["bg3"], text_color=C["txt2"],
                      corner_radius=8, height=32, font=F["xs"],
                      command=self._reset).pack(side="left")

        # Summary chips
        self._summary_row = ctk.CTkFrame(filters, fg_color="transparent")
        self._summary_row.pack(fill="x", padx=16, pady=(0, 10))

        # Table
        table_panel = ctk.CTkFrame(self, fg_color=C["card"],
                                    corner_radius=16, border_width=1,
                                    border_color=C["border"])
        table_panel.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        # Table header
        thead = ctk.CTkFrame(table_panel, fg_color=C["bg3"], corner_radius=8)
        thead.pack(fill="x", padx=8, pady=(8, 2))
        cols = [
            ("Student ID", 130), ("Full Name", 200), ("Program", 170),
            ("Date", 100), ("Time In", 90), ("Time Out", 90),
            ("Status", 90), ("Confidence", 100), ("Camera", 80),
        ]
        for label, w in cols:
            ctk.CTkLabel(thead, text=label, font=F["xxs"],
                         text_color=C["txt2"], width=w, anchor="w").pack(
                side="left", padx=6, pady=8)

        # Scrollable body
        self._tbody = ctk.CTkScrollableFrame(
            table_panel, fg_color="transparent",
            scrollbar_button_color=C["border"],
        )
        self._tbody.pack(fill="both", expand=True, padx=6, pady=(0, 8))
        self._row_widgets = []

    def _load(self):
        date_filter = self._date_var.get().strip() or None
        self._all_records = get_attendance_records(date_filter=date_filter, limit=200)
        self._apply_filter()
        self._update_summary()

    def _apply_filter(self):
        search = self._search_var.get().lower()
        status_f = self._status_var.get().lower()

        filtered = []
        for r in self._all_records:
            if search and search not in r.get("full_name", "").lower() \
                    and search not in r.get("student_id", "").lower():
                continue
            if status_f != "all" and r.get("status", "").lower() != status_f:
                continue
            filtered.append(r)

        self._filtered = filtered
        self._render_rows()
        self._update_summary()

    def _render_rows(self):
        for w in self._row_widgets:
            w.destroy()
        self._row_widgets.clear()

        col_widths = [130, 200, 170, 100, 90, 90, 90, 100, 80]

        for i, rec in enumerate(self._filtered[:150]):
            bg = C["card"] if i % 2 == 0 else C["card2"]
            row = ctk.CTkFrame(self._tbody, fg_color=bg, corner_radius=6)
            row.pack(fill="x", pady=1)

            status = rec.get("status", "present")
            status_col = (C["green"] if status == "present"
                          else C["red"] if status == "absent"
                          else C["orange"])
            conf = float(rec.get("confidence", 0) or 0)
            conf_col = C["green"] if conf >= 90 else C["orange"]

            values = [
                (rec.get("student_id", ""), C["txt2"]),
                (rec.get("full_name", "")[:24], C["txt"]),
                (rec.get("program", "")[:22], C["txt2"]),
                (str(rec.get("date", "")), C["txt2"]),
                (str(rec.get("time_in", "") or "—"), C["cyan"]),
                (str(rec.get("time_out", "") or "—"), C["txt3"]),
                (status.upper(), status_col),
                (f"{conf:.1f}%", conf_col),
                (f"CAM-{rec.get('camera_id', 1):02d}", C["txt3"]),
            ]

            for (val, col), w in zip(values, col_widths):
                ctk.CTkLabel(row, text=val, font=F["xxs"],
                             text_color=col, width=w, anchor="w").pack(
                    side="left", padx=6, pady=6)

            self._row_widgets.append(row)

        if not self._filtered:
            empty = ctk.CTkLabel(self._tbody, text="No records found",
                                  font=F["body"], text_color=C["txt3"])
            empty.pack(pady=30)
            self._row_widgets.append(empty)

    def _update_summary(self):
        for w in self._summary_row.winfo_children():
            w.destroy()

        total = len(self._filtered)
        present = sum(1 for r in self._filtered if r.get("status") == "present")
        absent = total - present

        for label, val, col in [
            ("Total Records", total, C["blue"]),
            ("Present", present, C["green"]),
            ("Absent", absent, C["red"]),
        ]:
            chip = ctk.CTkFrame(self._summary_row, fg_color=C["bg3"],
                                corner_radius=8, border_width=1,
                                border_color=col + "55")
            chip.pack(side="left", padx=(0, 8))
            ctk.CTkLabel(chip, text=f"{label}: {val}", font=F["xxs"],
                         text_color=col).pack(padx=12, pady=4)

    def _reset(self):
        self._date_var.set(str(datetime.date.today()))
        self._status_var.set("All")
        self._search_var.set("")
        self._load()
