# Medical Image Annotation Tool

[![Tests](https://github.com/smrhosseini1993/Annotation-tool-web/actions/workflows/tests.yml/badge.svg)](https://github.com/smrhosseini1993/Annotation-tool-web/actions/workflows/tests.yml)
[![Download](https://img.shields.io/github/v/release/smrhosseini1993/Annotation-tool-web?label=download&color=1f6feb)](https://github.com/smrhosseini1993/Annotation-tool-web/releases/latest)
![Python](https://img.shields.io/badge/python-3.10%2B-3776ab)
![Platforms](https://img.shields.io/badge/runs%20on-Windows%20%7C%20macOS%20%7C%20Linux-555)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

A local, browser-based tool for **structured region annotation of medical images in reader studies**. Readers mark regions on a fixed 128 × 128 grid and, when the study requires it, give each image a binary class. Every save produces a native-size binary mask, review images, a structured state file and a session log, so the readings can be analysed and reported.

![The annotation tool with an example stress myocardial blood flow polar map](docs/screenshots/annotation_tool.png)

<sub>Example image: Figure 1b of Teuho et al., *Sci Rep* 2022;12:2839 (CC BY 4.0), cropped and resized. See [examples/](examples/).</sub>

> **Research-use software.** The tool records annotations for research. It does not provide a diagnosis, replace clinical reporting or make treatment recommendations.

## Features

- **Grid-based marking.** Brush and eraser on a 128 × 128 logical grid over the image's native dimensions, with 1 × 1 to 16 × 16 brush sizes, undo and redo, and an optional visible grid.
- **Binary image-level class.** Optional by default; a study can make it required and enforce agreement with the mask (see [Study mode](#study-mode)).
- **Fixed random order per session.** The display order is drawn once and stored, so a restarted session continues where it left off.
- **Revisits without data loss.** Going back to an image restores its class and mask; saving again keeps the earlier version in a history folder.
- **Session log.** Reading conditions (screen, scaling, zoom, window and image size), active time and editing effort per image, for reporting.
- **Input checksums.** SHA-256 of every input image, written at session start.
- **Local only.** Runs on `127.0.0.1`, sends nothing over the network, and accepts writes only from its own page.
- **Windows Study Kit.** A packaged build for readers who should not install Python (see [Windows Study Kit](#windows-study-kit)).

## Quick start (from source: Windows, macOS or Linux)

Requires Python 3.10 or newer.

```bash
git clone https://github.com/smrhosseini1993/Annotation-tool-web.git
cd Annotation-tool-web
python3 -m pip install -r requirements.txt
python3 app.py
```

The tool opens in the default browser. Put `.png`, `.jpg` or `.jpeg` images in `static/input_images/` before starting; the outputs are written to `static/results/`. To try it, copy the images from [`examples/`](examples/) into `static/input_images/` (and `examples/study_config.json` into `static/` to switch on the practice rules).

To keep a study's data outside the repository, point the tool at another folder:

```bash
ANNOTATION_STUDY_DATA_DIR=/path/to/Study_Data python3 app.py
```

That folder then holds `input_images/`, `results/`, the session manifest and an optional `study_config.json`.

## Windows Study Kit

Readers on Windows get a self-contained folder: no Python, no installation rights. Download it from the [latest release](https://github.com/smrhosseini1993/Annotation-tool-web/releases/latest):

- **Study kit:** the empty kit, filled with a study's images; one separately extracted copy per reader and session.
- **Practice kit:** the same kit with the example images and practice rules, to check that the tool runs on a computer.

```text
Medical-Image-Annotation-Study-Windows-v<version>/
├── Start Annotation Tool.bat     # Double-click to start
├── Close Annotation Tool.bat
├── START_HERE.txt
├── VERSION.txt
├── Study_Data/
│   ├── input_images/             # The session's images
│   ├── study_config.json         # Optional study rules, supplied by the study team
│   └── results/                  # Returned after the session
└── Study_Guide/                  # Quick guide (PDF and Markdown)
```

- [Build and distribution guide](docs/windows_study_kit_build.md)
- [Reader quick guide (PDF)](docs/medical_image_annotation_quick_guide.pdf) · [Markdown](docs/medical_image_annotation_quick_guide.md)

There is no packaged macOS build; on a Mac the tool runs from source as above.

## Study mode

A study switches on stricter rules by placing `study_config.json` in the study-data folder, beside `input_images/`:

```json
{
  "study_name": "Example reading study",
  "require_assessment": true,
  "enforce_mask_consistency": true,
  "assessment_labels": {
    "1": {"title": "Class 1", "description": "Study-defined positive label: mark the relevant regions."},
    "0": {"title": "Class 0", "description": "Study-defined negative label: leave the image unmarked."}
  }
}
```

| Setting | Effect |
|---|---|
| `require_assessment` | An image cannot be saved until Class 1 or Class 0 is chosen. |
| `enforce_mask_consistency` | Class 1 needs at least one marked cell and Class 0 needs none. A contradictory save is refused with an explanation, and the refusal is logged. |
| `assessment_labels` | Study wording shown on the two class cards (up to 120 characters each). |

Without the file, the class is optional and nothing is enforced.

## Outputs

```text
<study-data folder>/
├── session_manifest.json          # Random display order for the session
└── results/
    ├── binary_data/               # Native-size 0/1 masks
    ├── masked_images/             # Transparent colour overlays
    ├── final_preview_images/      # Image with a white annotation overlay
    ├── annotation_state/          # Selected cells and class, one JSON file per image
    │   └── history/               # Earlier versions, kept when an image is saved again
    ├── assessments.csv            # image_filename, assessment_code (0/1)
    ├── input_checksums.csv        # image_filename, sha256
    └── session_log.jsonl          # One JSON event per line
```

The binary mask is the analysis output; the overlays are for visual review, and the state files allow a case to be reopened exactly.

### Session log

`session_log.jsonl` records:

- **`session_start`:** tool version, operating system, browser, screen size, device pixel ratio (display scaling × browser zoom), window size, on-screen image size, image order and active study rules;
- **`image_opened`:** display position, whether the image was saved before, and the display size;
- **`annotation_saved`:** class, number of marked cells, active time (counted only while the page is visible, focused and used within the last 60 s), elapsed time, brush and eraser actions, undo and redo counts, class changes, brush size and grid setting; for a revisit, the earlier class and cell count;
- **`save_refused`:** the rule that stopped a save;
- **`display_changed`, `page_hidden`, `page_visible`:** changes during the session.

No personal data is recorded.

## Data handling

- The tool runs on the local computer only and does not send data anywhere.
- Do not commit research images, annotations or participant output folders to this repository; the `.gitignore` excludes the default input and output folders.
- Use a separate study-data folder (or Study Kit copy) for each reader and session, and collect only the `results/` folder.
- Screenshots and examples in this repository use published or synthetic images only.

## Development

```bash
python3 -m unittest discover -s tests -v
```

The tests use synthetic images to check native-size outputs, the optional and required class, mask-class consistency, revisit history, the session log and the cross-site write guard. They run on every push ([workflow](.github/workflows/tests.yml)).

| Path | Content |
|---|---|
| `app.py` | Flask server: image serving, saving, study rules, logging |
| `static/` | Annotation page (HTML5 canvas, CSS, JavaScript) |
| `packaging/windows/` | Study Kit build script, launchers and reader notes |
| `tools/build_quick_guide.py` | Rebuilds the quick-guide PDF from its Markdown source |
| `tests/` | Backend tests |
| `examples/` | Example image with source and licence |

Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## Citation

If you use the tool in a publication, please cite it using [CITATION.cff](CITATION.cff) (GitHub shows a *Cite this repository* button).

## Licence

Code: [MIT](LICENSE). The example image in [`examples/`](examples/) is reproduced from Teuho et al. (2022) under CC BY 4.0; see [examples/README.md](examples/README.md).
