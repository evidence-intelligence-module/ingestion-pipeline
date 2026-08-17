from __future__ import annotations

import hashlib
import json
import pickle
from pathlib import Path

from ingestion_pipeline.contracts import FEATURE_NAMES, METHODOLOGY_VERSION
from ingestion_pipeline.model import ArtifactModel


def publish_artifact(
    *,
    output_dir: str | Path,
    label_provenance: str,
    training_window: str,
    metrics: dict[str, float | None],
) -> dict[str, Path | str]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    artifact_path = output / "model.joblib"
    metadata_path = output / "model.metadata.json"

    payload = {
        "model": ArtifactModel(len(FEATURE_NAMES)),
        "validation_metrics": metrics,
        "feature_names": FEATURE_NAMES,
        "methodology_version": METHODOLOGY_VERSION,
        "label_provenance": label_provenance,
    }
    with artifact_path.open("wb") as handle:
        pickle.dump(payload, handle)

    checksum = hashlib.sha256(artifact_path.read_bytes()).hexdigest()
    metadata = {
        "feature_names": FEATURE_NAMES,
        "feature_schema_version": "phase0-v1",
        "label_provenance": label_provenance,
        "training_window": training_window,
        "validation_metrics": metrics,
        "artifact_checksum": checksum,
        "artifact_path": artifact_path.name,
    }
    metadata_path.write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "artifact_path": artifact_path,
        "metadata_path": metadata_path,
        "artifact_checksum": checksum,
    }

