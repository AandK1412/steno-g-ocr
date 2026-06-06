"""
csv_to_svg.py
=============

The headline STeNo-G output: read a CSV of coordinates exported from the Power
Apps text recognizer and re-plot each recognised word onto an SVG canvas at its
original position. SVG was chosen over DXF because it is viewable in any
browser, scales without loss of clarity, and lets users select / copy the text.

Expected CSV columns: ``Text``, ``Left``, ``Top``, ``Height``
(normalised 0..1 fractions of the page).

Usage
-----
    python csv_to_svg.py coords.csv --out plot.svg
    python csv_to_svg.py coords.csv --scale 100
"""

import argparse
import csv

import svgwrite


def csv_to_svg(csv_path: str, svg_path: str = "plot.svg", scale: float = 100.0) -> str:
    """Render a coordinate CSV onto an SVG file and return its path."""
    with open(csv_path, "r", newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    dwg = svgwrite.Drawing(svg_path, profile="full")

    for row in rows:
        height = float(row["Height"]) * scale
        left = float(row["Left"]) * scale
        top = float(row["Top"]) * scale
        size = float(row["Height"]) * scale
        text = row["Text"]

        dwg.add(
            dwg.text(
                text,
                insert=(left, top + height),
                style=f"font-size:{size}",
            )
        )

    dwg.save()
    print(f"Wrote {len(rows)} text elements to {svg_path}")
    return svg_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Plot a coordinate CSV onto an SVG file.")
    parser.add_argument("csv", help="Path to the input CSV (Text, Left, Top, Height).")
    parser.add_argument("--out", default="plot.svg", help="Output SVG path.")
    parser.add_argument("--scale", type=float, default=100.0, help="Coordinate scale factor.")
    args = parser.parse_args()

    csv_to_svg(args.csv, args.out, args.scale)


if __name__ == "__main__":
    main()
