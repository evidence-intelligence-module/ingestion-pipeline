from __future__ import annotations

import importlib.util
import json
import pickle
import sys
import tempfile
import types
import unittest
from pathlib import Path

from ingestion_pipeline.artifact import publish_artifact
from ingestion_pipeline.contracts import FEATURE_NAMES, METHODOLOGY_VERSION
from ingestion_pipeline.dataset import build_feature_rows, load_corpus_manifest, load_label_records
from ingestion_pipeline.splits import split_assignments


class IngestionPipelineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture_root = Path(__file__).parent / "fixtures"
        self.tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tempdir.cleanup)

    def test_feature_rows_follow_declared_order(self) -> None:
        manifest = load_corpus_manifest(self.fixture_root / "corpus_manifest.json")
        rows = build_feature_rows(manifest)
        self.assertEqual(list(rows[0]["features"].keys()), FEATURE_NAMES)
        self.assertEqual(rows[0]["provenance"]["source_dataset"], "fixture-sentinel-2")

    def test_label_records_preserve_provenance(self) -> None:
        labels = load_label_records(self.fixture_root / "labels.csv")
        self.assertEqual(labels[0].provenance, "synthetic fixture labels")

    def test_split_assignments_are_deterministic(self) -> None:
        scene_ids = ["scene-001", "scene-002", "scene-003"]
        self.assertEqual(split_assignments(scene_ids), split_assignments(scene_ids))

    def test_artifact_contains_metadata_and_checksum(self) -> None:
        published = publish_artifact(
            output_dir=Path(self.tempdir.name),
            label_provenance="synthetic fixture labels",
            training_window="2025-01-01/2026-01-01",
            metrics={"mae": 0.1, "rmse": 0.2, "nrmse": 0.3},
        )
        metadata = json.loads(Path(published["metadata_path"]).read_text(encoding="utf-8"))
        self.assertEqual(metadata["feature_names"], FEATURE_NAMES)
        self.assertEqual(metadata["artifact_checksum"], published["artifact_checksum"])
        with Path(published["artifact_path"]).open("rb") as handle:
            payload = pickle.load(handle)
        self.assertEqual(payload["methodology_version"], METHODOLOGY_VERSION)

    def test_eim_loader_can_load_published_artifact(self) -> None:
        published = publish_artifact(
            output_dir=Path(self.tempdir.name),
            label_provenance="synthetic fixture labels",
            training_window="2025-01-01/2026-01-01",
            metrics={"mae": 0.1, "rmse": 0.2, "nrmse": 0.3},
        )

        joblib_module = types.ModuleType("joblib")
        joblib_module.load = lambda path: pickle.load(open(path, "rb"))
        joblib_module.dump = lambda payload, path: pickle.dump(payload, open(path, "wb"))
        sklearn_module = types.ModuleType("sklearn")
        ensemble_module = types.ModuleType("sklearn.ensemble")

        class RandomForestRegressor:
            def __init__(self, **kwargs):
                self.kwargs = kwargs

        ensemble_module.RandomForestRegressor = RandomForestRegressor
        sklearn_module.ensemble = ensemble_module

        self.addCleanup(sys.modules.pop, "joblib", None)
        self.addCleanup(sys.modules.pop, "sklearn", None)
        self.addCleanup(sys.modules.pop, "sklearn.ensemble", None)
        sys.modules["joblib"] = joblib_module
        sys.modules["sklearn"] = sklearn_module
        sys.modules["sklearn.ensemble"] = ensemble_module

        ai_ml_path = (
            Path(__file__).resolve().parents[2]
            / "evidence-intelligence-module"
            / "src"
            / "evidence_intelligence"
            / "models"
            / "ai_ml.py"
        )
        spec = importlib.util.spec_from_file_location("eim_ai_ml_module", ai_ml_path)
        module = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(module)

        loaded = module.AiMlModel.load(str(published["artifact_path"]))
        result = loaded.predict({name: 0.25 for name in FEATURE_NAMES}, harvest_index=0.4)
        self.assertEqual(result.confidence_or_accuracy["status"], "trained")
        self.assertEqual(result.confidence_or_accuracy["label_provenance"], "synthetic fixture labels")


if __name__ == "__main__":
    unittest.main()
