"""
CamXploit Pro - interactive terminal menu.

Launches automatically when the tool is started without arguments in a
terminal (or forced with `camxploit --menu`). Mirrors the original
project's interactive flow: pick a target, tune settings, scan again —
with a Rich panel UI.
"""
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

from rich.panel import Panel
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table

from . import GITHUB_URL, ORG_NAME, TAGLINE, TOOL_NAME, __version__
from .engine import Engine, load_target_file, parse_targets
from .report.html_report import write_html
from .report.json_csv import write_csv, write_json
from .theme import make_console, render_banner
from .theme import LOGO_MODES
from .ui import (render_cve_table, render_findings_table, render_osint_links,
                 render_remediation, render_target_summary)

CONSENT_TEXT = (
    "CamXploit Pro actively probes network devices (port scan, service "
    "fingerprinting, and — unless disabled — default-credential checks). "
    "By continuing you confirm you own these devices or have written "
    "authorization to test them."
)

MAX_TARGETS = 4096


def default_opts(**overrides) -> SimpleNamespace:
    """Option namespace shared by CLI and menu (same fields as argparse)."""
    o = SimpleNamespace(
        target=None, file=None, output_dir="camxploit_output",
        json=None, csv=None, html=None, all_reports=False,
        timeout=1.0, threads=100, ports=None,
        test_creds=True, screenshots=False,
        no_color=False, quiet=False, yes=False, logo="auto",
    )
    for k, v in overrides.items():
        setattr(o, k, v)
    return o


def ask_consent(console, assume_yes: bool = False) -> bool:
    if assume_yes:
        return True
    if not sys.stdin.isatty():
        return True
    console.print(f"  [warn.amber]! [/]{CONSENT_TEXT}")
    return Confirm.ask("      Confirm authorization", default=False)


def open_in_file_manager(path: Path) -> None:
    try:
        if sys.platform.startswith("win"):
            os.startfile(path)  # noqa: S606
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])  # noqa: S603
        else:
            subprocess.Popen(["xdg-open", str(path)])  # noqa: S603
    except Exception:
        pass


