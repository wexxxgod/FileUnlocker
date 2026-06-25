import tkinter as tk
from tkinter import ttk

class AppTheme:
    BG_BASE = "#0e0e1a"
    BG_SURFACE = "#16162a"
    BG_CARD = "#1c1c36"
    BG_ELEVATED = "#242442"
    BG_HOVER = "#2a2a4e"
    BG_INPUT = "#12122a"

    BORDER_SUBTLE = "#2a2a50"
    BORDER_MUTED = "#383862"

    ACCENT_PRIMARY = "#7c3aed"
    ACCENT_PRIMARY_HOVER = "#8b5cf6"
    ACCENT_PRIMARY_GLOW = "#7c3aed40"
    ACCENT_SECONDARY = "#06b6d4"
    ACCENT_SUCCESS = "#22c55e"
    ACCENT_WARNING = "#f59e0b"
    ACCENT_DANGER = "#ef4444"
    ACCENT_INFO = "#3b82f6"

    TEXT_HEADING = "#f8f8ff"
    TEXT_BODY = "#d0d0e8"
    TEXT_MUTED = "#8888aa"
    TEXT_DISABLED = "#55557a"
    TEXT_ACCENT = "#a78bfa"

    FONT_FAMILY = "Segoe UI"
    FONT_SIZE_XS = 9
    FONT_SIZE_SM = 10
    FONT_SIZE_BASE = 11
    FONT_SIZE_LG = 14
    FONT_SIZE_XL = 22
    FONT_SIZE_XXL = 28

    PAD_SM = 4
    PAD_MD = 8
    PAD_LG = 16
    PAD_XL = 24

    @classmethod
    def apply(cls, root):
        root.configure(bg=cls.BG_BASE)
        style = ttk.Style(root)
        style.theme_use("clam")

        style.configure(".",
            background=cls.BG_BASE,
            foreground=cls.TEXT_BODY,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_BASE),
            fieldbackground=cls.BG_INPUT,
            troughcolor=cls.BG_SURFACE,
            selectbackground=cls.ACCENT_PRIMARY,
            selectforeground=cls.TEXT_HEADING,
        )

        base_style = "clam"
        style.layout("TButton", [
            ("Button.button", {"children":
                [("Button.focus", {"children":
                    [("Button.padding", {"children":
                        [("Button.label", {"side": "left", "expand": True})],
                    "sticky": "nswe"})],
                "sticky": "nswe"})],
            "sticky": "nswe"})
        ])

        btn_layout = [
            ("Button.button", {"children":
                [("Button.focus", {"children":
                    [("Button.padding", {"children":
                        [("Button.label", {"side": "left", "expand": True})],
                    "sticky": "nswe"})],
                "sticky": "nswe"})],
            "sticky": "nswe"})
        ]

        btn_kw = dict(borderwidth=0, focusthickness=0, relief="flat",
                      padding=(cls.PAD_LG, cls.PAD_MD + 2))

        style.configure("TButton", **btn_kw,
            background=cls.ACCENT_PRIMARY, foreground=cls.TEXT_HEADING,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_BASE, "bold"))
        style.map("TButton",
            background=[("active", cls.ACCENT_PRIMARY_HOVER),
                        ("disabled", cls.BG_ELEVATED)],
            foreground=[("disabled", cls.TEXT_DISABLED)])

        style.configure("Primary.TButton", **btn_kw,
            background=cls.ACCENT_PRIMARY, foreground=cls.TEXT_HEADING,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_BASE, "bold"))
        style.map("Primary.TButton",
            background=[("active", cls.ACCENT_PRIMARY_HOVER),
                        ("disabled", cls.BG_ELEVATED)],
            foreground=[("disabled", cls.TEXT_DISABLED)])

        style.configure("Danger.TButton", **btn_kw,
            background=cls.ACCENT_DANGER, foreground=cls.TEXT_HEADING,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_BASE, "bold"))
        style.map("Danger.TButton",
            background=[("active", "#dc2626"), ("disabled", cls.BG_ELEVATED)],
            foreground=[("disabled", cls.TEXT_DISABLED)])

        style.configure("Success.TButton", **btn_kw,
            background=cls.ACCENT_SUCCESS, foreground=cls.TEXT_HEADING,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_BASE, "bold"))
        style.map("Success.TButton",
            background=[("active", "#16a34a"), ("disabled", cls.BG_ELEVATED)],
            foreground=[("disabled", cls.TEXT_DISABLED)])

        style.configure("Secondary.TButton", **btn_kw,
            background=cls.BG_ELEVATED, foreground=cls.TEXT_BODY,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_BASE))
        style.map("Secondary.TButton",
            background=[("active", cls.BG_HOVER), ("disabled", cls.BG_CARD)],
            foreground=[("disabled", cls.TEXT_DISABLED)])

        style.configure("Ghost.TButton", **btn_kw,
            background=cls.BG_SURFACE, foreground=cls.TEXT_MUTED,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_SM))
        style.map("Ghost.TButton",
            background=[("active", cls.BG_HOVER)],
            foreground=[("active", cls.TEXT_BODY)])

        style.configure("TLabel",
            background=cls.BG_BASE, foreground=cls.TEXT_BODY,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_BASE))

        style.configure("Hero.TLabel",
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_XXL, "bold"),
            foreground=cls.TEXT_HEADING)

        style.configure("Title.TLabel",
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_XL, "bold"),
            foreground=cls.TEXT_HEADING)

        style.configure("Heading.TLabel",
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_LG, "bold"),
            foreground=cls.TEXT_HEADING)

        style.configure("Subheading.TLabel",
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_BASE, "bold"),
            foreground=cls.TEXT_BODY)

        style.configure("Body.TLabel",
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_BASE),
            foreground=cls.TEXT_BODY)

        style.configure("Muted.TLabel",
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_SM),
            foreground=cls.TEXT_MUTED)

        style.configure("Caption.TLabel",
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_XS),
            foreground=cls.TEXT_DISABLED)

        style.configure("Accent.TLabel",
            foreground=cls.TEXT_ACCENT,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_BASE, "bold"))

        style.configure("TFrame", background=cls.BG_BASE)
        style.configure("Surface.TFrame", background=cls.BG_SURFACE)
        style.configure("Card.TFrame", background=cls.BG_CARD)
        style.configure("Elevated.TFrame", background=cls.BG_ELEVATED)
        style.configure("Input.TFrame", background=cls.BG_INPUT)

        style.configure("TLabelFrame", background=cls.BG_BASE,
                        foreground=cls.TEXT_MUTED, borderwidth=0)
        style.configure("TLabelframe.Label",
            background=cls.BG_BASE, foreground=cls.TEXT_BODY,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_SM, "bold"))

        style.configure("Treeview",
            background=cls.BG_SURFACE, foreground=cls.TEXT_BODY,
            fieldbackground=cls.BG_SURFACE, borderwidth=0,
            rowheight=36, font=(cls.FONT_FAMILY, cls.FONT_SIZE_BASE))
        style.map("Treeview",
            background=[("selected", cls.ACCENT_PRIMARY_GLOW)],
            foreground=[("selected", cls.TEXT_HEADING)])
        style.layout("Treeview", [
            ("Treeview.treearea", {"sticky": "nswe"})
        ])

        style.configure("Treeview.Heading",
            background=cls.BG_ELEVATED, foreground=cls.TEXT_MUTED,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_SM, "bold"),
            borderwidth=0, relief="flat")
        style.map("Treeview.Heading",
            background=[("active", cls.BG_HOVER)],
            foreground=[("active", cls.TEXT_BODY)])

        style.configure("TEntry",
            fieldbackground=cls.BG_INPUT, foreground=cls.TEXT_BODY,
            insertcolor=cls.ACCENT_PRIMARY, insertwidth=2,
            bordercolor=cls.BORDER_SUBTLE, borderwidth=1,
            padding=(cls.PAD_MD, cls.PAD_SM + 2),
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_BASE))
        style.map("TEntry",
            bordercolor=[("focus", cls.ACCENT_PRIMARY)],
            fieldbackground=[("focus", cls.BG_INPUT)])

        style.configure("TNotebook", background=cls.BG_BASE, borderwidth=0)
        style.configure("TNotebook.Tab",
            background=cls.BG_SURFACE, foreground=cls.TEXT_MUTED,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_BASE),
            padding=(cls.PAD_XL, cls.PAD_MD + 4),
            borderwidth=0)
        style.map("TNotebook.Tab",
            background=[("selected", cls.BG_CARD)],
            foreground=[("selected", cls.TEXT_HEADING)])

        style.configure("Vertical.TScrollbar",
            background=cls.BG_ELEVATED, bordercolor=cls.BG_BASE,
            arrowcolor=cls.TEXT_MUTED, troughcolor=cls.BG_SURFACE,
            width=12, relief="flat", borderwidth=0)
        style.map("Vertical.TScrollbar",
            background=[("active", cls.BG_HOVER)],
            arrowcolor=[("active", cls.TEXT_BODY)])

        style.configure("Horizontal.TScale",
            background=cls.BG_BASE, troughcolor=cls.BG_ELEVATED)

        style.configure("Red.Horizontal.TProgressbar",
            background=cls.ACCENT_DANGER, troughcolor=cls.BG_ELEVATED,
            borderwidth=0)
        style.configure("Green.Horizontal.TProgressbar",
            background=cls.ACCENT_SUCCESS, troughcolor=cls.BG_ELEVATED,
            borderwidth=0)
        style.configure("Purple.Horizontal.TProgressbar",
            background=cls.ACCENT_PRIMARY, troughcolor=cls.BG_ELEVATED,
            borderwidth=0)

        style.configure("TSeparator", background=cls.BORDER_SUBTLE)

        style.configure("StatusLabel.TLabel",
            background=cls.BG_SURFACE, foreground=cls.TEXT_MUTED,
            font=(cls.FONT_FAMILY, cls.FONT_SIZE_XS),
            padding=(cls.PAD_MD, cls.PAD_SM))
