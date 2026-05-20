"""Reusable custom widgets for AttendPro UI."""
import tkinter as tk
import customtkinter as ctk
import math
import random
from config import C, F


class StatCard(ctk.CTkFrame):
    """Animated statistic card."""

    def __init__(self, master, title, value, unit="", icon="◉",
                 color=None, trend=None, **kw):
        color = color or C["blue"]
        super().__init__(
            master,
            fg_color=C["card"],
            corner_radius=16,
            border_width=1,
            border_color=C["border"],
            **kw,
        )
        self._target = self._parse_num(value)
        self._current = 0.0
        self._color = color
        self._unit = unit
        self._animating = False

        # Top row – icon + title
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=20, pady=(18, 4))
        ctk.CTkLabel(top, text=icon, font=("Segoe UI", 20),
                     text_color=color).pack(side="left")
        ctk.CTkLabel(top, text=title, font=F["xs"],
                     text_color=C["txt2"]).pack(side="left", padx=8)

        # Value label
        self._val_lbl = ctk.CTkLabel(self, text="0", font=F["num"],
                                     text_color=C["txt"])
        self._val_lbl.pack(anchor="w", padx=20)

        # Unit / sub-label
        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(fill="x", padx=20, pady=(2, 14))
        if unit:
            ctk.CTkLabel(bottom, text=unit, font=F["xxs"],
                         text_color=C["txt3"]).pack(side="left")
        if trend:
            clr = C["green"] if trend.startswith("+") else C["red"]
            ctk.CTkLabel(bottom, text=f"  {trend}", font=F["xxs"],
                         text_color=clr).pack(side="left")

        # Accent bar
        bar = tk.Canvas(self, height=3, bg=C["card"], highlightthickness=0)
        bar.pack(fill="x", padx=20, pady=(0, 0))
        bar.create_line(0, 1, 200, 1, fill=color, width=2)

        self.after(300, self._animate)

    @staticmethod
    def _parse_num(v):
        try:
            return float(str(v).replace(",", "").replace("%", ""))
        except Exception:
            return 0.0

    def _animate(self):
        if self._current < self._target:
            step = max(1, (self._target - self._current) * 0.12)
            self._current = min(self._current + step, self._target)
            self._update_label()
            self.after(25, self._animate)
        else:
            self._current = self._target
            self._update_label()

    def _update_label(self):
        val = self._current
        if val >= 1000:
            txt = f"{val:,.0f}"
        elif self._unit == "%":
            txt = f"{val:.1f}"
        else:
            txt = f"{val:.0f}"
        self._val_lbl.configure(text=txt)

    def update_value(self, new_val):
        self._target = self._parse_num(new_val)
        self._animate()


