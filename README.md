# STeNo-G — Simple Text to Notes from Graphix

> An OCR application that extracts text from images and PDFs and **re-plots it in
> its original position** as selectable, scalable SVG — built as a self-contained
> Power Apps + Python solution for data-security-restricted environments.

Developed during a technical internship at **Worley** (engineering, procurement &
construction). The original in-house tool, *STeNo-G*, could recognise text from a
scanned page but returned only a flat list of words — it lost where each word
sat on the page. This project rebuilt that capability so the recognised text is
plotted back onto a vector canvas at its original coordinates, keeping layout,
selectability and reusability intact.

---

## Why it exists

Firms like Worley process large volumes of scanned documents and whiteboard
notes, but can't use open tools such as Google Lens for **data-security**
reasons. STeNo-G performs comparable text detection entirely inside the
organisation's own Microsoft tenant, then plots the result as SVG so it can be
viewed in any browser without specialised CAD software.

## What it does

1. **Capture** — a user uploads an image or PDF (single or multi-page) in Power Apps.
2. **Recognise** — the Power Apps `TextRecognizer` control extracts text *and*
   per-word bounding boxes (this proved more accurate than Tesseract on the
   target documents).
3. **Export** — Power Automate serialises those coordinates to JSON and saves a CSV.
4. **Plot** — recognised text is rendered back at its original position as:
   - an **inline SVG** preview inside the app (zoomable, no external API), and
   - **SVG / DXF** files via the Python tools for sharing and CAD workflows.
5. **Share** — the app can email the generated plot and the original image.

## Architecture

```
            ┌─────────────┐      TextRecognizer      ┌──────────────┐
 Image/PDF ─►  Power Apps  ├─────────────────────────►  Coordinates │
            └──────┬──────┘                          └──────┬───────┘
                   │ inline SVG (Power Fx)                   │ JSON
                   ▼                                         ▼  (Power Automate)
            ┌─────────────┐                          ┌──────────────┐
            │ In-app SVG  │                          │   CSV file   │
            │   preview   │                          └──────┬───────┘
            └─────────────┘                                 │
                                                            ▼  Python
                                              ┌──────────────────────────┐
                                              │  csv_to_svg / csv_to_dxf  │
                                              └─────────────┬─────────────┘
                                                            ▼
                                                    SVG / DXF output
```

## Repository layout

```
steno-g-ocr/
├── python/                          # Offline plotting & analysis tools
│   ├── ocr_to_dataframe.py          # OCR an image into a coordinate DataFrame
│   ├── image_to_dxf.py              # Image → preprocess → OCR → DXF (pure Python)
│   ├── detect_blue_boxes.py         # CV experiment: find recognizer boxes
│   ├── csv_to_dxf.py                # Coordinate CSV → positioned DXF
│   ├── csv_to_svg.py                # Coordinate CSV → positioned SVG  ★ main output
│   └── pipeline_component_ordering.py  # Side project: order parts by 3D intersection
├── powerplatform/                   # Low-code front end (Power Fx)
│   ├── collect_coordinates.powerfx
│   ├── plot_coordinates_svg.powerfx
│   └── README.md
├── examples/                        # Runnable sample data
│   ├── sample_coordinates.csv
│   └── sample_components.csv
├── docs/
│   └── Technical_Internship_Report.docx   # Full internship report
├── requirements.txt
├── LICENSE
└── README.md
```

## Tech stack

| Layer | Tools |
|-------|-------|
| OCR / vision | Tesseract (`pytesseract`), OpenCV (grayscale, median blur, Otsu threshold) |
| Vector output | `svgwrite` (SVG), `ezdxf` (DXF / CAD) |
| Data | `pandas`, `numpy`, `Pillow` |
| Low-code | Power Apps (Power Fx, `TextRecognizer`), Power Automate |

## Getting started

### Prerequisites

- Python 3.10+
- Tesseract OCR installed on your system (only needed for the image-based scripts):
  - **Windows:** https://github.com/UB-Mannheim/tesseract/wiki
  - **macOS:** `brew install tesseract`
  - **Linux:** `sudo apt-get install tesseract-ocr`

### Install

```bash
git clone <your-repo-url>
cd steno-g-ocr
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Try it (no OCR needed)

Plot the sample coordinates straight to SVG:

```bash
python python/csv_to_svg.py examples/sample_coordinates.csv --out plot.svg
```

Run the pipeline-ordering side project:

```bash
python python/pipeline_component_ordering.py examples/sample_components.csv
```

### Full image pipeline

```bash
# 1. OCR an image into a coordinate table
python python/ocr_to_dataframe.py page.png --csv coords.csv

# 2. Plot those coordinates back as SVG (or DXF)
python python/csv_to_svg.py coords.csv --out page.svg
python python/csv_to_dxf.py coords.csv --out page.dxf
```

> On Windows, pass `--tesseract "C:/Program Files/Tesseract-OCR/tesseract.exe"`
> to the OCR scripts if Tesseract isn't on your PATH.

## Results & findings

- The Power Apps text recognizer captured coordinates **more accurately** than
  Tesseract on the project's documents, including tables and handwritten notes.
- SVG was preferred over DXF for the end user: it opens in any browser, scales
  cleanly, and keeps text selectable.
- A background-image **toggle** lets users inspect the plotted text with or
  without the source image behind it.

## Known limitations

- Multi-page plots can't yet be saved together as a single file.
- The in-app preview is occasionally inconsistent on certain images.
- Text **orientation** (rotation) from the source is not yet reproduced.
- A fully deployable in-app build was blocked because integrating custom Python
  required a web-hosted API, which wasn't available within the internship's
  access constraints — hence the offline Python plotters.

## Future scope

Multi-page support · advanced OCR models · text orientation · integration with
data-processing tools · performance tuning · cross-platform (web) support.

## Documentation

The complete write-up — system analysis, methodology, testing and references —
is in [`docs/Technical_Internship_Report.docx`](docs/Technical_Internship_Report.docx).

## Author

**Anrunya Patole** — B.Tech, Computer Science & Engineering (Data Science),
MPSTME, SVKM's NMIMS University.
Internship at Worley under Vijay Bhagwat (Associate Manager).

## License

Released under the [MIT License](LICENSE).
