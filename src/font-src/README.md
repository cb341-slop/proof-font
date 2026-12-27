# Proof Mono v0.6

A structure-only OpenType font based on DejaVu Sans Mono (license included). The font uses contextual and single substitution lookups to color local mathematical proof markers. Pair matching, endpoint tokens and ligature expansion have been removed.

The only feature is calt; it is enabled by default in engines that support contextual alternates. Disable calt to disable highlighting. Six primary roles distinguish assumptions, cases, introductions/constructions, goals, deductions, and justifications. A separate crimson qualifier marks “for contradiction”. COLR/CPAL provides light and dark palettes. No browser script or external parser is needed.

Version 0.6 reduces false positives by leaving conjunctions, generic quantifier phrases and “we have” / “we obtain” uncolored. Justifications such as “since” and “because” share the reference role. Goal phrases are restored, construction cues share green with object introductions, and all end marks are uncolored. Subscript outlines are 18% larger at unchanged advance.

The finite vocabulary is lexical, not semantic: it cannot check truth, proof validity, actual scope or ambiguity, and a phrase split across shaping runs may not match.

## Reproduce

Requires Python 3 and FontTools. The shaping tests use system HarfBuzz on Linux; the raster tests use Pillow with FreeType and libraqm.

    python build.py
    python test.py
    python render_test.py

Seven proof examples in examples.json and four verified narrow-width renders (light and dark) are included. The distributivity proof is adapted from Exploring notations for proofs, supplied by the project owner. The other proofs are original examples of standard mathematical arguments.

The web subset can be rebuilt with the Brotli-enabled FontTools module: python subset_web.py ProofMono-v06.ttf ProofMono-v06.woff2.
