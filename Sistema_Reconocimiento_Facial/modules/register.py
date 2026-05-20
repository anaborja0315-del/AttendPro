"""Register Student module."""
import tkinter as tk
import customtkinter as ctk
import random
import datetime
from config import C, F
from database.db_manager import register_student, get_students
from ui.components import SectionHeader, GlowButton, ScannerOverlay


PROGRAMS = [
    "Computer Science", "Software Engineering", "Data Science",
    "Cybersecurity", "Electrical Engineering", "Business Informatics",
    "Artificial Intelligence", "Network Engineering",
]

CODE_MAP = {
    "Computer Science": "CS", "Software Engineering": "SE",
    "Data Science": "DS", "Cybersecurity": "CYB",
    "Electrical Engineering": "EE", "Business Informatics": "BI",
    "Artificial Intelligence": "AI", "Network Engineering": "NE",
}


class RegisterPage(ctk.CTkFrame):

    def __init__(self, master, **kw):
        super().__init__(master, fg_color=C["bg"], **kw)
        self._build()

    def _build(self):
        # Header
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=28, pady=(22, 14))
        SectionHeader(hdr, "Register Student", "Enroll a new student with biometric data", "◈").pack(side="left")

        # Two-column layout
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        content.columnconfigure(0, weight=2)
        content.columnconfigure(1, weight=3)
        content.rowconfigure(0, weight=1)

        # Left – Face capture
        left = ctk.CTkFrame(content, fg_color=C["card"],
                             corner_radius=16, border_width=1,
                             border_color=C["border"])
        left.grid(row=0, column=0, padx=(0, 12), sticky="nsew")
        self._build_face_capture(left)

        # Right – Form
        right = ctk.CTkFrame(content, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(0, weight=1)
        right.rowconfigure(1, weight=0)

        form_panel = ctk.CTkFrame(right, fg_color=C["card"],
                                   corner_radius=16, border_width=1,
                                   border_color=C["border"])
        form_panel.grid(row=0, column=0, pady=(0, 12), sticky="nsew")
        self._build_form(form_panel)

        # Recent registrations
        recent = ctk.CTkFrame(right, fg_color=C["card"],
                               corner_radius=16, border_width=1,
                               border_color=C["border"])
        recent.grid(row=1, column=0, sticky="nsew")
        self._build_recent(recent)

    def _build_face_capture(self, parent):
        ctk.CTkLabel(parent, text="Biometric Capture", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 6))
        ctk.CTkLabel(parent, text="Position face within the scanner frame",
                     font=F["xxs"], text_color=C["txt2"]).pack(anchor="w", padx=16)

        self._face_scanner = ScannerOverlay(parent, size=260)
        self._face_scanner.pack(pady=16)
        self._face_scanner.set_status("READY TO CAPTURE", C["blue"])

        # Stats under scanner
        stats_row = ctk.CTkFrame(parent, fg_color="transparent")
        stats_row.pack(fill="x", padx=16, pady=(0, 8))
        for label, val, col in [("Quality", "High", C["green"]),
                                  ("Angle", "Optimal", C["cyan"]),
                                  ("Light", "Good", C["green"])]:
            cell = ctk.CTkFrame(stats_row, fg_color=C["bg3"],
                                corner_radius=6, border_width=1,
                                border_color=C["border"])
            cell.pack(side="left", expand=True, fill="x", padx=3)
            ctk.CTkLabel(cell, text=label, font=F["xxs"],
                         text_color=C["txt3"]).pack(pady=(4, 0))
            ctk.CTkLabel(cell, text=val, font=F["xs"],
                         text_color=col).pack(pady=(0, 4))

        ctk.CTkButton(
            parent,
            text="◉  Capture Face Sample",
            fg_color=C["blue"], hover_color="#0088dd",
            corner_radius=10, height=38, font=F["sm"],
            command=self._capture_face,
        ).pack(fill="x", padx=16, pady=(8, 6))

        ctk.CTkButton(
            parent,
            text="↺  Retake",
            fg_color=C["card2"], hover_color=C["bg3"],
            border_width=1, border_color=C["border"],
            text_color=C["txt2"],
            corner_radius=10, height=32, font=F["xs"],
        ).pack(fill="x", padx=16, pady=(0, 16))

        self._capture_status = ctk.CTkLabel(
            parent, text="No face captured yet", font=F["xxs"],
            text_color=C["txt3"],
        )
        self._capture_status.pack(pady=(0, 12))

    def _capture_face(self):
        self._face_scanner.set_status("CAPTURING SAMPLE...", C["yellow"])
        self._face_scanner.set_detected(True)
        self.after(1200, lambda: self._face_scanner.set_status("FACE ENCODED ✓", C["green"]))
        self._capture_status.configure(
            text="✓ Face sample captured  •  Quality: 98.2%",
            text_color=C["green"],
        )

    def _build_form(self, parent):
        ctk.CTkLabel(parent, text="Student Information", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 10))

        form = ctk.CTkFrame(parent, fg_color="transparent")
        form.pack(fill="x", padx=16, pady=(0, 4))
        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)

        def field(label, row, col=0, colspan=1, placeholder=""):
            ctk.CTkLabel(form, text=label, font=F["xxs"],
                         text_color=C["txt2"]).grid(
                row=row * 2, column=col, columnspan=colspan,
                sticky="w", pady=(8, 2))
            e = ctk.CTkEntry(
                form,
                fg_color=C["bg3"], border_color=C["border"],
                text_color=C["txt"], font=F["xs"],
                placeholder_text=placeholder,
                height=36, corner_radius=8,
            )
            e.grid(row=row * 2 + 1, column=col, columnspan=colspan,
                   sticky="ew", padx=(0, 6 if col == 0 and colspan == 1 else 0))
            return e

        self._e_fn = field("First Name", 0, 0, placeholder="Enter first name")
        self._e_ln = field("Last Name", 0, 1, placeholder="Enter last name")
        self._e_id = field("Student ID", 1, 0, placeholder="e.g. CS20230001")
        self._e_email = field("Email Address", 1, 1, placeholder="student@universidad.edu")
        self._e_phone = field("Phone Number", 2, 0, placeholder="+1 (555) 000-0000")
        self._e_sem = field("Semester", 2, 1, placeholder="1–10")

        # Program selector
        ctk.CTkLabel(form, text="Program", font=F["xxs"],
                     text_color=C["txt2"]).grid(row=6, column=0, sticky="w", pady=(8, 2))
        self._prog_var = ctk.StringVar(value="Computer Science")
        prog_menu = ctk.CTkOptionMenu(
            form, values=PROGRAMS, variable=self._prog_var,
            fg_color=C["bg3"], button_color=C["border"],
            button_hover_color=C["border2"], text_color=C["txt"],
            dropdown_fg_color=C["bg3"], height=36, corner_radius=8,
        )
        prog_menu.grid(row=7, column=0, columnspan=2, sticky="ew", pady=(0, 0))

        ctk.CTkLabel(form, text="Notes / Observations", font=F["xxs"],
                     text_color=C["txt2"]).grid(row=8, column=0, columnspan=2,
                                                sticky="w", pady=(8, 2))
        self._e_notes = ctk.CTkTextbox(
            form, fg_color=C["bg3"], border_color=C["border"],
            text_color=C["txt"], font=F["xs"], height=60, corner_radius=8,
        )
        self._e_notes.grid(row=9, column=0, columnspan=2, sticky="ew")

        # Buttons
        btn_row = ctk.CTkFrame(parent, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(12, 14))

        ctk.CTkButton(
            btn_row, text="◈  Register Student",
            fg_color=C["green"], hover_color="#00bb55",
            text_color="#000000",
            corner_radius=10, height=40, font=F["sm"],
            command=self._register,
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))

        ctk.CTkButton(
            btn_row, text="↺ Clear Form",
            fg_color=C["card2"], hover_color=C["bg3"],
            border_width=1, border_color=C["border"],
            text_color=C["txt2"],
            corner_radius=10, height=40, font=F["xs"],
            command=self._clear_form,
        ).pack(side="left", fill="x", expand=True)

        self._reg_status = ctk.CTkLabel(parent, text="", font=F["xs"],
                                         text_color=C["txt3"])
        self._reg_status.pack(pady=(0, 8))

    def _build_recent(self, parent):
        ctk.CTkLabel(parent, text="Recent Registrations", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(12, 6))
        box = ctk.CTkScrollableFrame(parent, fg_color="transparent",
                                      height=100, scrollbar_button_color=C["border"])
        box.pack(fill="x", padx=8, pady=(0, 8))

        students = get_students()[-5:]
        for s in reversed(students):
            row = ctk.CTkFrame(box, fg_color=C["bg3"],
                               corner_radius=6, border_width=1,
                               border_color=C["border"])
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text="◈", font=F["xs"],
                         text_color=C["blue"]).pack(side="left", padx=8, pady=5)
            ctk.CTkLabel(row, text=s.get("full_name", ""), font=F["xxs"],
                         text_color=C["txt"]).pack(side="left")
            ctk.CTkLabel(row, text=s.get("student_id", ""), font=("Consolas", 9),
                         text_color=C["txt3"]).pack(side="right", padx=10)

    def _register(self):
        fn = self._e_fn.get().strip()
        ln = self._e_ln.get().strip()
        sid = self._e_id.get().strip()
        email = self._e_email.get().strip()
        sem = self._e_sem.get().strip()
        prog = self._prog_var.get()

        if not all([fn, ln, sid]):
            self._reg_status.configure(
                text="⚠ First name, last name and Student ID are required.",
                text_color=C["orange"],
            )
            return

        full_name = f"{fn} {ln}"
        try:
            sem_int = int(sem) if sem else 1
        except ValueError:
            sem_int = 1

        try:
            register_student(sid, full_name, email, prog, sem_int)
            self._reg_status.configure(
                text=f"✓ {full_name} registered successfully.",
                text_color=C["green"],
            )
            self._face_scanner.set_status("STUDENT REGISTERED ✓", C["green"])
            self._clear_form()
        except Exception as e:
            self._reg_status.configure(
                text=f"⚠ Error: {e}",
                text_color=C["red"],
            )

    def _clear_form(self):
        for e in [self._e_fn, self._e_ln, self._e_id,
                   self._e_email, self._e_phone, self._e_sem]:
            e.delete(0, "end")
        self._e_notes.delete("1.0", "end")
        self._face_scanner.set_status("READY TO CAPTURE", C["blue"])
        self._face_scanner.set_detected(False)
        self._capture_status.configure(
            text="No face captured yet", text_color=C["txt3"]
        )
