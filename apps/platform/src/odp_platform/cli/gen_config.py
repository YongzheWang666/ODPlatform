#!/usr/bin/env python
# -*- coding:utf-8 -*-
# @FileName  :gen_config.py
# @Time      :2026/5/25 11:29:08
# @Author    :雨霓同学
# @Project   :ODPlatform
# @Function  :
# ============================================================
# python -m 入口
# ============================================================
from pathlib import Path
import argparse
from odp_platform.runtime_config.generator import ConfigGenerator

def main():
    """命令行入口: odp-gen-config <name>  (也支持 python -m odp_platform.runtime_config.generator <name>)"""
    # 延迟导入: 避免 generator 被 import 时拉一堆依赖
    from odp_platform.common.paths           import runtime_config_path
    from odp_platform.runtime_config.train   import YOLOTrainConfig
    from odp_platform.runtime_config.val     import YOLOValConfig
    from odp_platform.runtime_config.infer   import YOLOInferConfig   # ★ infer 闭环

    parser = argparse.ArgumentParser(
        prog="odp-gen-config",
        description="从 Pydantic 配置类反射生成 YOLO 运行配置 YAML 模板",
    )
    parser.add_argument(
        "name",
        choices=["train", "val", "infer"],            # ★ 加 infer
        help="要生成的配置名 (train / val / infer)",
    )
    parser.add_argument(
        "-o", "--output",
        type=Path,
        default=None,
        help="输出路径 (默认: configs/runtime/<name>.yaml)",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="覆盖已有文件 (默认不覆盖, 保护用户编辑过的 yaml)",
    )
    parser.add_argument(
        "--no-backup",
        action="store_true",
        help="覆盖时不备份原文件 (默认会备份成 <name>.yaml.bak.<时间戳>)",
    )
    args = parser.parse_args()

    # name → (config_class, title) 映射 (★ 数据驱动, 加新模式只加一行)
    CONFIG_CLASS_MAP = {
        "train": (YOLOTrainConfig, "YOLO 训练配置"),
        "val":   (YOLOValConfig,   "YOLO 验证配置"),
        "infer": (YOLOInferConfig, "YOLO 推理配置"),     # ★ infer 闭环
    }
    config_class, title = CONFIG_CLASS_MAP[args.name]

    # 输出路径默认走 paths.py 的 helper (走 SSoT, 不自拼)
    output_path = args.output or runtime_config_path(args.name)

    # 生成
    gen = ConfigGenerator()
    success = gen.generate(
        config_class,
        output_path,
        overwrite=args.overwrite,
        backup=not args.no_backup,
        title=title,
    )

    if success:
        print(f"✓ 已生成: {output_path}")
    else:
        print(
            f"- 文件已存在, 未覆盖 (避免覆盖你已编辑的配置).\n"
            f"  路径: {output_path}\n"
            f"  如需重新生成, 加 --overwrite (覆盖前会自动备份)"
        )


if __name__ == "__main__":
    main()

