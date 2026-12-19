# Weather Slab enclosure

These are FreeCAD scripts that build a 108 x 94.2 x 14.5 mm tilting enclosure for a WeAct 4.2 inch e-paper weather display, with the design in docs/design.md.

## Layout

- `docs/` — design documentation.
- `cad/` — FreeCAD Python part scripts.
- `prompts/` — prompt pack for building the parts.
- `out/` — generated STEP/STL exports.

## How to run

```sh
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd cad/smoke_test.py
```

