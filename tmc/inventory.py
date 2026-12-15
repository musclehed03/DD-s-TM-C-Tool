"""Inventory a project's UI surface: strings, tooltips, icon imports.

Deliberately simple, dependency-free extraction:
- JSON files (i18n bundles): every string value, keyed by its JSON path.
  Keys mentioning tooltip/title/aria/label are also classed as tooltips.
- Source files (.ts/.tsx/.js/.jsx/.html/.md): quoted string literals,
  plus title=/aria-label=/placeholder= attribute values as tooltips.

This is a surface inventory for risk comparison, not a parser. It will
catch user-visible copy in the common shapes and miss exotic ones; the
report says so.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

SOURCE_SUFFIXES = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".html", ".htm"}
TEXT_SUFFIXES = {".md", ".txt"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", "target", ".next", "coverage"}

_TOOLTIP_KEY = re.compile(r"tooltip|title|aria|label|placeholder|hint", re.IGNORECASE)
_ATTR = re.compile(r"""(?:title|aria-label|placeholder)\s*=\s*(?:"([^"]+)"|'([^']+)'|\{`([^`]+)`\})""")
_QUOTED = re.compile(r"""(?<![\w$])"([^"\\\n]{2,200})"|(?<![\w$])'([^'\\\n]{2,200})'""")
_IMPORT = re.compile(
    r"""import\s+(?:type\s+)?\{([^}]+)\}\s+from\s+["']([^"']+)["']""", re.DOTALL
)


@dataclass
class SurfaceItem:
    text: str
    kind: str  # "string" | "tooltip"
    location: str  # "path" or "path:key.path"


@dataclass
class IconUse:
    name: str
    package: str
    location: str


@dataclass
class Inventory:
    items: list[SurfaceItem] = field(default_factory=list)
    icons: list[IconUse] = field(default_factory=list)
    files_scanned: int = 0

    def texts(self) -> set[str]:
        return {i.text for i in self.items}

    def to_dict(self) -> dict:
        return {
            "files_scanned": self.files_scanned,
            "items": [vars(i) for i in self.items],
            "icons": [vars(i) for i in self.icons],
        }

    @classmethod
    def from_dict(cls, raw: dict) -> "Inventory":
        return cls(
            items=[SurfaceItem(**i) for i in raw.get("items", [])],
            icons=[IconUse(**i) for i in raw.get("icons", [])],
            files_scanned=raw.get("files_scanned", 0),
        )


def _walk(root: Path):
    if root.is_file():
        yield root
        return
    for p in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.is_file():
            yield p


def _json_items(node, key_path: str, location: str, out: list[SurfaceItem]) -> None:
    if isinstance(node, dict):
        for k, v in node.items():
            _json_items(v, f"{key_path}.{k}" if key_path else k, location, out)
    elif isinstance(node, list):
        for idx, v in enumerate(node):
            _json_items(v, f"{key_path}[{idx}]", location, out)
    elif isinstance(node, str) and node.strip():
        kind = "tooltip" if _TOOLTIP_KEY.search(key_path) else "string"
        out.append(SurfaceItem(text=node, kind=kind, location=f"{location}:{key_path}"))


def _source_items(text: str, location: str, inv: Inventory) -> None:
    for m in _ATTR.finditer(text):
        value = next(g for g in m.groups() if g)
        inv.items.append(SurfaceItem(text=value, kind="tooltip", location=location))
    seen: set[str] = set()
    for m in _QUOTED.finditer(text):
        value = m.group(1) or m.group(2)
        # Skip import paths, class lists, and other non-copy shapes.
        if value in seen or "/" in value and " " not in value:
            continue
        if value.startswith((".", "#", "http")) or " " not in value and len(value) < 3:
            continue
        seen.add(value)
        inv.items.append(SurfaceItem(text=value, kind="string", location=location))
    for m in _IMPORT.finditer(text):
        names, package = m.group(1), m.group(2)
        for raw in names.split(","):
            name = raw.strip().split(" as ")[0].strip()
            if name and name[0].isupper():
                inv.icons.append(IconUse(name=name, package=package, location=location))


def inventory_path(root: str | Path) -> Inventory:
    root = Path(root)
    if not root.exists():
        raise FileNotFoundError(f"no such path: {root}")
    inv = Inventory()
    for p in _walk(root):
        suffix = p.suffix.lower()
        if suffix not in SOURCE_SUFFIXES | TEXT_SUFFIXES | {".json"}:
            continue
        if ".test." in p.name or ".spec." in p.name:
            continue  # test strings are not user-visible surface
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        inv.files_scanned += 1
        rel = str(p.relative_to(root)) if root.is_dir() else p.name
        if suffix == ".json":
            try:
                _json_items(json.loads(text), "", rel, inv.items)
            except json.JSONDecodeError:
                _source_items(text, rel, inv)
        elif suffix in TEXT_SUFFIXES:
            for line in text.splitlines():
                line = line.strip().lstrip("#>-* ").strip()
                if len(line) >= 3:
                    inv.items.append(SurfaceItem(text=line, kind="string", location=rel))
        else:
            _source_items(text, rel, inv)
    return inv
