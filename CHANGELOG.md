# Changelog

## 1.4.1 (2026-12-09)

- Writes are accepted only as JSON from the tool's own page; CORS and the Flask-Cors dependency are removed, so other websites open in the same browser cannot read from or write to the tool.
- Removed the unused `/save_binary` and `/save_masked_image` endpoints, which bypassed the study rules and the log.
- Windows Study Kit: `input_images` and `results` now contain a short note, so the folders survive the artifact download.
- A practice kit (the study kit with the example images and practice rules from `examples/`) is built alongside the study kit and attached to releases.
- Quick guide rewritten; its PDF is now built from the Markdown source with `tools/build_quick_guide.py`.
- Tests run on every push; README, kit guide, citation file and example image added or updated.

## 1.4.0 (2026-12-09)

- Study mode: an optional `study_config.json` can require the binary class and refuse a class that contradicts the mask, with study-specific labels on the class cards.
- Session log (`session_log.jsonl`): reading conditions, active time and editing effort per image, refused saves, and display changes.
- Earlier versions of a revisited image are kept in `annotation_state/history/`.
- SHA-256 checksums of the input images are written at session start.

## 1.3.0 (2026-08 to 2026-09)

- Randomised, persistent display order per session and the `assessments.csv` file.
- Windows Study Kit built with GitHub Actions, with versioned artifacts.
- Generalised for any medical image; redesigned quick guide.