class PulseIndicator(tk.Canvas):
    """Animated pulsing dot – LIVE indicator."""

    def __init__(self, master, color=None, size=12, **kw):
        self._color = color or C["green"]
        super().__init__(master, width=size * 4, height=size * 4,
                         bg=C["bg"], highlightthickness=0, **kw)
        self._size = size
        self._phase = 0
        self._draw()

    def _draw(self):
        self.delete("all")
        s = self._size
        cx = cy = s * 2
        # Outer glow ring
        alpha = abs(math.sin(self._phase))
        r_outer = s + int(s * alpha * 0.8)
        col = self._hex_fade(self._color, alpha * 0.35)
        self.create_oval(cx - r_outer, cy - r_outer,
                         cx + r_outer, cy + r_outer,
                         outline=col, width=2)
        # Core dot
        self.create_oval(cx - s // 2, cy - s // 2,
                         cx + s // 2, cy + s // 2,
                         fill=self._color, outline="")
        self._phase += 0.08
        self.after(40, self._draw)

    @staticmethod
    def _hex_fade(hex_color, alpha):
        hex_color = hex_color.lstrip("#")
        r, g, b = (int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        r2 = int(r + (7 - r) * (1 - alpha))
        g2 = int(g + (11 - g) * (1 - alpha))
        b2 = int(b + (20 - b) * (1 - alpha))
        return f"#{r2:02x}{g2:02x}{b2:02x}"


class ScannerOverlay(tk.Canvas):
    """Futuristic face scanner animation."""

    def __init__(self, master, size=300, **kw):
        super().__init__(master, width=size, height=size,
                         bg=C["bg3"], highlightthickness=0, **kw)
        self._size = size
        self._scan_y = 0
        self._phase = 0
        self._dots = [(random.randint(20, size - 20),
                       random.randint(20, size - 20)) for _ in range(30)]
        self._status_text = "INITIALIZING..."
        self._status_color = C["blue"]
        self._detected = False
        self._draw()

    def set_status(self, text, color=None):
        self._status_text = text
        self._status_color = color or C["blue"]

    def set_detected(self, detected: bool):
        self._detected = detected

    def _draw(self):
        s = self._size
        self.delete("all")
        cx = cy = s // 2
        r = s // 2 - 20

        # Background grid
        for x in range(0, s, 30):
            self.create_line(x, 0, x, s, fill="#0a1828", width=1)
        for y in range(0, s, 30):
            self.create_line(0, y, s, y, fill="#0a1828", width=1)

        # Outer ring
        ring_col = C["green"] if self._detected else C["blue"]
        self.create_oval(cx - r, cy - r, cx + r, cy + r,
                         outline=ring_col, width=2)

        # Corner brackets
        blen = 28
        bt = 3
        corners = [
            (cx - r + 10, cy - r + 10),
            (cx + r - 10 - blen, cy - r + 10),
            (cx - r + 10, cy + r - 10 - blen),
            (cx + r - 10 - blen, cy + r - 10 - blen),
        ]
        for bx, by in corners:
            self.create_rectangle(bx, by, bx + blen, by + bt, fill=ring_col, outline="")
            self.create_rectangle(bx, by, bx + bt, by + blen, fill=ring_col, outline="")

        # Scanning line
        alpha = abs(math.sin(self._phase * 0.5))
        sy = int(cy - r + (self._scan_y % (2 * r)))
        scan_col = C["green"] if self._detected else C["cyan"]
        self.create_line(cx - r + 8, sy, cx + r - 8, sy, fill=scan_col, width=2)
        # Glow below scan line
        for i in range(1, 6):
            fade = scan_col
            self.create_line(cx - r + 8, sy + i, cx + r - 8, sy + i,
                             fill=fade, width=1,
                             stipple="gray50" if i > 2 else "")

        # Data dots
        for i, (dx, dy) in enumerate(self._dots):
            phase_offset = i * 0.3
            visible = math.sin(self._phase + phase_offset) > 0
            if visible:
                dcol = C["green"] if self._detected else C["blue"]
                self.create_oval(dx - 2, dy - 2, dx + 2, dy + 2,
                                 fill=dcol, outline="")

        # Center face outline (simplified)
        fc = C["green"] if self._detected else "#1a3060"
        # Face oval
        fw, fh = 70, 90
        self.create_oval(cx - fw, cy - fh, cx + fw, cy + fh,
                         outline=fc, width=1, dash=(4, 4))
        # Eyes
        for ex in [cx - 25, cx + 25]:
            self.create_oval(ex - 10, cy - 20, ex + 10, cy,
                             outline=fc, width=1)
        # Nose
        self.create_line(cx, cy - 5, cx - 8, cy + 20, cx + 8, cy + 20,
                         fill=fc, width=1)
        # Mouth
        self.create_arc(cx - 20, cy + 20, cx + 20, cy + 45,
                        start=200, extent=140, style="arc",
                        outline=fc, width=1)

        # Status bar
        bar_y = s - 30
        self.create_rectangle(10, bar_y - 4, s - 10, bar_y + 20,
                              fill="#060c18", outline=C["border"])
        self.create_text(cx, bar_y + 8, text=self._status_text,
                         fill=self._status_color,
                         font=("Consolas", 10, "bold"))

        # Phase indicators
        for i, col in enumerate([C["green"], C["cyan"], C["blue"]]):
            px = 20 + i * 14
            py = s - 52
            if math.sin(self._phase + i * 1.5) > 0:
                self.create_oval(px, py, px + 8, py + 8, fill=col, outline="")
            else:
                self.create_oval(px, py, px + 8, py + 8, fill="", outline=col)

        self._scan_y += 4
        self._phase += 0.06
        self.after(30, self._draw)


class LiveBadge(ctk.CTkFrame):
    """Blinking LIVE badge."""

    def __init__(self, master, label="● LIVE", color=None, **kw):
        color = color or C["green"]
        super().__init__(master, fg_color=C["bg3"],
                         corner_radius=8, border_width=1,
                         border_color=color, **kw)
        self._lbl = ctk.CTkLabel(self, text=label, font=F["xxs"],
                                 text_color=color)
        self._lbl.pack(padx=10, pady=3)
        self._on = True
        self._color = color
        self._blink()

    def _blink(self):
        col = self._color if self._on else C["txt3"]
        self._lbl.configure(text_color=col)
        self._on = not self._on
        self.after(900, self._blink)


class ActivityFeed(ctk.CTkFrame):
    """Scrolling live activity log."""

    def __init__(self, master, **kw):
        super().__init__(master, fg_color=C["card"],
                         corner_radius=16, border_width=1,
                         border_color=C["border"], **kw)
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=16, pady=(14, 6))
        ctk.CTkLabel(header, text="Live Activity Feed", font=F["sm"],
                     text_color=C["txt"]).pack(side="left")
        LiveBadge(header).pack(side="right")

        self._box = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                           scrollbar_button_color=C["border"])
        self._box.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self._rows = []

    def add_event(self, text, color=None, icon="▶"):
        color = color or C["txt2"]
        row = ctk.CTkFrame(self._box, fg_color=C["bg3"],
                           corner_radius=8, border_width=1,
                           border_color=C["border"])
        row.pack(fill="x", pady=2, padx=4)
        ctk.CTkLabel(row, text=icon, font=F["xs"],
                     text_color=color, width=20).pack(side="left", padx=8, pady=6)
        ctk.CTkLabel(row, text=text, font=F["xxs"],
                     text_color=C["txt2"]).pack(side="left")
        self._rows.append(row)
        if len(self._rows) > 30:
            oldest = self._rows.pop(0)
            oldest.destroy()


