"""Screenshot confusion check: perceptual-hash similarity.

Compares two UI screenshots (ours vs. a big-box player's) with an
average hash (aHash): downscale to 16x16 grayscale, threshold at the
mean, compare bit patterns by Hamming distance. High similarity means
"a human should do the side-by-side confusion look" — layout that is
functional converges legitimately, so similarity alone is not
infringement and this check never claims it is.

Requires Pillow (optional dependency); everything else in the tool is
stdlib-only.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

HASH_SIZE = 16  # 16x16 = 256-bit hash


@dataclass
class ConfusionResult:
    similarity: float  # 0..1, 1 = identical hash
    hamming_distance: int
    verdict: str  # "distinct" | "review" | "very-similar"
    note: str

    def to_dict(self) -> dict:
        return vars(self)


def average_hash(image_path: str | Path) -> int:
    try:
        from PIL import Image
    except ImportError as exc:  # pragma: no cover - environment dependent
        raise RuntimeError(
            "screenshot check needs Pillow: pip install pillow"
        ) from exc
    with Image.open(image_path) as img:
        small = img.convert("L").resize((HASH_SIZE, HASH_SIZE))
        pixels = list(small.getdata())
    mean = sum(pixels) / len(pixels)
    bits = 0
    for px in pixels:
        bits = (bits << 1) | (1 if px >= mean else 0)
    return bits


def compare_screenshots(ours: str | Path, theirs: str | Path) -> ConfusionResult:
    distance = bin(average_hash(ours) ^ average_hash(theirs)).count("1")
    total = HASH_SIZE * HASH_SIZE
    similarity = 1.0 - distance / total
    if similarity >= 0.92:
        verdict = "very-similar"
    elif similarity >= 0.80:
        verdict = "review"
    else:
        verdict = "distinct"
    return ConfusionResult(
        similarity=round(similarity, 4),
        hamming_distance=distance,
        verdict=verdict,
        note=(
            "Perceptual similarity only. Functional layout convergence is "
            "legitimate; trade-dress risk needs a human side-by-side look "
            "at distinctive, nonfunctional arrangement + branding."
        ),
    )
