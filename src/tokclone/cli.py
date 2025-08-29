from __future__ import annotations
import argparse, json, sys
from dataclasses import asdict
from .detector import scan_paths, ScanConfig
from .report import write_json, render_html

def build_parser():
    p = argparse.ArgumentParser(prog="tokclone", description="Token-based code clone detector for Python")
    sub = p.add_subparsers(dest="cmd", required=True)

    scan = sub.add_parser("scan", help="Scan paths and produce clone JSON")
    scan.add_argument("paths", nargs="+", help="Paths to scan (files or directories)")
    scan.add_argument("--min-tokens", type=int, default=30, help="Minimum tokens in a clone region")
    scan.add_argument("--k", type=int, default=5, help="k-gram size")
    scan.add_argument("--window", type=int, default=4, help="Winnowing window size")
    scan.add_argument("--normalize", choices=["none","light","medium","aggressive"], default="medium", help="Normalization level")
    scan.add_argument("--ignore", action="append", default=[], help="Glob pattern to ignore (repeatable)")
    scan.add_argument("--out", default="clones.json", help="Path to write JSON output")

    rep = sub.add_parser("report", help="Render HTML report from JSON")
    rep.add_argument("json_path", help="Path to JSON produced by scan")
    rep.add_argument("--html", default="report.html", help="Path to write HTML report")

    return p

def cmd_scan(args):
    cfg = ScanConfig(k=args.k, window=args.window, min_tokens=args.min_tokens, normalize=args.normalize, ignore=args.ignore)
    result = scan_paths(args.paths, cfg)
    serial = {
        "files": result.files,
        "pairs": [{
            "a": asdict(p.a),
            "b": asdict(p.b),
            "length_tokens": p.length_tokens
        } for p in result.pairs],
        "project_duplication_pct": result.project_duplication_pct,
        "file_duplication": result.file_duplication,
        "config": asdict(cfg),
    }
    write_json(serial, args.out)
    print(f"Wrote {args.out} with {len(result.pairs)} clone pairs. Project duplication: {result.project_duplication_pct:.2f}%")

def cmd_report(args):
    with open(args.json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    render_html(data, args.html)
    print(f"Wrote HTML report to {args.html}")

def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.cmd == "scan":
        cmd_scan(args)
    elif args.cmd == "report":
        cmd_report(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
