from __future__ import annotations

import hashlib


def split_assignments(scene_ids: list[str], validation_ratio: float = 0.2) -> dict[str, str]:
    assignments: dict[str, str] = {}
    threshold = int(validation_ratio * 10_000)
    for scene_id in scene_ids:
        bucket = int(hashlib.sha256(scene_id.encode("utf-8")).hexdigest()[:8], 16) % 10_000
        assignments[scene_id] = "validation" if bucket < threshold else "train"
    return assignments

