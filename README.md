
# Proof Mono / Serif

Syntax highlighting for mathematical proofs. It is just a font. Well, two.

Proof Mono and Proof Serif are experimental typefaces that annotate lexical cues in mathematical prose using OpenType. Words such as “suppose”, “let”, “since”, and “thus” are colored directly by the font. No parser, JavaScript, or additional markup is required.

[Demo](https://cb341-slop.github.io/proof-font/) · [Technical note](https://cb341-slop.github.io/proof-font/technical.html)

## Fonts

| Typeface | Base | Desktop font | Webfont |
| --- | --- | --- | --- |
| Proof Mono 0.6 | DejaVu Sans Mono | [TTF](fonts/ProofMono-v06.ttf) | [WOFF2](fonts/ProofMono-v06.woff2) |
| Proof Serif 0.3 | STIX Two Text and STIX Two Math | [TTF](fonts/ProofSerif-v03.ttf) | [WOFF2](fonts/ProofSerif-v03.woff2) |

Install either TTF file as a regular system font, or load a WOFF2 file on a web page.

```css
@font-face {
  font-family: "Proof Serif";
  src: url("fonts/ProofSerif-v03.woff2") format("woff2");
}

.proof {
  font-family: "Proof Serif", serif;
}

@media (prefers-color-scheme: dark) {
  .proof { font-palette: dark; }
}
```

## How it works

Contextual glyph substitutions recognize a finite vocabulary. Color glyph layers distinguish six roles: assumptions, cases, introduction and construction, goals, deductions, and justifications. A separate crimson qualifier marks “for contradiction”.

The fonts do not infer logical scope, distinguish every use of a word, or verify mathematical arguments. Rendering depends on the application's support for OpenType contextual alternates and color fonts.

[Generated Mono rules](https://raw.githubusercontent.com/cb341-slop/proof-font/master/fonts/ProofMono.fea) · [Generated Serif rules](https://raw.githubusercontent.com/cb341-slop/proof-font/master/fonts/ProofSerif.fea)

![Proof Serif specimen](previews/serif-idempotent-preview.png)

## Build from source

Requirements: Python 3, FontTools with Brotli support, Pillow with FreeType and libraqm, and HarfBuzz (`libharfbuzz.so.0` on Linux).

```sh
python -m pip install fonttools brotli pillow
./build.sh
```

This rebuilds both typefaces, runs the shaping and raster regression tests, generates the webfont subsets, and tests their decompressed equivalents. The resulting font binaries and previews are written to `fonts/` and `previews/`.

The original typefaces, generation scripts, test cases, and license notices are included in [src](src/). Versioned source archives are in [releases](releases/).

## Credits

- Concept, scope, cue selection, proof selection, and design direction: [Dani](https://cb341.dev/).
- Font generation and implementation: GPT-6.2 Sol (OpenAI).
- Minimal page draft: Claude; adaptation and technical note: GPT-6.2 Sol.
- Social preview and link updates by Codex (OpenAI).

Primarily inspired by [Geist Mono Highlight](https://tympanus.net/codrops/discover/geist-mono-highlight/), with additional inspiration from [Font with Built-In Syntax Highlighting](https://blog.glyphdrawing.club/font-with-built-in-syntax-highlighting/), [Ohm](https://ohm.crnicholson.com/), [Slop Sans](https://tympanus.net/codrops/discover/slop-sans/), and [Exploring notations for proofs](https://cb341.dev/math-writeups/exploring-notations-for-proofs.pdf).

## Licenses

Proof Mono incorporates DejaVu Sans Mono; see the [DejaVu license](licenses/LICENSE-DejaVu.txt).

Proof Serif incorporates STIX Two Text and STIX Two Math, distributed under the SIL Open Font License 1.1; see the [text](licenses/OFL-STIX.txt) and [math](licenses/OFL-STIX-Math.txt) license notices.

