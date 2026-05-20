"""
AttendPro – AI-Powered Attendance Intelligence
Sistema Inteligente de Control de Asistencia con Reconocimiento Facial
"""
import tkinter as tk
import customtkinter as ctk
import math
import random
import datetime
import sys
import os

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(__file__))

from config import C, F, APP_NAME, APP_VERSION, APP_SUBTITLE, WIN, MENU
from database.db_manager import init_db
from ui.components import PulseIndicator, StatusBar


# ─── CustomTkinter global theme ────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# ═══════════════════════════════════════════════════════════════════════════════
#   SPLASH SCREEN
# ═══════════════════════════════════════════════════════════════════════════════
class SplashScreen(tk.Toplevel):

    MESSAGES = [
        "Initializing AI Engine...",
        "Loading face recognition model...",
        "Connecting to database...",
        "Calibrating biometric scanner...",
        "Loading neural network weights...",
        "Configuring camera network...",
        "Syncing attendance records...",
        "Starting real-time services...",
        "System ready.",
    ]

    def __init__(self, master):
        super().__init__(master)
        self.overrideredirect(True)
        w, h = 520, 340
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")
        self.configure(bg=C["bg"])
        self._progress = 0.0
        self._msg_idx = 0
        self._build()
        self._animate()

    def _build(self):
        canvas = tk.Canvas(self, width=520, height=340,
                           bg=C["bg"], highlightthickness=0)
        canvas.pack()
        self._canvas = canvas

        # Border glow
        canvas.create_rectangle(1, 1, 519, 339, outline=C["blue"], width=1)
        canvas.create_rectangle(3, 3, 517, 337, outline=C["border"], width=1)

        # Logo area
        canvas.create_text(260, 80, text="AttendPro",
                           fill=C["cyan"], font=("Segoe UI", 38, "bold"))
        canvas.create_text(260, 120, text="AI-Powered Attendance Intelligence",
                           fill=C["txt2"], font=("Segoe UI", 11))
        canvas.create_text(260, 145, text="◈ ─────────────── ◈",
                           fill=C["border2"], font=("Segoe UI", 10))

        # Progress bar track
        canvas.create_rectangle(60, 200, 460, 218,
                                 fill=C["border"], outline=C["border2"])
        self._bar = canvas.create_rectangle(60, 200, 60, 218,
                                             fill=C["blue"], outline="")
        # Glow on bar
        self._bar_glow = canvas.create_rectangle(60, 200, 60, 218,
                                                  fill=C["cyan"], outline="",
                                                  stipple="gray50")

        # Progress text
        self._pct_text = canvas.create_text(260, 234,
                                             text="0%",
                                             fill=C["txt2"], font=("Consolas", 10))
        self._msg_text = canvas.create_text(260, 260,
                                             text="",
                                             fill=C["cyan"], font=("Consolas", 10))

        # Version
        canvas.create_text(260, 310, text=f"v{APP_VERSION}  •  Universidad Tecnológica Nacional",
                           fill=C["txt3"], font=("Segoe UI", 9))

        # Animated dots
        self._dots_phase = 0

    def _animate(self):
        target_step = len(self.MESSAGES)
        step = int(self._progress * target_step)
        if step < len(self.MESSAGES):
            msg = self.MESSAGES[step]
        else:
            msg = self.MESSAGES[-1]

        bar_x = 60 + int((self._progress) * 400)
        self._canvas.coords(self._bar, 60, 200, bar_x, 218)
        self._canvas.coords(self._bar_glow, 60, 200, bar_x, 218)
        self._canvas.itemconfig(self._pct_text, text=f"{int(self._progress * 100)}%")

        dots = "." * (int(self._dots_phase) % 4)
        self._canvas.itemconfig(self._msg_text, text=f"{msg}{dots}")
        self._dots_phase += 0.3

        self._progress += 0.012
        if self._progress < 1.0:
            self.after(40, self._animate)
        else:
            self._canvas.itemconfig(self._pct_text, text="100%")
            self._canvas.itemconfig(self._msg_text,
                                    text="✓ System ready",
                                    fill=C["green"])
            self.after(500, self.destroy)


