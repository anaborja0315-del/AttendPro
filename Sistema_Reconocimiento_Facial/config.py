APP_NAME = "AttendPro"
APP_VERSION = "2.4.1"
APP_SUBTITLE = "AI-Powered Attendance Intelligence"
FULL_SYSTEM_NAME = "Sistema Inteligente de Control de Asistencia con Reconocimiento Facial"
INSTITUTION = "Universidad Tecnológica Nacional"
DB_PATH = "attendpro.db"

C = {
    "bg":          "#070b14",
    "bg2":         "#0a0f1e",
    "bg3":         "#0d1524",
    "card":        "#0f1a2e",
    "card2":       "#111e33",
    "sidebar":     "#060a15",
    "sidebar_act": "#0c1830",
    "sidebar_hov": "#0a1428",

    "blue":    "#00aaff",
    "cyan":    "#00d4ff",
    "purple":  "#7b2fff",
    "green":   "#00e676",
    "orange":  "#ff6d00",
    "red":     "#ff1744",
    "yellow":  "#ffd600",
    "teal":    "#00bcd4",

    "txt":     "#e8f0fe",
    "txt2":    "#8892b0",
    "txt3":    "#4a5568",

    "border":  "#162040",
    "border2": "#1e2d4d",
    "glow":    "#00aaff22",
}

F = {
    "xl":   ("Segoe UI", 28, "bold"),
    "lg":   ("Segoe UI", 20, "bold"),
    "md":   ("Segoe UI", 15, "bold"),
    "sm":   ("Segoe UI", 13, "bold"),
    "body": ("Segoe UI", 12),
    "xs":   ("Segoe UI", 11),
    "xxs":  ("Segoe UI", 10),
    "num":  ("Segoe UI", 32, "bold"),
    "num2": ("Segoe UI", 22, "bold"),
    "logo": ("Segoe UI", 18, "bold"),
    "mono": ("Consolas", 11),
}

WIN = {"w": 1440, "h": 880, "sidebar": 248}

MENU = [
    {"id": "dashboard",    "icon": "⬡",  "label": "Dashboard",         "badge": None},
    {"id": "register",     "icon": "◈",  "label": "Register Student",   "badge": None},
    {"id": "recognition",  "icon": "◉",  "label": "Live Recognition",   "badge": "LIVE"},
    {"id": "attendance",   "icon": "◧",  "label": "Attendance",         "badge": None},
    {"id": "analytics",    "icon": "◈",  "label": "Analytics",          "badge": None},
    {"id": "alerts",       "icon": "◬",  "label": "Smart Alerts",       "badge": "3"},
    {"id": "reports",      "icon": "◫",  "label": "Reports",            "badge": None},
    {"id": "insights",     "icon": "◎",  "label": "AI Insights",        "badge": "NEW"},
    {"id": "settings",     "icon": "◉",  "label": "Settings",           "badge": None},
    {"id": "account",      "icon": "◑",  "label": "Account",            "badge": None},
]

DEMO = {
    "total_students":    847,
    "present_today":     763,
    "absent_today":      84,
    "accuracy":          97.3,
    "active_cameras":    12,
    "recognitions_today":1247,
    "avg_time_ms":       340,
    "attendance_rate":   90.1,
}
