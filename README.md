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

## First customer

[Flow-Tube: Dollhouse Deviants Tuned](https://github.com/musclehed03/Flow-Desktop) — our own music-video-first player gets audited first, in the open.

## Honest limits

This tool produces a sourced risk audit. It is **not** legal advice and not a lawyer's clearance. Trademark checks query/link real registers (USPTO etc.) rather than guessing.

---

Built by Sonja Kelley / Dollhouse Deviants.
