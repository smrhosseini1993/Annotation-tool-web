# Windows Study Kit: build and distribution

The Windows Study Kit lets readers use the tool without installing Python or anything else. It runs on the reader's computer only and opens the annotation page in the default browser.

## Download a release

Each [release](https://github.com/smrhosseini1993/Annotation-tool-web/releases) has two ready-made zips:

| File | Content |
|---|---|
| `Medical-Image-Annotation-Study-Windows-v<version>.zip` | The empty kit, to be filled with a study's images |
| `Medical-Image-Annotation-Practice-Windows-v<version>.zip` | The same kit with the example images and practice rules from [`examples/`](../examples/), to check that the tool runs on a computer |

## Build with GitHub Actions

1. Open the repository's **Actions** tab and select **Build Windows Study Kit**.
2. Select **Run workflow** and choose the branch to build (normally `main`).
3. When the run has finished, download its artifacts:
   `Medical-Image-Annotation-Study-Windows-v<version>-<commit>-run<number>` and the matching `Medical-Image-Annotation-Practice-Windows-…` (the kit with the examples).
4. Extract it. It contains `BUILD_INFO.txt` (version, commit and run number) and the kit folder `Medical-Image-Annotation-Study-Windows-v<version>/`.
5. Check the version in the kit's `VERSION.txt` or in the badge at the top left of the running tool.

GitHub keeps artifacts for a limited time, so store a copy of each kit you distribute together with its `BUILD_INFO.txt`.

## Prepare one copy per reader and session

Make a separate copy of the kit folder for every reader and every session, and name the parent folder clearly, for example `Reader_01_Session_01/`. Then:

1. Put only that session's `.png`, `.jpg` or `.jpeg` images in `Study_Data/input_images/`. The placeholder note in that folder can stay.
2. If the study uses study mode, put the study's `study_config.json` in `Study_Data/` (see the [README](../README.md#study-mode)).
3. Do not put images or results in the application's `_internal` folder.
4. Zip the folder and give each reader their own copy.

## What the reader does

1. Extracts the zip into a folder of its own.
2. Double-clicks `Start Annotation Tool.bat`. On the first start Windows may show *Windows protected your PC*: **More info → Run anyway**.
3. Reads in the browser that opens (Chrome at 100 % zoom is recommended).
4. Closes the browser tab and double-clicks `Close Annotation Tool.bat` at the end.

Instructions for readers are in `START_HERE.txt` and in `Study_Guide/`.

## Collect the results

Collect the whole `Study_Data/results/` folder. It contains the masks, overlays, preview images, state files and their history, `assessments.csv`, `input_checksums.csv` and `session_log.jsonl` (see [Outputs](../README.md#outputs)).

> Keep one kit copy per reader and session. Never mix results from different readers or sessions in one folder.

## Manual build on Windows

On a Windows computer with Python 3.11, open PowerShell in the repository folder and run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\packaging\windows\build_study_kit.ps1
```

The kit is created in `release/Medical-Image-Annotation-Study-Windows/Medical-Image-Annotation-Study-Windows-v<version>/`.
