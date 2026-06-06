"""
csv_to_dxf.py
=============

Production-path plotter for STeNo-G. Reads a CSV of coordinates exported by the
Power Apps text recognizer (via Power Automate) and renders each row as a
positioned ``TEXT`` entity in a DXF (CAD) file using ``ezdxf``.

Expected CSV columns: ``Text``, ``Left``, ``Top``, ``Width``, ``Height``
(values are normalised 0..1 fractions of the page, as emitted by the Power
Apps ``TextRecognizer`` bounding boxes).

Usage
-----
    python csv_to_dxf.py coords.csv --out plot.dxf
    python csv_to_dxf.py coords.csv --x-scale 330.5 --y-scale 419 --height-scale 0.3
"""

import argparse
import os

import ezdxf
import pandas as pd


def csv_to_dxf(
    csv_path: str,
    out_path: str | None = None,
    x_scale: float = 330.5,
    y_scale: float = 419.0,
    height_scale: float = 0.3,
) -> str:
    """Convert a coordinate CSV into a DXF drawing.

    The scale factors map the recognizer's normalised (0..1) coordinates into
    drawing units; the defaults match the values tuned during the project.
    """
    df = pd.read_csv(csv_path)

    if out_path is None:
        base = os.path.basename(csv_path)
        out_path = f"{base}.dxf"

    doc = ezdxf.new()
    msp = doc.modelspace()

    for _, row in df.iterrows():
        x = row["Left"] * x_scale
        # Flip the y-axis: image origin is top-left, DXF origin is bottom-left.
        y = -row["Top"] * y_scale
        h = max(row["Height"] * y_scale * height_scale, 1)
        text = str(row["Text"])

        entity = msp.add_text(text, height=h)
        entity.set_placement((x, y))

    doc.saveas(out_path)
    print(f"Wrote {len(df)} text entities to {out_path}")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Plot a coordinate CSV into a DXF file.")
    parser.add_argument("csv", help="Path to the input CSV (Text, Left, Top, Width, Height).")
    parser.add_argument("--out", default=None, help="Output DXF path.")
    parser.add_argument("--x-scale", type=float, default=330.5)
    parser.add_argument("--y-scale", type=float, default=419.0)
    parser.add_argument("--height-scale", type=float, default=0.3)
    args = parser.parse_args()

    csv_to_dxf(args.csv, args.out, args.x_scale, args.y_scale, args.height_scale)


if __name__ == "__main__":
    main()
