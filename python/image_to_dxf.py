"""
image_to_dxf.py
===============

End-to-end Python attempt at the core STeNo-G idea: read an image, OCR it with
preprocessing (grayscale + median blur + Otsu threshold), and plot each
recognised word as a positioned ``TEXT`` entity in a DXF (CAD) file using
``ezdxf``.

This was an early "pure Python" pipeline. The project later found that the
Power Apps text recognizer produced more accurate coordinates than Tesseract on
this kind of input, so the production path moved to Power Apps + Power Automate
exporting a CSV that Python then plots (see ``csv_to_dxf.py`` / ``csv_to_svg.py``).
It is kept here as a faithful, runnable record of the approach.

Usage
-----
    python image_to_dxf.py input.jpg --out output.dxf
"""

import argparse

import cv2
import ezdxf
import pytesseract


def image_to_dxf(image_path: str, out_path: str = "output.dxf", tesseract_cmd: str | None = None) -> str:
    """OCR ``image_path`` and write positioned text to a DXF at ``out_path``."""
    if tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    # --- Load and preprocess ------------------------------------------------
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Could not read image: {image_path}")

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.medianBlur(gray, 5)
    gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

    # --- OCR with word-level boxes -----------------------------------------
    result = pytesseract.image_to_data(
        gray, output_type=pytesseract.Output.DICT, config="--psm 6"
    )

    dxf_entities = []
    n_boxes = len(result["level"])
    for i in range(n_boxes):
        word = result["text"][i].strip()
        if not word:
            continue
        x, y, w, h = (
            result["left"][i],
            result["top"][i],
            result["width"][i],
            result["height"][i],
        )
        x_center = x + w / 2
        y_center = y + h / 2
        dxf_entities.append(
            {
                "text": word,
                # DXF y-axis points up, image y-axis points down -> flip.
                "insert": (x_center, -y_center),
                "height": max(h / 2, 1),
            }
        )

    # --- Build the DXF ------------------------------------------------------
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    if "TEXT" not in doc.layers:
        doc.layers.add("TEXT")

    for entity in dxf_entities:
        text = msp.add_text(
            entity["text"],
            height=entity["height"],
            dxfattribs={"layer": "TEXT"},
        )
        text.set_placement(entity["insert"])

    doc.saveas(out_path)
    print(f"Wrote {len(dxf_entities)} text entities to {out_path}")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="OCR an image and plot text into a DXF file.")
    parser.add_argument("image", help="Path to the input image.")
    parser.add_argument("--out", default="output.dxf", help="Output DXF path.")
    parser.add_argument("--tesseract", default=None, help="Path to tesseract executable.")
    args = parser.parse_args()
    image_to_dxf(args.image, args.out, args.tesseract)


if __name__ == "__main__":
    main()