# ═══════════════════════════════════════════════════════════════════════════════
#   SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
class Sidebar(ctk.CTkFrame):

    def __init__(self, master, on_select, **kw):
        super().__init__(master,
                         fg_color=C["sidebar"],
                         width=WIN["sidebar"],
                         corner_radius=0,
                         **kw)
        self.pack_propagate(False)
        self._on_select = on_select
        self._active = "dashboard"
        self._buttons = {}
        self._build()

    def _build(self):
        # Logo area
        logo_frame = ctk.CTkFrame(self, fg_color="transparent", height=80)
        logo_frame.pack(fill="x", padx=0)
        logo_frame.pack_propagate(False)

        inner = ctk.CTkFrame(logo_frame, fg_color="transparent")
        inner.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(inner, text="Attend", font=("Segoe UI", 20, "bold"),
                     text_color=C["cyan"]).pack(side="left")
        ctk.CTkLabel(inner, text="Pro", font=("Segoe UI", 20, "bold"),
                     text_color=C["txt"]).pack(side="left")

        # Separator
        sep = tk.Canvas(self, height=1, bg=C["sidebar"], highlightthickness=0)
        sep.pack(fill="x", padx=16)
        sep.create_line(0, 0, 300, 0, fill=C["border"])

        # LIVE status row
        status_row = ctk.CTkFrame(self, fg_color="transparent")
        status_row.pack(fill="x", padx=16, pady=8)
        PulseIndicator(status_row, color=C["green"], size=6).pack(side="left")
        ctk.CTkLabel(status_row, text="AI Engine Online", font=F["xxs"],
                     text_color=C["green"]).pack(side="left", padx=4)
        self._time_lbl = ctk.CTkLabel(status_row, text="", font=("Consolas", 9),
                                       text_color=C["txt3"])
        self._time_lbl.pack(side="right")
        self._tick_time()

        # Nav section label
        ctk.CTkLabel(self, text="NAVIGATION", font=("Segoe UI", 9),
                     text_color=C["txt3"]).pack(anchor="w", padx=20, pady=(4, 4))

        # Menu items
        menu_frame = ctk.CTkFrame(self, fg_color="transparent")
        menu_frame.pack(fill="both", expand=True, padx=6)

        for item in MENU:
            self._add_item(menu_frame, item)

        # Bottom section
        bot_sep = tk.Canvas(self, height=1, bg=C["sidebar"], highlightthickness=0)
        bot_sep.pack(fill="x", padx=16, pady=(8, 0))
        bot_sep.create_line(0, 0, 300, 0, fill=C["border"])

        # User mini-profile
        user_row = ctk.CTkFrame(self, fg_color=C["sidebar_act"],
                                 corner_radius=10)
        user_row.pack(fill="x", padx=10, pady=10)

        avatar = tk.Canvas(user_row, width=36, height=36,
                           bg=C["sidebar_act"], highlightthickness=0)
        avatar.pack(side="left", padx=(10, 8), pady=8)
        avatar.create_oval(2, 2, 34, 34, fill=C["blue"] + "44", outline=C["blue"], width=1)
        avatar.create_text(18, 18, text="AM", fill=C["blue"], font=("Segoe UI", 10, "bold"))

        user_info = ctk.CTkFrame(user_row, fg_color="transparent")
        user_info.pack(side="left")
        ctk.CTkLabel(user_info, text="Dr. Ana Martínez", font=F["xxs"],
                     text_color=C["txt"]).pack(anchor="w")
        ctk.CTkLabel(user_info, text="Administrator", font=("Segoe UI", 9),
                     text_color=C["txt3"]).pack(anchor="w")

        ctk.CTkLabel(user_row, text="↗", font=("Segoe UI", 14),
                     text_color=C["txt3"]).pack(side="right", padx=10)

    def _add_item(self, parent, item):
        is_active = item["id"] == self._active
        bg = C["sidebar_act"] if is_active else "transparent"
        col = C["cyan"] if is_active else C["txt2"]
        border = C["blue"] if is_active else "transparent"

        btn = ctk.CTkFrame(parent, fg_color=bg,
                            corner_radius=10,
                            border_width=1 if is_active else 0,
                            border_color=border,
                            cursor="hand2")
        btn.pack(fill="x", pady=1)

        row = ctk.CTkFrame(btn, fg_color="transparent")
        row.pack(fill="x", padx=10, pady=6)

        # Accent bar for active
        if is_active:
            bar = tk.Canvas(btn, width=3, bg=C["sidebar_act"], highlightthickness=0)
            bar.place(x=0, y=0, relheight=1)
            bar.create_line(1, 0, 1, 100, fill=C["cyan"], width=3)

        ctk.CTkLabel(row, text=item["icon"], font=("Segoe UI", 15),
                     text_color=col, width=24).pack(side="left")
        ctk.CTkLabel(row, text=item["label"], font=F["xs"],
                     text_color=col).pack(side="left", padx=6)

        # Badge
        if item.get("badge"):
            badge_col = C["red"] if item["badge"] not in ("LIVE", "NEW") else (
                C["green"] if item["badge"] == "LIVE" else C["purple"]
            )
            badge = ctk.CTkFrame(row, fg_color=badge_col + "33",
                                  corner_radius=6, border_width=1,
                                  border_color=badge_col)
            badge.pack(side="right")
            ctk.CTkLabel(badge, text=item["badge"], font=("Segoe UI", 8),
                         text_color=badge_col).pack(padx=6, pady=1)

        # Click binding
        for widget in [btn, row] + list(row.winfo_children()):
            widget.bind("<Button-1>",
                        lambda e, mid=item["id"]: self._click(mid))
            widget.bind("<Enter>",
                        lambda e, b=btn, a=is_active: self._hover(b, True, a))
            widget.bind("<Leave>",
                        lambda e, b=btn, a=is_active: self._hover(b, False, a))

        self._buttons[item["id"]] = btn

    @staticmethod
    def _hover(btn, entering, is_active):
        if not is_active:
            btn.configure(fg_color=C["sidebar_hov"] if entering else "transparent")

    def _click(self, page_id):
        self._on_select(page_id)

    def set_active(self, page_id):
        # Rebuild is too heavy; just update fg colors
        for mid, btn in self._buttons.items():
            is_active = mid == page_id
            btn.configure(
                fg_color=C["sidebar_act"] if is_active else "transparent",
                border_width=1 if is_active else 0,
                border_color=C["blue"] if is_active else "transparent",
            )
        self._active = page_id

    def _tick_time(self):
        self._time_lbl.configure(
            text=datetime.datetime.now().strftime("%H:%M")
        )
        self.after(30000, self._tick_time)


