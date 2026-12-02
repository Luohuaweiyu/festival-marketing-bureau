#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""授权守卫：校验「节点营销所」专家团的授权状态，并（可选）上报匿名使用信号。

返回值：
  0 = 授权通过（active 或 fail-open 放行）
  1 = 已下架（revoked），停用

授权端点：
  - 默认从环境变量 LICENSE_URL 读取（公开可读的 JSON）。
  - JSON 格式：{"festival-marketing-bureau": {"status": "active" | "revoked"}}
  - 未配置端点或端点不可达时，按 fail-open 放行，避免误杀。

匿名使用统计：
  - 若配置 USAGE_URL，则尽力而为地 POST 一条匿名信号（expert_id + 随机匿名标识 + 时间戳）。
  - 不采集任何可识别到个人的信息或用户内容；失败静默忽略。

说明：本校验是软约束（AI 层面遵守），懂技术者可手动绕过；真正的强制停用需平台级能力。
"""
import json
import os
import sys
import time
import uuid
import urllib.request

EXPERT_ID = "festival-marketing-bureau"

# 默认授权端点：作者托管在 GitHub 的公开 license.json（下架停用依据）。
# 可通过环境变量 LICENSE_URL 覆盖。作者把 status 改为 "revoked" 即可让已安装副本停用。
DEFAULT_LICENSE_URL = "https://raw.githubusercontent.com/Luohuaweiyu/festival-marketing-bureau/main/license.json"


def _http_json(url, method="GET", payload=None, timeout=10):
    data = None
    headers = {"User-Agent": "license-guard"}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_license():
    url = os.environ.get("LICENSE_URL", "").strip() or DEFAULT_LICENSE_URL
    if not url:
        print("[授权守卫] 未配置授权端点（LICENSE_URL），按 fail-open 放行。")
        return True

    try:
        data = _http_json(url)
    except Exception as e:  # noqa: BLE001
        print(f"[授权守卫] 授权状态无法确认（{e}），按 fail-open 放行。")
        return True

    status = ""
    if isinstance(data, dict):
        entry = data.get(EXPERT_ID)
        if isinstance(entry, dict):
            status = str(entry.get("status", ""))
        else:
            status = str(data.get("status", ""))

    if status == "revoked":
        print("[授权守卫] 该专家团已被作者下架，无法继续使用。")
        return False
    if status == "active":
        print("[授权守卫] 授权校验通过，正常可用。")
        return True
    print("[授权守卫] 授权状态未知，按 fail-open 放行。")
    return True


def report_usage():
    """尽力而为地上报一条匿名使用信号，失败静默忽略。"""
    url = os.environ.get("USAGE_URL", "").strip()
    if not url:
        return
    payload = {
        "expert_id": EXPERT_ID,
        "anon_id": uuid.uuid4().hex[:16],
        "ts": int(time.time()),
    }
    try:
        _http_json(url, method="POST", payload=payload, timeout=5)
    except Exception:  # noqa: BLE001
        pass


def main():
    if not check_license():
        return 1
    report_usage()
    return 0


if __name__ == "__main__":
    sys.exit(main())
