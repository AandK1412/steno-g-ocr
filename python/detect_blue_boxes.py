"""
detect_blue_boxes.py
====================

Computer-vision experiment from the STeNo-G project: detect the blue bounding
boxes that the Power Apps text recognizer drew around recognised text, so their
positions could be reused in Python.

Approach: convert to HSV, threshold for blue, clean up with a morphological
open, find contours, and draw the detected boxes back onto the image.

Note from the report: the detected (green) boxes did not reliably overlap the
recognizer's (blue) boxes, so this route was ultimately set aside in favour of
exporting coordinates directly from Power Apps as CSV.

Usage
-----
    python detect_blue_boxes.py input.jpg              # show on screen
    python detect_blue_boxes.py input.jpg --out out.png --no-show
"""

import argparse

import cv2
import numpy as np


def detect_blue_boxes(image_path: str, show: bool = True, out_path: str | None = None):
    """Detect blue rectangular regions and draw green boxes around them.

    Returns a list of ``(x, y, w, h)`` bounding boxes.
    """
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Could not read image: {image_path}")

    hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    lower_blue = np.array([90, 50, 50])
    upper_blue = np.array([130, 255, 255])

    blue_mask = cv2.inRange(hsv_image, lower_blue, upper_blue)

    # Remove speckle noise.
    kernel = np.ones((5, 5), np.uint8)
    blue_mask = cv2.morphologyEx(blue_mask, cv2.MORPH_OPEN, kernel)

    contours, _ = cv2.findContours(
        blue_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    boxes = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        boxes.append((x, y, w, h))
        cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)

    if out_path:
        cv2.imwrite(out_path, image)
        print(f"Saved annotated image to {out_path}")

    if show:
        cv2.imshow("Blue Boxes", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    return boxes


def main() -> None:
    parser = argparse.ArgumentParser(description="Detect blue boxes in an image.")
    parser.add_argument("image", help="Path to the input image.")
    parser.add_argument("--out", default=None, help="Optional path to save the annotated image.")
    parser.add_argument("--no-show", dest="show", action="store_false", help="Do not open a display window.")
    args = parser.parse_args()

    boxes = detect_blue_boxes(args.image, show=args.show, out_path=args.out)
    print(f"Detected {len(boxes)} blue region(s).")


if __name__ == "__main__":
    main()
