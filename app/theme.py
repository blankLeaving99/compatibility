"""主题系统：支持多套配色方案，运行时切换。"""

THEMES = {
    "light": {
        "name": "浅色紫",
        "BG": "#f5f3ff",
        "PRIMARY": "#7c3aed",
        "PRIMARY_DARK": "#6d28d9",
        "TEXT": "#1f2937",
        "MUTED": "#6b7280",
        "CARD": "#ffffff",
        "CARD_ALT": "#f9fafb",
        "BORDER": "#e5e7eb",
        "SUCCESS": "#10b981",
        "PINK": "#ec4899",
    },
    "dark": {
        "name": "深邃紫",
        "BG": "#0f0f1a",
        "PRIMARY": "#a78bfa",
        "PRIMARY_DARK": "#c4b5fd",
        "TEXT": "#e5e7eb",
        "MUTED": "#9ca3af",
        "CARD": "#1f1f2e",
        "CARD_ALT": "#2a2a3d",
        "BORDER": "#374151",
        "SUCCESS": "#34d399",
        "PINK": "#f472b6",
    },
    "pink": {
        "name": "粉色少女",
        "BG": "#fff1f4",
        "PRIMARY": "#ec4899",
        "PRIMARY_DARK": "#be185d",
        "TEXT": "#1f2937",
        "MUTED": "#6b7280",
        "CARD": "#ffffff",
        "CARD_ALT": "#fdf2f8",
        "BORDER": "#fbcfe8",
        "SUCCESS": "#10b981",
        "PINK": "#db2777",
    },
    "minimal": {
        "name": "极简灰",
        "BG": "#fafafa",
        "PRIMARY": "#374151",
        "PRIMARY_DARK": "#111827",
        "TEXT": "#111827",
        "MUTED": "#6b7280",
        "CARD": "#ffffff",
        "CARD_ALT": "#f4f4f5",
        "BORDER": "#e4e4e7",
        "SUCCESS": "#059669",
        "PINK": "#db2777",
    },
}

_current = "light"


def set_theme(name: str):
    global _current
    if name in THEMES:
        _current = name


def current() -> dict:
    return THEMES[_current]


def name() -> str:
    return _current
