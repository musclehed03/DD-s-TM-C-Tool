[![DD's TM/C Tool](card-repo.png)](https://github.com/musclehed03)

[github.com/musclehed03](https://github.com/musclehed03) · [dollhousedeviants.com](https://dollhousedeviants.com)

# DD's TM/C Tool

**Trademark / Copyright Checker for app interfaces — the check devs miss at first.**

Big-box players (Spotify, Apple Music, TIDAL, YouTube Music, …) hold trademarks and copyrights on pieces of their interfaces: button treatments, tooltip wording, generated text, icon glyphs, layout trade dress. Sometimes it's the smallest things. Most devs and startups never check — until a letter arrives.

DD's TM/C Tool inventories your app's surface and flags the risk before that happens.

## What it checks

- **UI strings** — labels, tooltips, empty states, generated text
- **Icons & glyphs** — distinctive vs. generic-functional
- **Buttons & controls** — branded treatments vs. standard patterns
- **Layouts** — trade-dress similarity to protected interfaces
- **Names** — feature/product names against trademark registers

## How it reports

Every item is flagged with a source cited:

- **Clear** — original or unprotectable
- **Generic / functional** — a play triangle, a seek bar: not protectable, no action
- **Change advised** — similar enough to a protected element to rework
- **Remove** — likely infringing as-is

…with an original replacement suggested for anything flagged.

## Surfaces

- **CLI** — run it in CI; fail the build when a new string trips a flag
- **Diff mode** — each release, only new/changed UI gets checked
- **Web/app front end** — point it at a repo or upload screenshots, get a ranked report (planned)

## Usage (v0.1.0, Python 3.10+, stdlib-only; Pillow optional for screenshots)

```bash
python3 -m tmc scan path/to/app                 # ranked Markdown report
python3 -m tmc scan path/to/app --format json --fail-on change-advised   # CI gate
python3 -m tmc inventory path/to/app -o inventory.json
python3 -m tmc diff old-inventory.json new-inventory.json
python3 -m tmc uspto "Daily Mix"                # USPTO register lookup handoff
python3 -m tmc screenshot ours.png theirs.png   # perceptual-hash confusion check
python3 -m unittest discover -s tests           # test suite
```

What v0.1.0 actually does:

- **String/tooltip inventory** from i18n JSON and TS/TSX/JS/HTML source
  (test files excluded — not user-visible surface).
- **Term comparison** against a sourced seed registry
  (`tmc/data/protected.json`, from the 2026-12-12 Flow-Tuned first run;
  bring your own with `--registry`). Whole-phrase matching: generic "Mix"
  never trips "Daily Mix".
- **Tooltip phrase comparison** — similarity scoring against known
  protected tooltip wording vs. generic functional phrasing.
- **Icon glyph detection** — icon imports checked against known icon-set
  licenses (e.g. Lucide ISC = clear); brand/unknown sets flagged.
- **USPTO lookup interface** — honest offline handoff to USPTO Trademark
  Search; it never guesses register status. A provider with real API
  access can implement the same interface later.
- **Screenshot confusion check** — average-hash similarity; high scores
  mean "human side-by-side look advised," never "infringing."

## First customer

[Flow-Tube: Dollhouse Deviants Tuned](https://github.com/musclehed03/Flow-Desktop) — our own music-video-first player gets audited first, in the open.

## Bring your own database — coverage is only what you feed it

**This tool only checks against the registries you give it.** A clean report means "no matches in the databases loaded for this run" — nothing more. It does not mean your product is clear in your market, your country, or anyone else's.

The bundled seed registries cover the trades they were built from, and no others:

- `tmc/data/protected.json` — big music-player interfaces (Spotify, Apple, TIDAL, YouTube Music…), from a music-player audit.
- `tmc/data/protected-visualizers.json` — audio-visualizer products and terminology (SoundSpectrum, MilkDrop, projectM, VJ software…), from a visualizer-app audit.

If your product lives in a different trade — sports, food, finance, tennis websites, anything — **populate the tool with your own trade-specific registry** (same JSON schema, passed with `--registry`) before trusting a run. Marks are trade-specific: a name that is free in music software may be registered and defended in yours. Skipping this step and treating a clean report as clearance for your market is using the tool wrong, and the miss is on the database you didn't bring, not on the tool.

## Honest limits

This tool produces a sourced risk audit. It is **not** legal advice and not a lawyer's clearance. Trademark checks query/link real registers (USPTO etc.) rather than guessing.

---

Built by Sonja Kelley / Dollhouse Deviants.
