"""Compare an inventoried surface against the protected-elements registry.

Three checks:
1. Term matching — whole-phrase, case-insensitive matches of registry
   terms inside UI strings/tooltips. A generic term alone (e.g. "Mix")
   never trips a longer protected phrase (e.g. "Daily Mix").
2. Tooltip phrase comparison — normalized similarity (difflib ratio +
   token Jaccard) between our tooltips and known protected tooltip
   wording. Exact/near-exact matches to a named owner's phrase flag
   change-advised; generic functional phrasing stays generic-functional.
3. Icon glyph detection — icon imports grouped by package, checked
   against known icon-set licenses; individual glyphs classed
   generic-functional vs. unclassified (needs a human glyph look).
"""

from __future__ import annotations

import difflib
import re
from dataclasses import dataclass

from .inventory import Inventory
from .registry import Registry, RISK_ORDER

TOOLTIP_SIMILARITY_THRESHOLD = 0.82


@dataclass
class Finding:
    risk: str
    subject: str  # the string / tooltip / icon that was flagged
    matched: str  # registry term/phrase/package it matched
    owner: str
    source: str
    location: str
    replacement: str | None = None
    detail: str = ""

    def to_dict(self) -> dict:
        return vars(self)


def _phrase_pattern(phrase: str) -> re.Pattern:
    return re.compile(r"(?<![\w])" + re.escape(phrase) + r"(?![\w])", re.IGNORECASE)


def check_terms(inv: Inventory, reg: Registry) -> list[Finding]:
    findings: list[Finding] = []
    patterns = [(t, _phrase_pattern(t.term)) for t in reg.terms]
    for item in inv.items:
        for term, pattern in patterns:
            if pattern.search(item.text):
                findings.append(
                    Finding(
                        risk=term.risk,
                        subject=item.text,
                        matched=term.term,
                        owner=term.owner,
                        source=term.source,
                        location=item.location,
                        replacement=term.replacement,
                        detail=f"{term.kind} in {item.kind}",
                    )
                )
    return findings


def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", text.lower()).strip()


def phrase_similarity(a: str, b: str) -> float:
    """0..1 similarity: max of sequence ratio and token Jaccard."""
    na, nb = _normalize(a), _normalize(b)
    if not na or not nb:
        return 0.0
    ratio = difflib.SequenceMatcher(None, na, nb).ratio()
    ta, tb = set(na.split()), set(nb.split())
    jaccard = len(ta & tb) / len(ta | tb) if ta | tb else 0.0
    return max(ratio, jaccard)


def check_tooltips(inv: Inventory, reg: Registry) -> list[Finding]:
    findings: list[Finding] = []
    for item in inv.items:
        if item.kind != "tooltip":
            continue
        for known in reg.tooltip_phrases:
            sim = phrase_similarity(item.text, known.phrase)
            if sim < TOOLTIP_SIMILARITY_THRESHOLD:
                continue
            generic = known.owner == "generic"
            findings.append(
                Finding(
                    risk="generic-functional" if generic else "change-advised",
                    subject=item.text,
                    matched=known.phrase,
                    owner=known.owner,
                    source=known.source,
                    location=item.location,
                    replacement=known.replacement,
                    detail=f"tooltip similarity {sim:.2f}",
                )
            )
    return findings


def check_icons(inv: Inventory, reg: Registry) -> list[Finding]:
    findings: list[Finding] = []
    generic = set(reg.generic_icons)
    seen: set[tuple[str, str]] = set()
    for icon in inv.icons:
        key = (icon.package, icon.name)
        if key in seen:
            continue
        seen.add(key)
        icon_set = reg.icon_set(icon.package)
        if icon_set is None:
            # Only flag external packages that look like icon libraries; an
            # unknown component import — or our own local icon component —
            # is not a glyph risk by itself.
            external = not icon.package.startswith((".", "/", "@/"))
            if external and ("icon" in icon.package.lower() or "lucide" in icon.package.lower()):
                findings.append(
                    Finding(
                        risk="change-advised",
                        subject=icon.name,
                        matched=icon.package,
                        owner="unknown icon set",
                        source="Icon package not in registry; license/trademark status unchecked — verify before shipping.",
                        location=icon.location,
                    )
                )
            continue
        if icon.name in generic and icon_set.risk == "clear":
            risk, detail = "generic-functional", f"generic glyph, {icon_set.license} set"
        else:
            risk = icon_set.risk
            detail = f"{icon_set.license} set" + (
                "" if icon.name in generic else "; glyph not in generic list — human glyph comparison advised"
            )
        findings.append(
            Finding(
                risk=risk,
                subject=icon.name,
                matched=icon.package,
                owner=icon_set.package,
                source=icon_set.source,
                location=icon.location,
                detail=detail,
            )
        )
    return findings


def run_checks(inv: Inventory, reg: Registry) -> list[Finding]:
    findings = check_terms(inv, reg) + check_tooltips(inv, reg) + check_icons(inv, reg)
    # De-duplicate identical flags (same subject/match/location), rank worst first.
    unique: dict[tuple, Finding] = {}
    for f in findings:
        unique.setdefault((f.risk, f.subject, f.matched, f.location), f)
    return sorted(unique.values(), key=lambda f: (-RISK_ORDER[f.risk], f.subject.lower()))


def diff_inventories(old: Inventory, new: Inventory) -> dict:
    """Release diff mode: only new/changed surface needs a fresh check."""
    old_texts, new_texts = old.texts(), new.texts()
    old_icons = {(i.package, i.name) for i in old.icons}
    new_icons = {(i.package, i.name) for i in new.icons}
    return {
        "added_strings": sorted(new_texts - old_texts),
        "removed_strings": sorted(old_texts - new_texts),
        "added_icons": sorted(f"{p}:{n}" for p, n in new_icons - old_icons),
        "removed_icons": sorted(f"{p}:{n}" for p, n in old_icons - new_icons),
    }