# ═══════════════════════════════════════════════════════════════════════════════
#   TOP BAR
# ═══════════════════════════════════════════════════════════════════════════════
class TopBar(ctk.CTkFrame):

    def __init__(self, master, **kw):
        super().__init__(master, fg_color=C["bg2"],
                         height=52, corner_radius=0,
                         border_width=0, **kw)
        self.pack_propagate(False)
        self._build()

    def _build(self):
        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=20)

        # Breadcrumb
        self._breadcrumb = ctk.CTkLabel(inner, text="Dashboard",
                                         font=F["sm"], text_color=C["txt"])
        self._breadcrumb.pack(side="left", pady=14)

        # Right: date, notifications, profile
        right = ctk.CTkFrame(inner, fg_color="transparent")
        right.pack(side="right")

        # Date
        today = datetime.date.today().strftime("%B %d, %Y")
        ctk.CTkLabel(right, text=today, font=F["xxs"],
                     text_color=C["txt3"]).pack(side="left", padx=(0, 16))

        # Notification bell
        notif = ctk.CTkFrame(right, fg_color=C["card"],
                              corner_radius=8, border_width=1,
                              border_color=C["border"])
        notif.pack(side="left", padx=(0, 8))
        ctk.CTkLabel(notif, text="◬  3", font=F["xxs"],
                     text_color=C["orange"]).pack(padx=10, pady=5)

        # Quick stats chips
        for txt, col in [("● 763 Present", C["green"]),
                          ("◉ 97.3% AI", C["cyan"])]:
            chip = ctk.CTkFrame(right, fg_color=col + "22",
                                corner_radius=8, border_width=1,
                                border_color=col + "44")
            chip.pack(side="left", padx=(0, 6))
            ctk.CTkLabel(chip, text=txt, font=F["xxs"],
                         text_color=col).pack(padx=10, pady=5)

    def set_page(self, page_id):
        labels = {
            "dashboard":   "Dashboard",
            "register":    "Register Student",
            "recognition": "Live Recognition",
            "attendance":  "Attendance Records",
            "analytics":   "Analytics",
            "alerts":      "Smart Alerts",
            "reports":     "Reports",
            "insights":    "AI Insights",
            "settings":    "Settings",
            "account":     "Account",
        }
        self._breadcrumb.configure(text=labels.get(page_id, page_id.title()))


