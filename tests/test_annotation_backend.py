import csv
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image


REPO_ROOT = Path(__file__).resolve().parents[1]


class MedicalImageAnnotationBackendTests(unittest.TestCase):
    def setUp(self):
        self.data_root = Path(tempfile.mkdtemp(prefix="medical-image-annotation-"))
        (self.data_root / "input_images").mkdir(parents=True)
        Image.new("RGB", (23, 17), (80, 120, 160)).save(self.data_root / "input_images" / "sample.png")
        os.environ["ANNOTATION_STUDY_DATA_DIR"] = str(self.data_root)

        spec = importlib.util.spec_from_file_location("medical_annotation_app_test", REPO_ROOT / "app.py")
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        self.module = module
        self.client = module.app.test_client()

    def tearDown(self):
        os.environ.pop("ANNOTATION_STUDY_DATA_DIR", None)
        shutil.rmtree(self.data_root, ignore_errors=True)
        sys.modules.pop("medical_annotation_app_test", None)

    def test_native_dimension_outputs_and_optional_assessment(self):
        self.assertEqual(self.client.get("/health").get_json()["app"], "medical-image-annotation-tool")
        self.assertEqual(self.client.get("/static/images").get_json(), ["sample.png"])

        saved = self.client.post(
            "/save_annotation",
            json={
                "filename": "sample.png",
                "imageIndex": 0,
                "assessment": "1",
                "selectedCells": ["0:0", "122:120"],
                "brushColour": "#3366cc",
            },
        )
        self.assertEqual(saved.status_code, 200)

        mask_path = self.data_root / "results" / "binary_data" / "sample_binary.txt"
        rows = [line.split("\t") for line in mask_path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(rows), 17)
        self.assertTrue(all(len(row) == 23 for row in rows))
        self.assertEqual(rows[0][0], "1")
        self.assertEqual(rows[-1][-1], "1")
        self.assertEqual(rows[8][11], "0")

        for directory, filename in [
            ("masked_images", "sample_result_image.png"),
            ("final_preview_images", "sample_final_preview.png"),
        ]:
            with Image.open(self.data_root / "results" / directory / filename) as image:
                self.assertEqual(image.size, (23, 17))

        state = json.loads((self.data_root / "results" / "annotation_state" / "sample_state.json").read_text(encoding="utf-8"))
        self.assertEqual(state["assessment"], "1")
        self.assertEqual(state["gridDimension"], 128)

        with (self.data_root / "results" / "assessments.csv").open(encoding="utf-8", newline="") as source:
            self.assertEqual(list(csv.DictReader(source)), [{"image_filename": "sample.png", "assessment_code": "1"}])

        resaved = self.client.post(
            "/save_annotation",
            json={
                "filename": "sample.png",
                "imageIndex": 0,
                "assessment": None,
                "selectedCells": [],
                "brushColour": "#3366cc",
            },
        )
        self.assertEqual(resaved.status_code, 200)
        with (self.data_root / "results" / "assessments.csv").open(encoding="utf-8", newline="") as source:
            self.assertEqual(list(csv.DictReader(source)), [])

    def _save(self, assessment, cells, **extra):
        return self.client.post("/save_annotation", json={
            "filename": "sample.png", "imageIndex": 0, "assessment": assessment,
            "selectedCells": cells, "brushColour": "#3366cc", **extra})

    def _write_config(self, **config):
        (self.data_root / "study_config.json").write_text(json.dumps(config), encoding="utf-8")

    def test_default_config_keeps_assessment_optional(self):
        config = self.client.get("/study_config").get_json()
        self.assertFalse(config["require_assessment"])
        self.assertEqual(self._save(None, []).status_code, 200)
        self.assertEqual(self._save("0", ["1:1"]).status_code, 200)

    def test_study_config_requires_consistent_assessment(self):
        self._write_config(require_assessment=True, enforce_mask_consistency=True,
                           assessment_labels={"1": {"title": "Class 1 (positive)"}})
        self.assertEqual(self.client.get("/study_config").get_json()["assessment_labels"]["1"]["title"], "Class 1 (positive)")
        self.assertEqual(self._save(None, ["1:1"]).status_code, 422)
        self.assertEqual(self._save("1", []).status_code, 422)
        self.assertEqual(self._save("0", ["1:1"]).status_code, 422)
        self.assertFalse((self.data_root / "results" / "annotation_state" / "sample_state.json").exists())
        self.assertEqual(self._save("1", ["1:1"]).status_code, 200)
        self.assertEqual(self._save("0", []).status_code, 200)

    def test_revisit_keeps_history_and_logs(self):
        self.assertEqual(self.client.post("/log_event", json={"event": "session_start", "screenWidth": 1920}).status_code, 200)
        self.assertEqual(self.client.post("/log_event", json={"event": "not_allowed"}).status_code, 400)
        self._save("1", ["1:1", "2:2"], interaction={"activeSeconds": 12, "brushActions": 2, "nested": {"x": 1}})
        self._save("0", [])
        history = list((self.data_root / "results" / "annotation_state" / "history").glob("sample_state_*.json"))
        self.assertEqual(len(history), 1)
        self.assertEqual(json.loads(history[0].read_text(encoding="utf-8"))["assessment"], "1")
        lines = [json.loads(line) for line in (self.data_root / "results" / "session_log.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([line["event"] for line in lines], ["session_start", "annotation_saved", "annotation_saved"])
        self.assertIn("os", lines[0]["server"])
        self.assertEqual(lines[1]["interaction"], {"activeSeconds": 12, "brushActions": 2})
        self.assertFalse(lines[1]["revisit"])
        self.assertTrue(lines[2]["revisit"])
        self.assertEqual(lines[2]["previousAssessment"], "1")
        self.assertEqual(lines[2]["previousMarkedCells"], 2)
        checksums = (self.data_root / "results" / "input_checksums.csv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(checksums[0], "image_filename,sha256")
        self.assertTrue(checksums[1].startswith("sample.png,"))

    def test_rejects_cross_site_and_non_json_writes(self):
        event = {"event": "page_hidden"}
        self.assertEqual(self.client.post("/log_event", json=event, headers={"Origin": "https://example.com"}).status_code, 403)
        self.assertEqual(self.client.post("/log_event", data=json.dumps(event), content_type="text/plain").status_code, 415)
        self.assertEqual(self.client.post("/log_event", json=event, headers={"Origin": "http://localhost"}).status_code, 200)
        self.assertEqual(self.client.post("/save_binary", data={}).status_code, 415)
        self.assertEqual(self.client.post("/save_binary", json={}).status_code, 404)
        self.assertNotIn("Access-Control-Allow-Origin", self.client.get("/app_info", headers={"Origin": "https://example.com"}).headers)

if __name__ == "__main__":
    unittest.main()
