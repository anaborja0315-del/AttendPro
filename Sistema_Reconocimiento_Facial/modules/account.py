"""Account module."""
import tkinter as tk
import customtkinter as ctk
import datetime
import random
from config import C, F
from ui.components import SectionHeader, PulseIndicator


class AccountPage(ctk.CTkFrame):

    def __init__(self, master, **kw):
        super().__init__(master, fg_color=C["bg"], **kw)
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=28, pady=(22, 14))
        SectionHeader(hdr, "Account", "Profile and access management", "◑").pack(side="left")

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                         scrollbar_button_color=C["border"])
        scroll.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        scroll.columnconfigure(0, weight=1)
        scroll.columnconfigure(1, weight=2)

        # Left: Profile card
        left = ctk.CTkFrame(scroll, fg_color=C["card"],
                             corner_radius=16, border_width=1,
                             border_color=C["border"])
        left.grid(row=0, column=0, padx=(0, 12), pady=(0, 12), sticky="nsew")
        self._build_profile(left)

        # Right: Stats + activity
        right = ctk.CTkFrame(scroll, fg_color="transparent")
        right.grid(row=0, column=1, pady=(0, 12), sticky="nsew")
        self._build_stats(right)
        self._build_activity(right)

        # Security section
        sec = ctk.CTkFrame(scroll, fg_color=C["card"],
                            corner_radius=16, border_width=1,
                            border_color=C["border"])
        sec.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        self._build_security(sec)

    def _build_profile(self, parent):
        # Avatar
        avatar = tk.Canvas(parent, width=100, height=100,
                           bg=C["card"], highlightthickness=0)
        avatar.pack(pady=(20, 8))
        self._draw_avatar(avatar, C["blue"])

        ctk.CTkLabel(parent, text="Dr. Ana Martínez", font=F["md"],
                     text_color=C["txt"]).pack()
        ctk.CTkLabel(parent, text="System Administrator", font=F["xs"],
                     text_color=C["blue"]).pack()
        ctk.CTkLabel(parent, text="admin@universidad.edu", font=F["xxs"],
                     text_color=C["txt3"]).pack(pady=(2, 0))

        # Status badge
        status = ctk.CTkFrame(parent, fg_color=C["green"] + "22",
                               corner_radius=8, border_width=1,
                               border_color=C["green"])
        status.pack(pady=12)
        row = ctk.CTkFrame(status, fg_color="transparent")
        row.pack(padx=12, pady=6)
        PulseIndicator(row, color=C["green"], size=6).pack(side="left")
        ctk.CTkLabel(row, text="ACTIVE SESSION", font=F["xxs"],
                     text_color=C["green"]).pack(side="left", padx=4)

        # Edit button
        ctk.CTkButton(parent, text="Edit Profile",
                      fg_color=C["card2"], border_width=1, border_color=C["border"],
                      hover_color=C["bg3"], text_color=C["txt2"],
                      corner_radius=8, height=32, font=F["xs"]).pack(
            fill="x", padx=16, pady=(0, 8))
        ctk.CTkButton(parent, text="Upload Photo",
                      fg_color=C["card2"], border_width=1, border_color=C["border"],
                      hover_color=C["bg3"], text_color=C["txt2"],
                      corner_radius=8, height=32, font=F["xs"]).pack(
            fill="x", padx=16, pady=(0, 16))

    @staticmethod
    def _draw_avatar(canvas, color):
        cx, cy = 50, 50
        canvas.create_oval(2, 2, 98, 98, fill=C["bg3"], outline=color, width=2)
        canvas.create_oval(28, 12, 72, 54, fill=color, outline="")
        canvas.create_arc(12, 44, 88, 100, start=0, extent=180,
                          fill=color, outline="")

    def _build_stats(self, parent):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=(0, 10))
        for i in range(3):
            row.columnconfigure(i, weight=1)

        stats = [
            ("Login Sessions", "847",   C["blue"]),
            ("Reports Generated", "124", C["cyan"]),
            ("Students Enrolled", "47",  C["green"]),
        ]
        for col, (label, val, color) in enumerate(stats):
            cell = ctk.CTkFrame(row, fg_color=C["card"],
                                corner_radius=12, border_width=1,
                                border_color=C["border"])
            cell.grid(row=0, column=col, padx=(0 if col == 0 else 4, 4 if col < 2 else 0),
                      sticky="nsew")
            ctk.CTkLabel(cell, text=val, font=F["num2"],
                         text_color=color).pack(pady=(12, 2))
            ctk.CTkLabel(cell, text=label, font=F["xxs"],
                         text_color=C["txt3"]).pack(pady=(0, 12))

    def _build_activity(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=C["card"],
                              corner_radius=16, border_width=1,
                              border_color=C["border"])
        panel.pack(fill="both", expand=True)
        ctk.CTkLabel(panel, text="Recent Activity", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 8))

        activities = [
            (C["green"],  "Logged in from 192.168.1.102",      "Today 08:42"),
            (C["blue"],   "Generated Monthly Report (Apr)",     "Yesterday 17:15"),
            (C["cyan"],   "Registered student CS20230089",      "2026-05-18 10:30"),
            (C["orange"], "Alert acknowledged: Low attendance", "2026-05-17 14:22"),
            (C["purple"], "Updated AI threshold to 93%",        "2026-05-16 09:00"),
            (C["green"],  "Backup completed successfully",      "2026-05-15 02:00"),
        ]

        box = ctk.CTkScrollableFrame(panel, fg_color="transparent",
                                      height=200, scrollbar_button_color=C["border"])
        box.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        for col, text, ts in activities:
            row = ctk.CTkFrame(box, fg_color=C["bg3"],
                               corner_radius=6, border_width=1,
                               border_color=C["border"])
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text="●", font=F["xxs"],
                         text_color=col).pack(side="left", padx=8, pady=5)
            ctk.CTkLabel(row, text=text, font=F["xxs"],
                         text_color=C["txt2"]).pack(side="left")
            ctk.CTkLabel(row, text=ts, font=("Consolas", 9),
                         text_color=C["txt3"]).pack(side="right", padx=10)

    def _build_security(self, parent):
        ctk.CTkLabel(parent, text="Security Settings", font=F["sm"],
                     text_color=C["txt"]).pack(anchor="w", padx=16, pady=(14, 8))

        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(0, 14))

        for title, desc, btn_text, col in [
            ("Change Password",       "Last changed 30 days ago",         "Change",   C["blue"]),
            ("Two-Factor Auth",       "TOTP enabled — Google Authenticator","Configure",C["green"]),
            ("Active Sessions",       "2 active sessions",                 "Manage",   C["cyan"]),
            ("API Keys",              "3 keys configured",                 "Manage",   C["purple"]),
        ]:
            card = ctk.CTkFrame(row, fg_color=C["bg3"],
                                corner_radius=10, border_width=1,
                                border_color=C["border"])
            card.pack(side="left", expand=True, fill="x", padx=(0, 8))
            ctk.CTkLabel(card, text=title, font=F["xs"],
                         text_color=C["txt"]).pack(anchor="w", padx=12, pady=(10, 2))
            ctk.CTkLabel(card, text=desc, font=F["xxs"],
                         text_color=C["txt3"]).pack(anchor="w", padx=12)
            ctk.CTkButton(card, text=btn_text, height=26, width=80,
                          fg_color=col + "22", text_color=col,
                          hover_color=col + "33", border_width=1, border_color=col,
                          corner_radius=6, font=F["xxs"]).pack(
                anchor="e", padx=12, pady=(6, 10))
