from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path
from typing import List

import yaml

from odp_platform.data_pipeline.split.manifest import SplitManifest

logger = logging.getLogger(__name__)


def write_dataset_yaml(
    yaml_path: Path,
    *,
    dataset_root: Path,
    classes: List[str],
    manifest: SplitManifest,
    dataset_name: str,
    source_format: str,
    task: str,
) -> None:
    doc = {
        "path": str(dataset_root.resolve()),
        "train": "train/images",
        "val": "val/images",
        "test": "test/images",
        "nc": len(classes),
        "names": {i: name for i, name in enumerate(classes)},
        # odp_meta: 非标准, 仅供我们自己读
        "odp_meta": {
            "dataset": dataset_name,
            "source_format": source_format,
            "task": task,
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "split": {
                "train_rate": round(manifest.train_rate, 6),
                "val_rate": round(manifest.val_rate, 6),
                "test_rate": round(manifest.test_rate, 6),
                "random_state": manifest.random_state,
                "counts": manifest.summary(),
            },
            "schema_version": 1,
        },
    }

    yaml_path.parent.mkdir(parents=True, exist_ok=True)
    with yaml_path.open("w", encoding="utf-8") as f:
        yaml.safe_dump(doc, f, sort_keys=False, allow_unicode=True)

    logger.info(f"配置文件已经写入 dataset yaml: {yaml_path}")