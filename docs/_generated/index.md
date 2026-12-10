---
id: docs.generated.index
title: 生成索引
summary: 从 frontmatter 自动生成的导航；勿手改。
type: reference
kind: index
status: active
owner: "@platform"
source_type: doc
source: schema/taxonomy.json
last_reviewed: 2026-11-11
related: []
---

# 生成索引

> 生成文件，勿手改。运行 `python tools/repo-kit/generate.py --root . --write` 重建。

## 按 type

### reference

| 页面 | kind | status | owner | tier | source |
|---|---|---|---|---|---|
| [文档索引](../index.md) | index | active | @simiely | normal | `README.md` |

## Pitfalls

| 坑 | severity | 症状 | applies_to | status |
|---|---|---|---|---|
| [MediaRecorder 录 canvas 时标称帧率不等于实际帧率，视频被拉成慢动作](../问题记录/media-recorder-slowmo.md) | high | 导出的视频时长明显长于预期、动画像慢放；文件写着 60fps，逐帧看却远达不到。 | `docs.index` | active |

## 全部页面

| id | 标题 | type | kind | status |
|---|---|---|---|---|
| `docs.index` | [文档索引](../index.md) | reference | index | active |
| `docs.pitfall.media-recorder-slowmo` | [MediaRecorder 录 canvas 时标称帧率不等于实际帧率，视频被拉成慢动作](../问题记录/media-recorder-slowmo.md) | how-to | pitfall | active |
