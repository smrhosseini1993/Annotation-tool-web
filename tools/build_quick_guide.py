"""Rebuild docs/medical_image_annotation_quick_guide.pdf from its Markdown source.

Requires the `markdown` package and Google Chrome (or Chromium):

    python3 -m pip install markdown
    python3 tools/build_quick_guide.py

Set CHROME to the browser executable if it is not found automatically.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "medical_image_annotation_quick_guide.md"
TARGET = ROOT / "docs" / "medical_image_annotation_quick_guide.pdf"
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()

CSS = """
@page { size: A4; margin: 18mm 18mm 16mm; }
body { font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif; font-size: 10.5pt;
       line-height: 1.45; color: #1d2430; }
h1 { font-size: 19pt; margin: 0 0 4pt; color: #0f2b46; }
h2 { font-size: 12.5pt; margin: 16pt 0 6pt; color: #0f5f63; border-bottom: 1px solid #d5dbe1;
     padding-bottom: 3pt; break-after: avoid; page-break-after: avoid; }
h2 + * { break-before: avoid; page-break-before: avoid; }
table, tr, blockquote { break-inside: avoid; }
blockquote { margin: 8pt 0 12pt; padding: 8pt 12pt; background: #eef4f8; border-left: 4px solid #1f6feb;
             color: #2b3645; }
blockquote p { margin: 0; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 8pt; }
th, td { border: 1px solid #ccd3da; padding: 6pt 8pt; vertical-align: top; text-align: left; }
th { background: #e8eef2; }
td:first-child { width: 22%; white-space: nowrap; }
ul { padding-left: 16pt; } li { margin: 2pt 0; }
code { font-family: Consolas, Menlo, monospace; font-size: 9.5pt; background: #f2f4f6; padding: 0 2pt; }
.footer { margin-top: 18pt; font-size: 8.5pt; color: #6b7480; }
"""


def find_chrome() -> str:
    candidates = [
        os.environ.get("CHROME", ""),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "google-chrome", "chromium", "chromium-browser",
    ]
    for candidate in candidates:
        if candidate and (Path(candidate).exists() or shutil.which(candidate)):
            return candidate
    raise SystemExit("Chrome not found; set CHROME to the browser executable.")


def main() -> None:
    body = markdown.markdown(SOURCE.read_text(encoding="utf-8"), extensions=["tables"])
    html = (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><style>{CSS}</style></head>"
            f"<body>{body}<p class='footer'>Medical Image Annotation Tool v{VERSION} · "
            "https://github.com/smrhosseini1993/Annotation-tool-web</p></body></html>")
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "guide.html"
        page.write_text(html, encoding="utf-8")
        subprocess.run([find_chrome(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={Path(tmp) / 'profile'}", f"--print-to-pdf={TARGET}",
                        page.as_uri()], check=True, capture_output=True)
    print(f"Wrote {TARGET}")


if __name__ == "__main__":
    main()
