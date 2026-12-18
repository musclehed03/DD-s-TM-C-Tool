"""CLI: scan / inventory / diff / uspto / screenshot.

Examples:
    python -m tmc scan path/to/app
    python -m tmc scan path/to/app --format json --fail-on change-advised
    python -m tmc inventory path/to/app -o inventory.json
    python -m tmc diff old-inventory.json new-inventory.json
    python -m tmc uspto "Daily Mix"
    python -m tmc screenshot ours.png theirs.png
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .compare import diff_inventories, run_checks
from .inventory import Inventory, inventory_path
from .registry import RISK_LEVELS, RISK_ORDER, load_registry
from .report import render_markdown, report_dict
from .screenshot import compare_screenshots
from .uspto import UsptoOfflineProvider


def _cmd_scan(args) -> int:
    reg = load_registry(args.registry)
    inv = inventory_path(args.path)
    findings = run_checks(inv, reg)
    if args.format == "json":
        print(json.dumps(report_dict(inv, findings, reg), indent=2))
    else:
        print(render_markdown(inv, findings, reg))
    if args.fail_on:
        threshold = RISK_ORDER[args.fail_on]
        if any(RISK_ORDER[f.risk] >= threshold for f in findings):
            return 1
    return 0


def _cmd_inventory(args) -> int:
    inv = inventory_path(args.path)
    payload = json.dumps(inv.to_dict(), indent=2)
    if args.output:
        Path(args.output).write_text(payload + "\n", encoding="utf-8")
        print(f"wrote {args.output}: {len(inv.items)} strings, {len(inv.icons)} icons")
    else:
        print(payload)
    return 0


def _cmd_diff(args) -> int:
    old = Inventory.from_dict(json.loads(Path(args.old).read_text(encoding="utf-8")))
    new = Inventory.from_dict(json.loads(Path(args.new).read_text(encoding="utf-8")))
    print(json.dumps(diff_inventories(old, new), indent=2))
    return 0


def _cmd_uspto(args) -> int:
    result = UsptoOfflineProvider().lookup(args.term)
    print(json.dumps(result.to_dict(), indent=2))
    return 0


def _cmd_screenshot(args) -> int:
    try:
        result = compare_screenshots(args.ours, args.theirs)
    except (RuntimeError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result.to_dict(), indent=2))
    return 1 if result.verdict == "very-similar" else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tmc", description="DD's TM/C Tool")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("scan", help="inventory + risk-check a project path")
    p.add_argument("path")
    p.add_argument("--format", choices=("md", "json"), default="md")
    p.add_argument("--registry", help="custom registry JSON (same schema as bundled seed)")
    p.add_argument("--fail-on", choices=RISK_LEVELS, help="exit 1 if any finding at/above this risk (CI gate)")
    p.set_defaults(func=_cmd_scan)

    p = sub.add_parser("inventory", help="dump the UI-surface inventory as JSON")
    p.add_argument("path")
    p.add_argument("-o", "--output")
    p.set_defaults(func=_cmd_inventory)

    p = sub.add_parser("diff", help="diff two inventory JSON files (release diff mode)")
    p.add_argument("old")
    p.add_argument("new")
    p.set_defaults(func=_cmd_diff)

    p = sub.add_parser("uspto", help="USPTO trademark-register lookup handoff for a term")
    p.add_argument("term")
    p.set_defaults(func=_cmd_uspto)

    p = sub.add_parser("screenshot", help="perceptual-hash confusion check between two screenshots")
    p.add_argument("ours")
    p.add_argument("theirs")
    p.set_defaults(func=_cmd_screenshot)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
