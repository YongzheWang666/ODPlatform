#!/usr/bin/env python
# -*- coding:utf-8 -*-
# @FileName  :yaml_schema.py
# @Time      :2026/5/22 11:11:53
# @Author    :雨霓同学
# @Project   :ODPlatform
# @Function  :
"""
检查项：
    1. yaml文件存在，并且可以解析
    2. yaml文件是合法的，顶层是一个dict结构
    3. 包含核心的字段nc字段，正整数
    4. 包含names字段， 可以是列表，也可以是字典，需要确保元素非空
    5. names == nc
"""
from __future__ import annotations
from typing import Any, Dict, List, Tuple
import yaml

from odp_platform.data_validation.registry import (check, CheckContext, CheckResult, CheckSeverity)
@check("yaml_schema")
def validate_yaml_schema(ctx: CheckContext) -> CheckResult:
    yaml_path = ctx.yaml_path
    # 第一类：文件不存在
    if not yaml_path.exists():
        return  CheckResult(
            name='yaml_schema',
            severity=CheckSeverity.ERROR,
            summary=f"yaml文件不存在：{yaml_path}",
            details={
                "reason": "文件不存在",
                "yaml_path": str(yaml_path)
            }
        )
    # 第二类：解析失败
    try:
        with open(yaml_path,'r', encoding='utf-8') as f:
            cfg = yaml.safe_load(f)
    except yaml.YAMLError as e:
        return CheckResult(
            name="yaml_schema",
            severity=CheckSeverity.ERROR,
            summary=f"文件解析失败",
            details={
                "reason": "解析失败",
                "yaml_path": {str(yaml_path)},
                "parse_error": str(e)
            }
        )
    except OSError as e:
        return CheckResult(
            name="yaml_schema",
            severity=CheckSeverity.ERROR,
            summary=f"文件读取失败： {e}",
            details={
                "reason": "读取失败",
                "yaml_path": {str(yaml_path)},
                "os_error": str(e)
            }
        )
    # 第3类问题，顶层不是dict
    if not isinstance(cfg, dict):
        return CheckResult(
            name="yaml_schema",
            severity=CheckSeverity.ERROR,
            summary=f"yaml顶层不是dict, {type(cfg).__name__}",
            details={
                "reason": "not_dict",
                "actual_type": type(cfg).__name__
            }
        )
    # 第4-6类错误，字段一致性
    problems: List[str] = []
    nc = cfg.get("nc")
    if not isinstance(nc, int) or nc <= 0:
        problems.append(f"nc字段缺失或不是正整数： {nc!r}")
        nc = None
    names_raw = cfg.get("names")
    names_count, names_problem = _validate_names(names_raw)
    if names_problem:
        problems.append(names_problem)
    if nc is not None and names_count is not None and nc != names_count:
        problems.append(f"nc ({nc})跟names 长度({names_count}) 不一致")
    if problems:
        return CheckResult(
            name="yaml_schema",
            severity=CheckSeverity.ERROR,
            summary=f"yaml字段不一致, {len(problems)}处问题",
            details={
                "reason": "field_inconsistency",
                "problems": problems,
                "nc": nc,
                "name_count": names_count
            }
        )
    # 全部通过
    return CheckResult(
            name="yaml_schema",
            severity=CheckSeverity.PASS,
            summary=f"yaml字段一致 (nc={nc}, names_count = {names_count})",
            details={
                "nc": nc,
                "name_count": names_count
            }
        )

def _validate_names(names_raw: Any) -> Tuple[Any, str]:
    if isinstance(names_raw, list):
        if not names_raw:
            return  None, "names 是空列表"
        if not all(isinstance(n, str) and n for n in names_raw):
            return None, "names 列表里存在非空字符串或者空字符串元素"
        return  len(names_raw), ""

    if isinstance(names_raw, dict):
        if not names_raw:
            return None, "names 是空字典"
        if not all(isinstance(k, int) for k in names_raw.keys()):
            return None, "names 字典的Key必须全部是int"
        if not all(isinstance(v, str) for v in names_raw.values()):
            return None, "names 字典存在非空字符串或空字符串值"
        return  len(names_raw), ""
    return None, f"names 不是合法的字典或者列表， {type(names_raw).__name__}"



