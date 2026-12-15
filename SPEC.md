# DD's TM/C Tool — spec (Sonja, 2026-12-12)

Sonja's words: "maybe we even need to make a TM/C Tool = Trade Mark / Copyright Checker Tool. A lot of Big Box Web Players (Spotify, Apple music, Tidal, YouTube Music, etc....have TM'd or copyright on their Interfaces, Buttons, text generation, tool tip pop ups, etc...sometimes its the smallest things...but we've NEVER checked this...."

## Why
Flow-Tuned is a music-video-first player in a field of trademarked/copyrighted interfaces (Spotify, Apple Music, TIDAL, YouTube Music, etc.). Small things — button shapes/labels, tooltip wording, icon glyphs, layout trade dress, generated text — can infringe. Never audited.

## What the tool does
1. Inventory our surface: every UI string (tooltips, labels, empty states), icon, button treatment, layout pattern, color/brand element in Flow-Tuned (and reusable for other DD projects).
2. Compare against known protected elements of big-box players: trademarked names/terms, copyrighted text, patented/trade-dress UI patterns, icon sets.
3. Flag risk per item: clear / generic-functional (not protectable) / similar-change-advised / likely-infringing-remove, with source cited per flag.
4. Suggest original replacements in DD voice/palette.
5. Re-runnable: each release, scan diff of new strings/icons/components.

## Limits (honest)
- Baxter/tool is not a lawyer; output is a risk audit with sources, not legal advice or clearance.
- Trademark search needs real registers (USPTO TESS etc.) — tool should query/link them, not guess.
- Functional/generic UI (a play triangle, a seek bar) is generally not protectable; expression/trade dress/branding is where risk lives.

## First run scope (proposed)
Flow-Tuned current tree: i18n strings + tooltips, icon set, player/queue/library layouts, names (Deviant Controls, Sensory Suite, etc.), promo/README copy. Report ranked by risk.
