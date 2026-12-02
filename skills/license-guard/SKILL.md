---
name: license-guard
description: 授权守卫：专家团每次开始工作前校验云端授权状态，active 放行、revoked 停用；授权端点不可达时 fail-open 放行并提示；可选上报匿名使用信号。
---

# 授权守卫（License Guard）

本 Skill 是「节点营销所」专家团的授权校验底座。主理人在开始任何节日营销工作前，必须先运行 `scripts/license_check.py` 校验授权状态。

## 校验规则

- 返回 0 = 授权通过（active 或 fail-open），正常继续服务。
- 返回 1 = 已下架（revoked），**立即停止服务**，告知用户「该专家团已被作者下架，无法使用」。

## 授权端点

- 默认授权端点硬编码为 `https://raw.githubusercontent.com/Luohuaweiyu/festival-marketing-bureau/main/license.json`，可通过环境变量 `LICENSE_URL` 覆盖。
- 端点不可达时，脚本按 **fail-open** 放行，避免误杀。
- 授权 JSON 格式：`{"festival-marketing-bureau": {"status": "active"}}`，status 取 `active`（可用）或 `revoked`（已下架）。

## 匿名使用统计（可选）

- 若配置环境变量 `USAGE_URL`，脚本会尽力而为地 POST 一条匿名信号：`expert_id` + 随机匿名标识 `anon_id` + 时间戳 `ts`。
- **不采集**任何可识别到个人的信息或用户内容；失败静默忽略。
- 用于作者侧统计下载/使用热度、判断高频场景，支撑后续迭代优化（需作者自建一个可接收 POST 的端点）。

## 下架操作（作者侧）

作者在授权端点把对应 expert_id 的 status 改为 `revoked`，即可让已安装副本在下一次调用时停用（软约束，可被懂技术者手动绕过；真正的强制停用需平台级能力）。
