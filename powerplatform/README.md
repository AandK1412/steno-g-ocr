# Power Platform components

STeNo-G runs as a hybrid: the **low-code front end** (Power Apps + Power
Automate) handles capture and the accurate text recognition, while **Python**
handles the heavier plotting and analysis offline.

## Why Power Apps for recognition?

During the project, the Power Apps `TextRecognizer` control produced
noticeably more accurate coordinates than Tesseract on the target documents —
especially for tables and handwritten input — while keeping all data inside the
organisation's tenant (important where open tools like Google Lens are not
permitted for data-security reasons).

## Files

| File | What it does | Where it lives in the app |
|------|--------------|---------------------------|
| `collect_coordinates.powerfx` | Reads `TextRecognizer` bounding boxes into a `Cords` collection and triggers a flow that saves them as CSV. | `OnSelect` of the Extract/Export button |
| `plot_coordinates_svg.powerfx` | Builds an inline SVG data-URI from the collection so recognised text renders, positioned, inside an Image control. | `Image` property of the preview control |

## Data flow

```
Image / PDF
   │
   ▼
Power Apps  ──(TextRecognizer)──►  Cords collection
   │                                     │
   │                              JSON via Power Automate
   ▼                                     ▼
Inline SVG preview                  CSV saved to folder
(plot_coordinates_svg)                   │
                                         ▼
                              Python (csv_to_svg.py / csv_to_dxf.py)
                                         │
                                         ▼
                                  SVG / DXF output
```

## Notes

- `.powerfx` files are plain text for version control and review. To use them,
  paste the formula into the corresponding control property in Power Apps
  Studio.
- Control and collection names (`TextRecognizer`, `Cords`, `Coords`, `ToExcel`)
  must match the names used in your app screen.
