"""Trademark-register lookup interface (USPTO first).

Honest stub by design: there is no free, keyless USPTO search API this
tool can call without an account, and guessing register status would be
worse than useless. The offline provider therefore returns
``manual_lookup_required`` with the official search entry point and the
exact term to enter — it never fabricates a result. A future provider
(with the user's own API access) implements the same interface.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol
from urllib.parse import quote_plus

USPTO_TRADEMARK_SEARCH = "https://tmsearch.uspto.gov/search/search-information"


@dataclass
class LookupResult:
    term: str
    status: str  # "manual_lookup_required" | "found" | "not_found" | "error"
    register: str
    url: str
    note: str

    def to_dict(self) -> dict:
        return vars(self)


class TrademarkProvider(Protocol):
    name: str

    def lookup(self, term: str) -> LookupResult: ...


class UsptoOfflineProvider:
    """Builds the official USPTO Trademark Search handoff for a term."""

    name = "USPTO Trademark Search (offline handoff)"

    def lookup(self, term: str) -> LookupResult:
        term = term.strip()
        if not term:
            raise ValueError("lookup term must not be empty")
        return LookupResult(
            term=term,
            status="manual_lookup_required",
            register="USPTO",
            url=USPTO_TRADEMARK_SEARCH,
            note=(
                f"Open USPTO Trademark Search and search {term!r} "
                "(word mark, live marks first; check the goods/services "
                "classes for software/music). This tool does not guess "
                "register status."
            ),
        )


def search_url_hint(term: str) -> str:
    """A shareable hint URL carrying the term for a human to paste/search."""
    return f"{USPTO_TRADEMARK_SEARCH} (search term: {quote_plus(term.strip())})"
