# kohut.ca

Rebuild of Christine Kohut's site — makeup & hair artist, Toronto, commercial work.

## Where things are

- `concepts/*.src.html` — concept pages, authored. Image tokens: `{{img:name:mode}}`
- `concepts/*.html` — built pages with images inlined as data URIs (generated, do not edit)
- `tools/inline.py` — builds the above; makes crops/derivatives with Pillow
- `assets/src/` — source images pulled from the 2021 cPanel archive

## Build

    python3 tools/inline.py

## Notes

Concept pages are published as Artifacts, which run under a CSP that blocks all
external hosts — hence fully self-contained pages with inlined images.