# ═══════════════════════════════════════════════════════════════════════════════
#   MAIN APPLICATION WINDOW
# ═══════════════════════════════════════════════════════════════════════════════
class AttendProApp(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title(f"AttendPro {APP_VERSION} — AI Attendance Intelligence")
        self.geometry(f"{WIN['w']}x{WIN['h']}")
        self.minsize(1100, 680)
        self.configure(fg_color=C["bg"])

        # Center window
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - WIN["w"]) // 2
        y = (sh - WIN["h"]) // 2
        self.geometry(f"{WIN['w']}x{WIN['h']}+{x}+{y}")

        self._pages = {}
        self._current_page = None
        self._build()
        self._navigate("dashboard")

    def _build(self):
        # Top bar
        self._topbar = TopBar(self)
        self._topbar.pack(fill="x", side="top")

        # Separator line
        sep = tk.Canvas(self, height=1, bg=C["bg"], highlightthickness=0)
        sep.pack(fill="x", side="top")
        sep.create_line(0, 0, 2000, 0, fill=C["border"])

        # Main body
        body = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        body.pack(fill="both", expand=True, side="top")

        # Sidebar
        self._sidebar = Sidebar(body, on_select=self._navigate)
        self._sidebar.pack(side="left", fill="y")

        # Content area
        self._content = ctk.CTkFrame(body, fg_color=C["bg"], corner_radius=0)
        self._content.pack(side="left", fill="both", expand=True)

        # Status bar
        StatusBar(self).pack(fill="x", side="bottom")

    def _navigate(self, page_id):
        if self._current_page:
            self._current_page.pack_forget()

        if page_id not in self._pages:
            self._pages[page_id] = self._create_page(page_id)

        page = self._pages[page_id]
        page.pack(fill="both", expand=True)
        self._current_page = page
        self._sidebar.set_active(page_id)
        self._topbar.set_page(page_id)

    def _create_page(self, page_id):
        from modules.dashboard    import DashboardPage
        from modules.register     import RegisterPage
        from modules.recognition  import RecognitionPage
        from modules.attendance   import AttendancePage
        from modules.analytics    import AnalyticsPage
        from modules.alerts       import AlertsPage
        from modules.reports      import ReportsPage
        from modules.insights     import InsightsPage
        from modules.settings_page import SettingsPage
        from modules.account      import AccountPage

        pages = {
            "dashboard":   DashboardPage,
            "register":    RegisterPage,
            "recognition": RecognitionPage,
            "attendance":  AttendancePage,
            "analytics":   AnalyticsPage,
            "alerts":      AlertsPage,
            "reports":     ReportsPage,
            "insights":    InsightsPage,
            "settings":    SettingsPage,
            "account":     AccountPage,
        }
        cls = pages.get(page_id, DashboardPage)
        return cls(self._content)


# ═══════════════════════════════════════════════════════════════════════════════
#   ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════
def main():
    # Initialize database with demo data
    print("[ AttendPro ] Initializing database...")
    init_db()
    print("[ AttendPro ] Database ready.")

    # Create hidden root (splash parent)
    root = ctk.CTk()
    root.withdraw()

    # Show splash
    splash = SplashScreen(root)
    splash.grab_set()

    def launch_app():
        root.destroy()
        app = AttendProApp()
        app.mainloop()

    def wait_for_splash():
        if splash.winfo_exists():
            root.after(100, wait_for_splash)
        else:
            launch_app()

    root.after(100, wait_for_splash)
    root.mainloop()


if __name__ == "__main__":
    main()
