---
id: docs.generated.pitfalls
title: 踩坑索引
summary: 从 kind=pitfall 页面自动生成的失败模式索引；勿手改。
type: reference
kind: index
status: active
owner: "@platform"
source_type: doc
source: schema/taxonomy.json
last_reviewed: 2026-11-11
related: []
---

# 踩坑索引

> 生成文件，勿手改。运行 `python tools/repo-kit/generate.py --root . --write` 重建。
> 每个坑的权威内容在它自己的页面；本页只做导航。

## 未解决（1）

| 严重度 | 坑 | 症状 | scope | 曝光/采纳/事故 | status |
|---|---|---|---|---|---|
| high | [MediaRecorder 录 canvas 时标称帧率不等于实际帧率，视频被拉成慢动作](../问题记录/media-recorder-slowmo.md) | 导出的视频时长明显长于预期、动画像慢放；文件写着 60fps，逐帧看却远达不到。（+3 别名） | `general` | 1/1/1 | active |

## 已解决（0）

（无）

## 按适用范围

### `docs.index`

- [MediaRecorder 录 canvas 时标称帧率不等于实际帧率，视频被拉成慢动作](../问题记录/media-recorder-slowmo.md)（high）


## 按 scope

### `general`（1）

- [MediaRecorder 录 canvas 时标称帧率不等于实际帧率，视频被拉成慢动作](../问题记录/media-recorder-slowmo.md)（high）
