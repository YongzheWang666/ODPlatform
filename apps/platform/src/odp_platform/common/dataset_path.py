#!/usr/bin/env python
# -*- coding:utf-8 -*-
# @FileName  :dataset_path.py
# @Time      :2026/5/26 10:21:52
# @Author    :雨霓同学
# @Project   :ODPlatform
# @Function  :
from __future__ import annotations

import logging
from pathlib import Path
from typing import  Sequence

from odp_platform.common import constants
from odp_platform.common.paths import  DATASET_CONFIGS_DIR

logger = logging.getLogger(__name__)

def resolve_dataset_path(data: str | Path) -> Path:
    data_path = Path(data)

    if data_path.is_absolute():
        return data_path

    config_candidate = DATASET_CONFIGS_DIR / data_path.name
    if config_candidate.exists():
        logger.info(f"从数据集配置目录加载: {config_candidate}")
        return config_candidate

    logger.warning(f"数据集yaml未在 {DATASET_CONFIGS_DIR} 找到 {data_path.name}\n")
    return data_path