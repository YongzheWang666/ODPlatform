#!/usr/bin/env python
# -*- coding:utf-8 -*-

"""
ODPlatform 项目初始化入口脚本。

这个脚本位于仓库根目录的 scripts/ 下，
用于在开发阶段直接运行，并调用 odp_platform.cli.init_project 中的初始化逻辑。
"""

import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
PLATFORM_SRC = REPO_ROOT / "apps" / "platform" / "src"

sys.path.insert(0, str(PLATFORM_SRC))

from odp_platform.cli.init_project import initialize_project


if __name__ == "__main__":
    initialize_project()