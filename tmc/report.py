"""Ranked report rendering (Markdown + JSON-able dict)."""

from __future__ import annotations

from collections import Counter

from .compare import Finding
from .inventory import Inventory
from .registry import RISK_LEVELS

DISCLAIMER = (
    "Sourced risk audit — not legal advice, not a lawyer's clearance. "
    "Verify flagged names in real trademark registers before acting. "
    "Coverage is only the registries loaded for this run: a clean report "
    "means no matches in those databases, not clearance in your trade or "
    "market. Populate the tool with your own trade-specific registry "
    "(--registry) before relying on a run outside the bundled seeds' trades."
)


def summarize(findings: list[Finding]) -> dict:
    counts = Counter(f.risk for f in findings)
    return {level: counts.get(level, 0) for level in RISK_LEVELS}


def coverage_dict(reg) -> dict:
    """What this run actually checked: the registry file, its fingerprint,
    its size, and its own description of the trade it covers."""
    if reg is None:
        return {}
    return {
        "registry_file": reg.source_name,
        "registry_sha256": reg.source_sha256,
        "protected_terms": len(reg.terms),
        "generic_terms": len(reg.generic_terms),
        "registry_note": reg.note,
    }


def report_dict(inv: Inventory, findings: list[Finding], reg=None) -> dict:
    return {
        "tool": "DD's TM/C Tool",
        "disclaimer": DISCLAIMER,
        "coverage": coverage_dict(reg),
        "files_scanned": inv.files_scanned,
        "strings_inventoried": len(inv.items),
        "icons_inventoried": len(inv.icons),
        "summary": summarize(findings),
        "findings": [f.to_dict() for f in findings],
    }


def render_markdown(inv: Inventory, findings: list[Finding], reg=None) -> str:
    summary = summarize(findings)
    lines = [
        "# DD's TM/C Tool — risk report",
        "",
        f"_{DISCLAIMER}_",
        "",
        f"Files scanned: {inv.files_scanned} · strings/tooltips inventoried: "
        f"{len(inv.items)} · icon imports: {len(inv.icons)}",
        "",
    ]
    cov = coverage_dict(reg)
    if cov:
        lines += [
            "## Coverage — what this run checked",
            "",
            f"- Registry: `{cov['registry_file']}` (sha256 `{cov['registry_sha256'][:16]}…`) — "
            f"{cov['protected_terms']} protected terms, {cov['generic_terms']} generic terms",
            f"- Registry scope: {cov['registry_note']}",
            "- Anything outside that registry's trade was **not** checked by this run.",
            "",
        ]
    lines += [
        "| Risk | Count |",
        "|---|---|",
    ]
    lines += [f"| {level} | {summary[level]} |" for level in reversed(RISK_LEVELS)]
    lines.append("")
    actionable = [f for f in findings if f.risk in ("remove", "change-advised", "nominative")]
    if not actionable:
        lines.append("No actionable flags. Generic/clear items omitted from detail.")
        return "\n".join(lines) + "\n"
    # Group by matched element: one term in 40 locales is one decision,
    # not 40 findings. Examples capped; full list lives in JSON output.
    groups: dict[tuple, list[Finding]] = {}
    for f in actionable:
        groups.setdefault((f.risk, f.matched, f.owner), []).append(f)
    for (risk, matched, owner), group in groups.items():
        first = group[0]
        lines.append(f"## [{risk}] matches {matched!r} ({owner}) — {len(group)} occurrence(s)")
        lines.append(f"- Source: {first.source}")
        if first.replacement:
            lines.append(f"- Suggested replacement: {first.replacement}")
        for f in group[:3]:
            lines.append(f"- e.g. {f.subject!r} at `{f.location}`")
        if len(group) > 3:
            lines.append(f"- …and {len(group) - 3} more (see JSON output)")
        lines.append("")
    return "\n".join(lines)