# ---------------------------------------------------------------------------
# scan + report execution (shared with the CLI path)
# ---------------------------------------------------------------------------
def run_scan(console, opts, targets, forced_ports, assume_yes=False):
    """Consent -> engine -> reports -> console tables. Returns (results, written)."""
    if not ask_consent(console, assume_yes):
        console.print("  [dim.gray]aborted by user[/]")
        return [], []

    if len(targets) > MAX_TARGETS:
        console.print(f"  [bad.red]! [/]target list too large (>{MAX_TARGETS} hosts). Aborting.")
        return [], []

    out_dir = Path(opts.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    engine = Engine(opts)
    try:
        results = engine.run(targets, forced_ports)
    except KeyboardInterrupt:
        console.print("\n  [warn.amber]! [/]interrupted — partial results below")
        results = getattr(engine, "partial_results", [])

    written = []
    meta = {
        "tool": f"{TOOL_NAME} v{__version__} ({ORG_NAME})",
        "generated": datetime.now().isoformat(timespec="seconds"),
        "targets_requested": len(targets),
        "scan_scope": ", ".join(targets[:8]) + ("…" if len(targets) > 8 else ""),
        "timeout": opts.timeout,
        "threads": opts.threads,
        "credential_testing": opts.test_creds,
    }
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    try:
        if opts.all_reports:
            opts.json = opts.json or f"camxploit_{stamp}.json"
            opts.csv = opts.csv or f"camxploit_{stamp}.csv"
            opts.html = opts.html or f"camxploit_{stamp}.html"
        if opts.json:
            written.append(write_json(results, meta, out_dir / opts.json))
        if opts.csv:
            written.append(write_csv(results, out_dir / opts.csv))
        if opts.html:
            written.append(write_html(results, meta, out_dir / opts.html))
    except OSError as e:
        console.print(f"  [bad.red]! [/]report write failed: {e}")

    if not opts.quiet:
        render_findings_table(console, results)
        render_remediation(console, results)
        worst = [c for r in results for c in r.get("cves", [])]
        render_cve_table(console, worst)
        for r in results:
            if r.get("is_camera"):
                render_osint_links(console, r["target"])

    if written:
        console.print("  [ok.green]✔[/] reports written: " +
                      ", ".join(f"[value]{w}[/]" for w in written))
    total_cams = sum(1 for r in results if r.get("is_camera"))
    console.print(
        f"  [banner.cyan]▸[/] done — [value]{total_cams}[/] camera(s) of "
        f"[value]{len(results)}[/] target(s) analyzed\n"
    )
    return results, written


# ---------------------------------------------------------------------------
# interactive menu
# ---------------------------------------------------------------------------
class Menu:
    """Terminal control panel: target entry, settings, rescan, reports."""

    def __init__(self, console, opts=None):
        self.console = console
        self.opts = opts or default_opts()
        self.last_targets: list[str] = []
        self.last_forced: list[int] = []
        self.last_results: list[dict] = []
        self.consent_given = False

    # ---------------- prompts ----------------
    def _ask(self, text, choices=None, default=None):
        return Prompt.ask(f"  [banner.cyan]▸[/] {text}",
                          choices=choices, default=default, show_choices=False)

    # ---------------- screens ----------------
    def _settings_panel(self):
        o = self.opts
        t = Table.grid(padding=(0, 3))
        t.add_column(style="label", justify="right")
        t.add_column(style="value")
        t.add_row("1. Timeout", f"{o.timeout}s per port")
        t.add_row("2. Threads", str(o.threads))
        t.add_row("3. Credential testing", "[ok.green]ON[/]" if o.test_creds else "[bad.red]OFF[/]")
        t.add_row("4. Snapshot capture", "[ok.green]ON[/]" if o.screenshots else "[dim.gray]OFF[/]")
        t.add_row("5. Extra ports", o.ports or "—")
        t.add_row("6. Output dir", str(o.output_dir))
        t.add_row("7. Report formats", self._formats_str())
        t.add_row("8. Logo", o.logo)
        t.add_row("0. Back to main menu", "")
        self.console.print(Panel(t, title="⚙  Settings", border_style="banner.purple", expand=False))
        c = self._ask("setting to change", choices=["0", "1", "2", "3", "4", "5", "6", "7", "8"], default="0")
        if c == "1":
            self.opts.timeout = IntPrompt.ask("  [banner.cyan]▸[/] connect timeout in ms",
                                              default=int(self.opts.timeout * 1000)) / 1000.0
        elif c == "2":
            self.opts.threads = IntPrompt.ask("  [banner.cyan]▸[/] scanner threads", default=self.opts.threads)
        elif c == "3":
            self.opts.test_creds = not self.opts.test_creds
        elif c == "4":
            self.opts.screenshots = not self.opts.screenshots
        elif c == "5":
            raw = Prompt.ask("  [banner.cyan]▸[/] extra ports, comma-separated (empty = none)", default="")
            self.opts.ports = raw.strip() or None
        elif c == "6":
            self.opts.output_dir = Prompt.ask("  [banner.cyan]▸[/] output directory",
                                              default=str(self.opts.output_dir))
        elif c == "7":
            self._formats_panel()
        elif c == "8":
            self.console.print(Panel(
                "  [value]1[/] auto   [value]2[/] B mark + wordmark   [value]3[/] full skull splash\n"
                "  [value]4[/] wordmark only   [value]5[/] no logo",
                title="Logo", border_style="banner.purple", expand=False))
            pick = self._ask("logo", choices=["1", "2", "3", "4", "5"], default="1")
            self.opts.logo = {"1": "auto", "2": "mark", "3": "skull", "4": "name", "5": "off"}[pick]
            self.console.clear()
            render_banner(self.console, __version__, self.opts.logo)

    def _formats_str(self):
        o = self.opts
        on = [n for n, on in (("json", o.json), ("csv", o.csv), ("html", o.html))
              if on or o.all_reports]
        return "[ok.green]" + ", ".join(on) + "[/]" if on else "[dim.gray]none (terminal only)[/]"

    def _formats_panel(self):
        self.console.print(Panel(
            "Enable report formats written after every scan.\n"
            "  [value]1[/] JSON   [value]2[/] CSV   [value]3[/] HTML   "
            "[value]4[/] all three   [value]5[/] none (terminal only)",
            title="Report formats", border_style="banner.purple", expand=False))
        c = self._ask("format", choices=["1", "2", "3", "4", "5"], default="5")
        self.opts.json = self.opts.csv = self.opts.html = None
        self.opts.all_reports = False
        if c == "1":
            self.opts.json = "report.json"
        elif c == "2":
            self.opts.csv = "report.csv"
        elif c == "3":
            self.opts.html = "report.html"
        elif c == "4":
            self.opts.all_reports = True

    def _collect_targets(self):
        self.console.print(Panel(
            "Accepted forms:  [value]IP[/]  [value]IP:PORT[/]  [value]10.0.0.0/24[/]  "
            "[value]10.0.0.10-20[/]  [value]hostname[/]\n"
            "Multiple targets: separate with commas.  "
            "A file: type [value]@path/to/targets.txt[/]",
            title="🎯 Target input", border_style="banner.cyan", expand=False))
        raw = Prompt.ask("  [banner.cyan]▸[/] target(s)").strip()
        if not raw:
            return [], []
        targets, forced = [], []
        for tok in raw.replace(" ", ",").split(","):
            tok = tok.strip()
            if not tok:
                continue
            if tok.startswith("@"):
                p = Path(tok[1:])
                if not p.exists():
                    self.console.print(f"  [bad.red]! [/]file not found: {p}")
                    continue
                ts, fs = load_target_file(p)
                targets.extend(ts)
                forced.extend(fs)
            else:
                ts, fs = parse_targets(tok)
                targets.extend(ts)
                forced.extend(fs)
        return list(dict.fromkeys(targets)), list(dict.fromkeys(forced))

    def _show_findings(self):
        if not self.last_results:
            self.console.print("  [dim.gray]no scan results yet — run a scan first[/]")
            return
        self.console.print()
        render_findings_table(self.console, self.last_results)
        render_remediation(self.console, self.last_results)
        worst = [c for r in self.last_results for c in r.get("cves", [])]
        render_cve_table(self.console, worst)
        for r in self.last_results:
            if r.get("is_camera"):
                render_target_summary(self.console, r)
                render_osint_links(self.console, r["target"])

    def _reports_screen(self):
        if not self.last_results:
            self.console.print("  [dim.gray]no scan results yet — run a scan first[/]")
            return
        self.console.print(Panel(
            "  [value]1[/] JSON    [value]2[/] CSV    [value]3[/] HTML (graphical)\n"
            "  [value]4[/] all three (timestamped)    [value]5[/] open output folder",
            title="📄 Reports", border_style="banner.cyan", expand=False))
        c = self._ask("report", choices=["1", "2", "3", "4", "5"], default="4")
        out_dir = Path(self.opts.output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        meta = {
            "tool": f"{TOOL_NAME} v{__version__} ({ORG_NAME})",
            "generated": datetime.now().isoformat(timespec="seconds"),
            "targets_requested": len(self.last_targets),
            "scan_scope": ", ".join(self.last_targets[:8]),
            "timeout": self.opts.timeout,
            "threads": self.opts.threads,
            "credential_testing": self.opts.test_creds,
        }
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        try:
            if c == "1":
                self.console.print("  [ok.green]✔[/] " + str(write_json(self.last_results, meta, out_dir / f"camxploit_{stamp}.json")))
            elif c == "2":
                self.console.print("  [ok.green]✔[/] " + str(write_csv(self.last_results, out_dir / f"camxploit_{stamp}.csv")))
            elif c == "3":
                self.console.print("  [ok.green]✔[/] " + str(write_html(self.last_results, meta, out_dir / f"camxploit_{stamp}.html")))
            elif c == "4":
                for w in (write_json(self.last_results, meta, out_dir / f"camxploit_{stamp}.json"),
                          write_csv(self.last_results, out_dir / f"camxploit_{stamp}.csv"),
                          write_html(self.last_results, meta, out_dir / f"camxploit_{stamp}.html")):
                    self.console.print("  [ok.green]✔[/] " + str(w))
            elif c == "5":
                open_in_file_manager(out_dir)
        except OSError as e:
            self.console.print(f"  [bad.red]! [/]report write failed: {e}")

    def _help_screen(self):
        text = (
            f"[banner.cyan]{TOOL_NAME}[/] v{__version__} — {ORG_NAME} · {TAGLINE}\n"
            "[dim.gray]CCTV exposure & vulnerability scanner[/]\n\n"
            "[label]CLI mode[/]  (skip the menu)\n"
            "  [value]camxploit 192.168.1.64[/]            scan one device\n"
            "  [value]camxploit 10.0.0.0/24 --all[/]       subnet + all reports\n"
            "  [value]camxploit --file targets.txt[/]      list of targets\n\n"
            "[label]This menu[/]\n"
            "  Start scan → enter target(s), results appear in the terminal.\n"
            "  Rescan → same targets with the same settings, one keypress.\n"
            "  Settings → timeout, threads, credential tests, snapshots, ports, reports.\n\n"
            f"[label]Project[/]  [info.blue]{GITHUB_URL}[/]\n"
            "[warn.amber]Authorized testing only — devices you own or have written permission to assess.[/]"
        )
        self.console.print(Panel(text, title="❓ Help & About", border_style="dim.gray", expand=False))

    # ---------------- main loop ----------------
    def main_menu(self):
        opts = self.opts
        rows = Table.grid(padding=(0, 2))
        rows.add_column(justify="right", style="banner.cyan")
        rows.add_column()
        rows.add_row("1", "[bold]Start scan[/] — enter target(s) to assess")
        rows.add_row("2", f"[bold]Rescan last target[/]  {', '.join(self.last_targets[:3]) or '—'}")
        rows.add_row("3", "[bold]Settings[/] — timeout / threads / creds / snapshots / ports")
        rows.add_row("4", "[bold]Reports[/] — write JSON / CSV / HTML from the last scan")
        rows.add_row("5", "[bold]Show last findings[/] (overview, remediation, CVEs, per-target)")
        rows.add_row("6", "[bold]Help & about[/]")
        rows.add_row("7", "[bold]Exit[/]")

        status = Table.grid(padding=(0, 2))
        status.add_column(style="label", justify="right")
        status.add_column(style="value")
        status.add_row("creds", "[ok.green]on[/]" if opts.test_creds else "[bad.red]off[/]")
        status.add_row("snapshots", "[ok.green]on[/]" if opts.screenshots else "[dim.gray]off[/]")
        status.add_row("reports", self._formats_str())
        status.add_row("output", str(opts.output_dir))

        combined = Table.grid(padding=(1, 2))
        combined.add_column()
        combined.add_column()
        combined.add_row(rows, status)
        self.console.print(Panel(combined, title=f"◈ {ORG_NAME}  ·  {TOOL_NAME.upper()} CONTROL PANEL",
                                 border_style="banner.purple", expand=False,
                                 title_align="left"))
        return self._ask("choose", choices=["1", "2", "3", "4", "5", "6", "7"], default="1")

    def run(self):
        while True:
            self.console.print()
            choice = self.main_menu()
            if choice == "1":
                targets, forced = self._collect_targets()
                if not targets:
                    continue
                self.last_targets, self.last_forced = targets, forced
                self.consent_given = self.consent_given or (not sys.stdin.isatty())
                self.last_results, _ = run_scan(
                    self.console, self.opts, targets, forced,
                    assume_yes=self.consent_given)
                if self.last_results and sys.stdin.isatty() and not self.consent_given:
                    self.consent_given = True  # asked inside run_scan
            elif choice == "2":
                if not self.last_targets:
                    self.console.print("  [dim.gray]no previous target — use option 1 first[/]")
                    continue
                self.console.print(f"  [banner.cyan]▸[/] rescanning [value]"
                                   f"{', '.join(self.last_targets)}[/]")
                self.last_results, _ = run_scan(
                    self.console, self.opts, self.last_targets, self.last_forced,
                    assume_yes=self.consent_given or not sys.stdin.isatty())
            elif choice == "3":
                self._settings_panel()
            elif choice == "4":
                self._reports_screen()
            elif choice == "5":
                self._show_findings()
            elif choice == "6":
                self._help_screen()
            elif choice == "7":
                self.console.print("  [dim.gray]bye[/]")
                return 0


def launch_menu(opts_dict=None) -> int:
    """Entry point when camxploit runs with no target (or --menu)."""
    opts = default_opts(**(opts_dict or {}))
    console = make_console(no_color=opts.no_color, quiet=opts.quiet)
    render_banner(console, __version__, opts.logo)
    try:
        return Menu(console, opts).run()
    except KeyboardInterrupt:
        console.print("\n  [dim.gray]interrupted — bye[/]")
        return 1
