"""
ocr_to_dataframe.py
===================

Extract text *and* per-word bounding-box coordinates from an image using
Tesseract (via ``pytesseract``) and load them into a tidy ``pandas`` DataFrame.

This was the initial exploration in the STeNo-G project: get coordinates out of
an image so the recognised text could later be re-plotted in its original
position (see ``image_to_dxf.py`` / ``csv_to_svg.py``).

Usage
-----
    python ocr_to_dataframe.py path/to/image.png
    python ocr_to_dataframe.py image.png --csv coords.csv --tesseract "C:/.../tesseract.exe"
"""

import argparse

import numpy as np
import pandas as pd
import pytesseract
from PIL import Image


def extract_coordinates(image_path: str, tesseract_cmd: str | None = None) -> pd.DataFrame:
    """Run OCR on ``image_path`` and return a DataFrame of detected words.

    The returned frame keeps Tesseract's full ``image_to_data`` output
    (``left``, ``top``, ``width``, ``height``, ``conf``, ``text`` ...) with
    blank rows removed.
    """
    if tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    img = Image.open(image_path)

    # Record image size / resolution (kept for downstream scaling decisions).
    img_size = np.array(img.size)
    if "dpi" in img.info:
        img_res = np.array(img.info["dpi"])
    else:
        img_res = np.array([72, 72])

    # Grayscale tends to give Tesseract a cleaner signal.
    img = img.convert("L")

    data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
    df = pd.DataFrame(data)

    # Drop empty / whitespace-only detections.
    df = df[df["text"].astype(str).str.strip() != ""]

    df.attrs["image_size"] = tuple(img_size)
    df.attrs["image_resolution"] = tuple(img_res)
    return df.reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="OCR an image into a coordinate DataFrame.")
    parser.add_argument("image", help="Path to the input image (png/jpg).")
    parser.add_argument("--csv", help="Optional path to write the coordinates as CSV.")
    parser.add_argument(
        "--tesseract",
        help="Path to the tesseract executable (needed on Windows).",
        default=None,
    )
    args = parser.parse_args()

    df = extract_coordinates(args.image, args.tesseract)
    print(df.to_string(index=False))

    if args.csv:
        df.to_csv(args.csv, index=False)
        print(f"\nSaved {len(df)} rows to {args.csv}")


if __name__ == "__main__":
    main()
