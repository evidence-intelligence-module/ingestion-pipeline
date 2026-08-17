from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path

from ingestion_pipeline.contracts import FEATURE_NAMES


@dataclass(frozen=True)
class LabelRecord:
    scene_id: str
    damage_fraction: float
    provenance: str


def load_corpus_manifest(path: str | Path) -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_label_records(path: str | Path) -> list[LabelRecord]:
    rows: list[LabelRecord] = []
    with Path(path).open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rows.append(
                LabelRecord(
                    scene_id=row["scene_id"],
                    damage_fraction=float(row["damage_fraction"]),
                    provenance=row["provenance"],
                )
            )
    return rows


def build_feature_rows(manifest: list[dict]) -> list[dict]:
    rows: list[dict] = []
    for scene in manifest:
        feature_values = scene["feature_values"]
        ordered = {name: float(feature_values.get(name, 0.0)) for name in FEATURE_NAMES}
        rows.append(
            {
                "scene_id": scene["scene_id"],
                "features": ordered,
                "feature_schema_version": "phase0-v1",
                "provenance": scene["provenance"],
            }
        )
    return rows

