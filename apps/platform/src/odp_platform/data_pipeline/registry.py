"""data_pipeline 注册表 + 统一参数包 + 能力声明。

设计要点:
    - 一个 dict (_REGISTRY) 存"format -> ConverterEntry"映射
    - @register 装饰器在 converter 文件被 import 时自动登记
    - core/ 下的 converter 模块由 pkgutil 自动发现, 新增格式无需改注册表
    - ConvertOptions 是所有 converter 共用的参数包
    - ConverterEntry 同时携带"实现函数 + 能力声明"
"""
from __future__ import annotations

import importlib
import logging
import pkgutil
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from odp_platform.common.constants import Task

logger = logging.getLogger(__name__)


@dataclass
class ConvertOptions:
    """所有 converter 共用的参数包。"""

    task: str = Task.DETECT
    """任务类型: detect / segment / ..."""

    classes: Optional[List[str]] = None
    """类别白名单。
    - 对 pascal_voc / coco: 一般为 None, converter 自己探测
    - 对 yolo: 必须传, 因为 yolo 格式不含类别名信息
    """

    coco_cls91to80: bool = False
    """COCO 专属: 是否做 91 类 → 80 类映射"""


ConverterFunc = Callable[[Path, Path, ConvertOptions], List[str]]
"""converter 函数签名:
    (input_dir, output_labels_dir, options) -> List[str](类别名)
"""


@dataclass(frozen=True)
class ConverterEntry:
    """注册表里一条记录: 函数 + 它的能力声明。"""

    func: ConverterFunc
    supported_tasks: Tuple[str, ...]

    def supports(self, task: str) -> bool:
        return task in self.supported_tasks


_REGISTRY: Dict[str, ConverterEntry] = {}


def register(
    format_name: str,
    supported_tasks: Tuple[str, ...] = (Task.DETECT,),
) -> Callable[[ConverterFunc], ConverterFunc]:
    """装饰器: 把一个 converter 函数注册到 _REGISTRY。"""

    def decorator(func: ConverterFunc) -> ConverterFunc:
        if format_name in _REGISTRY:
            logger.warning(f"格式 {format_name} 被重复注册, 后者覆盖前者")

        _REGISTRY[format_name] = ConverterEntry(
            func=func,
            supported_tasks=tuple(supported_tasks),
        )
        logger.debug(
            f"注册 converter: format={format_name}, "
            f"tasks={supported_tasks}"
        )
        return func

    return decorator


def get_converter(format_name: str) -> ConverterEntry:
    """按 format 名取出 ConverterEntry。

    Raises:
        ValueError: 未注册的格式
    """
    _lazy_init()

    if format_name not in _REGISTRY:
        raise ValueError(
            f"未注册的格式: {format_name!r}。"
            f"已注册: {sorted(_REGISTRY.keys())}"
        )

    return _REGISTRY[format_name]


def list_capabilities() -> Dict[str, Tuple[str, ...]]:
    """返回当前所有已注册格式 → 支持的 task 列表。"""
    _lazy_init()
    return {fmt: entry.supported_tasks for fmt, entry in _REGISTRY.items()}


_LAZY_INITIALIZED = False


def _lazy_init() -> None:
    """扫描 core/ 包, 触发其中所有模块的 @register 装饰器执行。"""
    global _LAZY_INITIALIZED

    if _LAZY_INITIALIZED:
        return

    from odp_platform.data_pipeline import core

    for module_info in pkgutil.iter_modules(core.__path__):
        if module_info.name.startswith("_"):
            continue
        importlib.import_module(f"{core.__name__}.{module_info.name}")

    _LAZY_INITIALIZED = True