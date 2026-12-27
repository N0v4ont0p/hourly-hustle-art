# Hourly Hustle art

Brush stroke artwork for the Hourly Hustle iPhone widget, one PNG per widget size (Small, Medium, Large, Extra Large), at 3x.

The strokes are painted in code by `paint.py` (no AI image tools): thin washes of under-paint, many separate bristles in two hues that break into dry-brush dashes, fine hairs, a wet sheen and flecks of paint, on a transparent ground.

The widget loads these files as full-color pictures, so the paint keeps its color on a Clear or Tinted Liquid Glass Home Screen. Everything else in the widget (the quotes and the text) works offline.

To repaint: `python3 paint.py .` (needs `cairocffi` and `Pillow`).

## The Pack (folder `pack`)

Eight painted scenes for the widget "The Pack", one for every three hours of the day, each in four widget sizes (`small-0.png` to `extraLarge-7.png`). Painted in code by the files in `pack/code` (bristle painter in C, scenes in Python); the words are a clean white layer on top.

## Murals (folder `murals`)

An impressionist crosswalk at evening in four widget sizes (`crosswalk-small.png` to `crosswalk-extraLarge.png`), painted in code by `murals/code/impression.py`. The files `*-0.png` and `*-1.png` are copies for an older version of the widget.
