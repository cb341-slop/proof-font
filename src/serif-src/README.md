# Proof Serif 0.3

An experimental proportional color font derived from STIX Two Text (version 2.13, regular weight), with mathematical glyphs imported from STIX Two Math. Both source fonts are licensed under the SIL Open Font License 1.1; original license notices are included. The source fonts are distributed unmodified in this package. Proof Serif is licensed under the same OFL terms and renamed.

Proof Serif uses the Proof Mono 0.6 vocabulary and identical six-role color palettes with a separate contradiction qualifier. The generated calt (contextual alternates) feature implements all color substitution. STIX's original substitution features are replaced by calt and common f ligatures (including same-role colored variants); GPOS kerning and mark placement are retained, with kerning classes and pairs expanded across the colored glyphs. Native subscripts i/n are derived from STIX Text letter outlines; digit subscripts are modestly enlarged. This is a plain text font, not a replacement for a mathematical typesetting engine.

Sources: https://github.com/stipub/stixfonts and https://github.com/google/fonts/tree/main/ofl/stixtwotext and https://github.com/google/fonts/tree/main/ofl/stixtwomath.

## Reproduce

From the archive root, use Python 3 and FontTools; tests additionally require system HarfBuzz, Pillow, FreeType, and libraqm.

    python serif-src/build_serif.py
    python serif-src/test_serif.py serif-src/ProofSerif-v03.ttf
    python serif-src/render_serif.py

The shared Proof Mono rules are provided in font-src/build.py. Examples in font-src/examples.json are the same seven specimens used on the website.

The web subset can be rebuilt with a Brotli-enabled FontTools module: python font-src/subset_web.py serif-src/ProofSerif-v03.ttf serif-src/ProofSerif-v03.woff2.
