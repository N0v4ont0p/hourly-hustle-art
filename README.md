# Hourly Hustle art

Brush stroke artwork for the Hourly Hustle iPhone widget, one PNG per widget size (Small, Medium, Large, Extra Large), at 3x.

The strokes are painted in code by `paint.py` (no AI image tools): thin washes of under-paint, many separate bristles in two hues that break into dry-brush dashes, fine hairs, a wet sheen and flecks of paint, on a transparent ground.

The widget loads these files as full-color pictures, so the paint keeps its color on a Clear or Tinted Liquid Glass Home Screen. Everything else in the widget (the quotes and the text) works offline.

To repaint: `python3 paint.py .` (needs `cairocffi` and `Pillow`).
