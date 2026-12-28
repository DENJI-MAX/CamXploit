"""
CamXploit Pro - command line interface.

With no arguments (and a TTY) the interactive control-panel menu launches
automatically, mirroring the original project's interactive flow.
"""
import argparse
import sys
from pathlib import Path

from . import GITHUB_URL, ORG_NAME, __version__
from .engine import load_target_file, parse_targets
from .menu import launch_menu, run_scan
from .theme import LOGO_MODES, make_console, render_banner

EXAMPLES = f"""\
  examples:
    camxploit                        ← interactive control panel
    camxploit 192.168.1.1
    camxploit 192.168.1.1:85
    camxploit 192.168.1.0/24 --html report.html --csv out.csv
    camxploit --file targets.txt --screenshots --timeout 2
    camxploit 10.0.0.5 --no-creds --json scan.json
  --logo mark|skull|name|off     choose the startup logo
  project: {GITHUB_URL}
"""


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="camxploit",
        description=f"CamXploit Pro ({ORG_NAME}) — CCTV exposure & vulnerability scanner "
                    "(interactive menu, CIDR scanning, CVE fingerprinting, "
                    "configuration findings, HTML reports).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=EXAMPLES,
    )
    p.add_argument("target", nargs="?", help="IP, IP:PORT, CIDR (10.0.0.0/24) or hostname")
    p.add_argument("-f", "--file", help="target list file (one target per line)")
    p.add_argument("-o", "--output-dir", default="camxploit_output",
                   help="directory for reports & snapshots (default: %(default)s)")
    p.add_argument("--json", metavar="FILE", help="write JSON report")
    p.add_argument("--csv", metavar="FILE", help="write CSV report")
    p.add_argument("--html", metavar="FILE", help="write graphical HTML report")
    p.add_argument("--timeout", type=float, default=1.0, help="port connect timeout seconds (default: %(default)s)")
    p.add_argument("--threads", type=int, default=100, help="scanner thread count (default: %(default)s)")
    p.add_argument("--ports", metavar="LIST", help="extra comma-separated ports to force-check")
    p.add_argument("--no-creds", dest="test_creds", action="store_false",
                   help="skip default-credential testing")
    p.add_argument("--screenshots", action="store_true",
                   help="attempt snapshot capture from exposed MJPEG/JPEG endpoints")
    p.add_argument("--all", dest="all_reports", action="store_true",
                   help="write all report formats (json+csv+html) with timestamped names")
    p.add_argument("--menu", action="store_true",
                   help="force the interactive control-panel menu")
    p.add_argument("--logo", choices=LOGO_MODES, default="auto",
                   help="startup logo: auto, mark (B + wordmark), skull (full splash), name, off")
    p.add_argument("--no-color", action="store_true", help="disable colored output")
    p.add_argument("--quiet", action="store_true", help="minimal console output")
    p.add_argument("-y", "--yes", action="store_true",
                   help="assume authorization (skip interactive consent prompt)")
    p.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None) -> int:
    parser = build_parser()
    opts = parser.parse_args(argv)

    # interactive mode: forced with --menu, or no target given in a terminal
    if opts.menu:
        return launch_menu(opts.__dict__)
    if not opts.target and not opts.file:
        if sys.stdin.isatty():
            return launch_menu(opts.__dict__)
        parser.print_usage()
        return 2

    console = make_console(no_color=opts.no_color, quiet=opts.quiet)
    render_banner(console, __version__, opts.logo)

    targets: list[str] = []
    forced_ports: list[int] = []
    if opts.target:
        ts, fs = parse_targets(opts.target)
        targets.extend(ts)
        forced_ports.extend(fs)
    if opts.file:
        ts, fs = load_target_file(Path(opts.file))
        targets.extend(ts)
        forced_ports.extend(fs)
    if opts.ports:
        for tok in opts.ports.split(","):
            tok = tok.strip()
            if tok.isdigit() and 1 <= int(tok) <= 65535:
                forced_ports.append(int(tok))
    targets = list(dict.fromkeys(targets))
    forced_ports = list(dict.fromkeys(forced_ports))

    run_scan(console, opts, targets, forced_ports,
             assume_yes=opts.yes or not sys.stdin.isatty())
    return 0


if __name__ == "__main__":
    sys.exit(main())
