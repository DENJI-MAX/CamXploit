"""
Bavon Security - terminal theme, logo and banner.

Palette: crimson accent on bone-white over charcoal. The logo is the
Bavon "B" letter mark; the full skull is available as a splash.
"""
import sys

from rich.console import Console
from rich.rule import Rule
from rich.table import Table
from rich.text import Text
from rich.theme import Theme

from . import GITHUB_URL, ORG_NAME, TAGLINE, __author__, __version__
from .art import B_MARK_ART, NAME_ART, SKULL_ART, bmark_segments, skull_segments

BAVON_THEME = Theme({
    # brand
    "brand.red":     "bold #ff3b4e",
    "brand.bone":    "bold #f2f0e6",
    "brand.steel":   "#8fb8de",
    # legacy style keys (used across modules) re-mapped to the Bavon palette
    "banner.pink":   "bold #ff3b4e",
    "banner.cyan":   "bold #f2f0e6",
    "banner.purple": "bold #ff3b4e",
    "banner.yellow": "bold #ffb300",
    "ok.green":      "bold #00ff9c",
    "warn.amber":    "bold #ffb300",
    "bad.red":       "bold #ff3b4e",
    "info.blue":     "#38b6ff",
    "dim.gray":      "dim #7a7a8c",
    "brand.purple":  "bold #ff8a95",
    "title.cyan":    "bold #f2f0e6",
    "label":         "#9aa0b5",
    "value":         "#e8e9f0",
    # logo art
    "skull.bone":    "bold #f2f0e6",
    "skull.shade":   "#b9b6ac",
    "skull.dark":    "#ff3b4e",
    "skull.dim":     "#6f6a66",
})

LOGO_MODES = ("auto", "mark", "skull", "name", "off")
MIN_SKULL_WIDTH = len(SKULL_ART[0]) + 2


def make_console(no_color: bool = False, quiet: bool = False) -> Console:
    kwargs = dict(theme=BAVON_THEME, highlight=False, soft_wrap=True)
    if no_color:
        kwargs["no_color"] = True
        kwargs["color_system"] = None
    if quiet or not sys.stdout.isatty():
        kwargs["force_terminal"] = False
    return Console(**kwargs)


# ---------------------------------------------------------------------------
# logo blocks
# ---------------------------------------------------------------------------
def _skull_text(pad: int) -> Text:
    t = Text()
    for line in SKULL_ART:
        for seg, style in skull_segments(line):
            t.append(" " * pad + seg, style=style)
            pad = 0
        t.append("\n")
    return t


def _bmark_text(pad: int) -> Text:
    t = Text()
    for line in B_MARK_ART:
        for seg, style in bmark_segments(line):
            t.append(" " * pad + seg, style=style)
            pad = 0
        t.append("\n")
    return t


def _wordmark_text(pad: int) -> Text:
    t = Text()
    for line in NAME_ART:
        t.append(" " * pad + line + "\n", style="brand.red")
    return t


def _info_text(prefix: str = "") -> Text:
    t = Text()
    t.append(prefix + "CAMXPLOIT PRO\n", style="bold banner.yellow")
    t.append(prefix + f"v{__version__}  ·  CCTV Exposure & Vulnerability Scanner\n", style="dim.gray")
    t.append(prefix + f"{ORG_NAME}  ·  {TAGLINE}\n", style="brand.steel")
    return t


def logo_text(console: Console, version: str, mode: str = "auto") -> Text:
    """Build the complete logo + wordmark as one Text block."""
    width = console.width
    if mode == "auto":
        mode = "skull" if (width >= MIN_SKULL_WIDTH and console.size.height >= 30
                           and sys.stdout.isatty()) else "mark"
    if mode not in LOGO_MODES or mode == "off":
        return Text()

    name_w = max(len(l) for l in NAME_ART)
    mark_w = max(len(l) for l in B_MARK_ART)
    out = Text()

    if mode == "skull":
        out.append(_skull_text(max(0, (width - len(SKULL_ART[0])) // 2)))
        out.append("\n")
        out.append(_wordmark_text(max(0, (width - name_w) // 2)))
        out.append("\n")
        out.append(_info_text(" " * max(0, (width - name_w) // 2)))
        return out

    if mode == "name":
        out.append(_wordmark_text(max(0, (width - name_w) // 2)))
        out.append("\n")
        out.append(_info_text(" " * max(0, (width - name_w) // 2)))
        return out

    # "mark": B letter mark + wordmark, side by side when there is room
    right_rows = [Text("")] + [Text(l, style="brand.red") for l in NAME_ART] + [Text("")]
    info_rows = [
        Text("CAMXPLOIT PRO", style="bold banner.yellow"),
        Text(f"v{version}  ·  CCTV Exposure & Vulnerability Scanner", style="dim.gray"),
        Text(f"{ORG_NAME}  ·  {TAGLINE}", style="brand.steel"),
    ]
    right_rows += info_rows
    gap = 4 if width >= mark_w + 4 + name_w + 2 else 3

    if width >= mark_w + gap + name_w + 2:
        pad = max(0, (width - (mark_w + gap + name_w)) // 2)
        for i in range(max(len(B_MARK_ART), len(right_rows))):
            if i < len(B_MARK_ART):
                for seg, style in bmark_segments(B_MARK_ART[i]):
                    out.append(" " * pad + seg if seg else seg, style=style)
                    pad = 0
                out.append(" " * gap)
            else:
                out.append(" " * (mark_w + gap))
            if i < len(right_rows):
                out.append(right_rows[i])
            out.append("\n")
        return out

    out.append(_bmark_text(max(0, (width - mark_w) // 2)))
    out.append("\n")
    out.append(_wordmark_text(max(0, (width - name_w) // 2)))
    out.append("\n")
    npad = " " * max(0, (width - name_w) // 2)
    for row in info_rows:
        out.append(npad)
        out.append(row)
        out.append("\n")
    return out


def render_banner(console: Console, version: str, logo: str = "auto") -> None:
    """Logo + wordmark + info block + authorization notice."""
    art = logo_text(console, version, logo)
    if art.plain:
        console.print(art)

    info = Table.grid(padding=(0, 2))
    info.add_column(style="label", justify="right")
    info.add_column(style="value")
    info.add_row("VERSION", f"[banner.cyan]{version}[/]")
    info.add_row("Author", f"[brand.purple]{__author__}[/]")
    info.add_row("GitHub", f"[info.blue underline]{GITHUB_URL}[/]")
    console.print(info, justify="center")

    console.print()
    warn = Text()
    warn.append("[!] ", style="warn.amber")
    warn.append("Authorized testing only — devices you own or have written "
                "permission to assess.", style="warn.amber")
    console.print(warn, justify="center")
    console.print(Rule(style="brand.red"))
    console.print()


def status_chip(console: Console, text: str, style: str = "info.blue") -> None:
    console.print(f"  [{style}]▸[/{style}] {text}")