class GlowButton(ctk.CTkButton):
    """Button with glow-on-hover effect using border color change."""

    def __init__(self, master, glow_color=None, **kw):
        self._glow_color = glow_color or C["blue"]
        kw.setdefault("fg_color", C["card2"])
        kw.setdefault("text_color", C["txt"])
        kw.setdefault("corner_radius", 10)
        kw.setdefault("border_width", 1)
        kw.setdefault("border_color", C["border"])
        kw.setdefault("hover_color", C["sidebar_act"])
        super().__init__(master, **kw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _on_enter(self, _):
        self.configure(border_color=self._glow_color)

    def _on_leave(self, _):
        self.configure(border_color=C["border"])


class SectionHeader(ctk.CTkFrame):
    """Page section title with accent underline."""

    def __init__(self, master, title, subtitle="", icon="", **kw):
        super().__init__(master, fg_color="transparent", **kw)
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x")
        if icon:
            ctk.CTkLabel(row, text=icon, font=("Segoe UI", 22),
                         text_color=C["blue"]).pack(side="left", padx=(0, 10))
        ctk.CTkLabel(row, text=title, font=F["lg"],
                     text_color=C["txt"]).pack(side="left")
        if subtitle:
            ctk.CTkLabel(self, text=subtitle, font=F["xs"],
                         text_color=C["txt2"]).pack(anchor="w", pady=(2, 0))
        # Accent line
        line = tk.Canvas(self, height=2, bg=C["bg"], highlightthickness=0)
        line.pack(fill="x", pady=(8, 0))
        line.create_line(0, 1, 180, 1, fill=C["blue"], width=2)
        line.create_line(180, 1, 360, 1, fill=C["border"], width=1)


class DataTable(ctk.CTkScrollableFrame):
    """Generic styled data table."""

    def __init__(self, master, columns, **kw):
        super().__init__(master, fg_color="transparent",
                         scrollbar_button_color=C["border"], **kw)
        self._columns = columns
        self._build_header()

    def _build_header(self):
        hdr = ctk.CTkFrame(self, fg_color=C["bg3"], corner_radius=8)
        hdr.pack(fill="x", padx=4, pady=(0, 4))
        for col in self._columns:
            ctk.CTkLabel(hdr, text=col["label"], font=F["xxs"],
                         text_color=C["txt2"],
                         width=col.get("width", 120),
                         anchor="w").pack(side="left", padx=8, pady=8)

    def populate(self, rows):
        for w in self.winfo_children():
            if hasattr(w, "_is_data_row"):
                w.destroy()

        for i, row in enumerate(rows):
            bg = C["card"] if i % 2 == 0 else C["card2"]
            frame = ctk.CTkFrame(self, fg_color=bg, corner_radius=6)
            frame._is_data_row = True
            frame.pack(fill="x", padx=4, pady=1)
            for j, col in enumerate(self._columns):
                key = col.get("key", "")
                val = str(row.get(key, ""))
                color = col.get("color_fn", lambda v: C["txt"])(val)
                ctk.CTkLabel(frame, text=val, font=F["xxs"],
                             text_color=color,
                             width=col.get("width", 120),
                             anchor="w").pack(side="left", padx=8, pady=7)


class StatusBar(ctk.CTkFrame):
    """Bottom status bar with system info."""

    def __init__(self, master, **kw):
        super().__init__(master, fg_color=C["sidebar"],
                         height=30, corner_radius=0, **kw)
        self.pack_propagate(False)
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="both", expand=True, padx=16)

        PulseIndicator(row, color=C["green"], size=6).pack(side="left", padx=(0, 4))
        ctk.CTkLabel(row, text="SYSTEM ONLINE", font=F["xxs"],
                     text_color=C["green"]).pack(side="left")

        ctk.CTkLabel(row, text="AttendPro v2.4.1", font=F["xxs"],
                     text_color=C["txt3"]).pack(side="right")
        ctk.CTkLabel(row, text="│", font=F["xxs"],
                     text_color=C["txt3"]).pack(side="right", padx=8)
        ctk.CTkLabel(row, text="AI Engine Active", font=F["xxs"],
                     text_color=C["blue"]).pack(side="right")
