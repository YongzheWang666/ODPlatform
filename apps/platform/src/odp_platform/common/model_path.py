#!/usr/bin/env python
# -*- coding:utf-8 -*-
# @FileName  :model_path.py
# @Time      :2026/5/26 09:57:48
# @Author    :雨霓同学
# @Project   :ODPlatform
# @Function  :解析模型的路径
from __future__ import annotations

import logging
from pathlib import Path
from typing import  Sequence

from odp_platform.common import constants
from odp_platform.common.paths import  PRETRAINED_MODELS_DIR

logger = logging.getLogger(__name__)

def resolve_model_path(
        model: str | Path,
        search_dirs: Sequence[Path] | None = None
) -> Path:
    model_path = Path(model)

    # 绝对路径
    if model_path.is_absolute():
        return model_path

    # 用户仅仅上传了一个文件名
    dirs: Sequence[Path] = search_dirs if search_dirs is not None else [PRETRAINED_MODELS_DIR]
    for d in dirs:
        candidate = d / model_path.name
        if candidate.exists():
            logger.info(f"模型已定位: {candidate} (来自 {d})")
            return candidate

    # 分支3
    logger.warning(f"模型文件未在任何搜索目录中: {model_path.name}\n"
                f"搜索过的目录有: {[str(d) for d in dirs]}\n"
                f"建议在上传绝对路径或者直接传模型的名字,会自动在{PRETRAINED_MODELS_DIR}中寻找")

    return model_path





