"""Protected-elements registry: load, validate, and look up seed data.

The registry is data, not law. Every entry carries a ``source`` saying why
it is listed so a flag can cite it. Users can point the tool at their own
registry file with the same schema to extend or replace the seed list.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

RISK_LEVELS = ("clear", "generic-functional", "nominative", "change-advised", "remove")
# Higher = worse. Used for ranking and --fail-on thresholds.
RISK_ORDER = {name: i for i, name in enumerate(RISK_LEVELS)}

_DEFAULT = Path(__file__).parent / "data" / "protected.json"


@dataclass
class Term:
    term: str
    owner: str
    kind: str
    risk: str
    source: str
    replacement: str | None = None


@dataclass
class TooltipPhrase:
    phrase: str
    owner: str
    source: str
    replacement: str | None = None


@dataclass
class IconSet:
    package: str
    license: str
    risk: str
    source: str


@dataclass
class Registry:
    terms: list[Term] = field(default_factory=list)
    generic_terms: list[str] = field(default_factory=list)
    tooltip_phrases: list[TooltipPhrase] = field(default_factory=list)
    icon_sets: list[IconSet] = field(default_factory=list)
    generic_icons: list[str] = field(default_factory=list)
    # Provenance: which file produced this registry and what it covers, so a
    # report can prove exactly what was (and was not) checked.
    source_name: str = ""
    source_sha256: str = ""
    note: str = ""

    def icon_set(self, package: str) -> IconSet | None:
        for entry in self.icon_sets:
            if entry.package == package:
                return entry
        return None


def _check_risk(risk: str, where: str) -> str:
    if risk not in RISK_ORDER:
        raise ValueError(f"{where}: unknown risk level {risk!r} (expected one of {RISK_LEVELS})")
    return risk


def load_registry(path: str | Path | None = None) -> Registry:
    """Load a registry JSON file (default: the bundled seed registry)."""
    p = Path(path) if path else _DEFAULT
    blob = p.read_bytes()
    raw = json.loads(blob.decode("utf-8"))
    if raw.get("schema") != 1:
        raise ValueError(f"{p}: unsupported registry schema {raw.get('schema')!r} (expected 1)")
    return Registry(
        source_name=p.name,
        source_sha256=hashlib.sha256(blob).hexdigest(),
        note=str(raw.get("note", "")),
        terms=[
            Term(
                term=t["term"],
                owner=t["owner"],
                kind=t.get("kind", "term"),
                risk=_check_risk(t["risk"], f"term {t['term']!r}"),
                source=t["source"],
                replacement=t.get("replacement"),
            )
            for t in raw.get("terms", [])
        ],
        generic_terms=list(raw.get("generic_terms", [])),
        tooltip_phrases=[
            TooltipPhrase(
                phrase=t["phrase"],
                owner=t["owner"],
                source=t["source"],
                replacement=t.get("replacement"),
            )
            for t in raw.get("tooltip_phrases", [])
        ],
        icon_sets=[
            IconSet(
                package=s["package"],
                license=s["license"],
                risk=_check_risk(s["risk"], f"icon set {s['package']!r}"),
                source=s["source"],
            )
            for s in raw.get("icon_sets", [])
        ],
        generic_icons=list(raw.get("generic_icons", [])),
    )
