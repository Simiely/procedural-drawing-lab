---
id: docs.pitfall.media-recorder-slowmo
title: MediaRecorder 录 canvas 时标称帧率不等于实际帧率，视频被拉成慢动作
summary: 用 MediaRecorder 导出 canvas 动画时，帧时间戳取真实写入间隔，渲染慢于帧间隔就会得到慢动作视频——需要精确帧率与时长时应改走 WebCodecs。
type: how-to
kind: pitfall
status: active
owner: "@simiely"
severity: high
silence: silent
scope: general
symptom: 导出的视频时长明显长于预期、动画像慢放；文件写着 60fps，逐帧看却远达不到。
symptoms:
  - 导出视频变慢动作
  - 视频时长比预期长好几倍
  - 标称 60fps 实际帧率很低
cause: MediaRecorder 面向实时流，帧时间戳按帧实际写入轨道的墙钟间隔生成；captureStream(0) 的 requestFrame() 只决定「何时取帧」，不能指定帧时间戳。单帧「渲染 + 推帧」耗时超过 1/帧率 时，帧间隔被真实耗时撑大，标称帧率形同虚设。
detect: 用 `<video>` 读 `duration`，与「总帧数 ÷ 帧率」对比；偏差超过 20% 即命中（状态栏自报的时长永远正确，不能作为判据）。
avoid: 需要帧率精确、时长可控的定帧动画，改用 WebCodecs：`VideoEncoder` 编码 + muxer 封装，`VideoFrame` 的 timestamp 按帧号累加（`i * 1e6 / fps`），与渲染耗时完全解耦。
recover: 1) 把导出循环换成 VideoEncoder 逐帧编码；2) 用 webm-muxer 的 ArrayBufferTarget 封装，首帧 keyFrame；3) 重导出后用 `video.duration` 复核通过才算修好。
triggers:
  - "before_task: 要给 canvas 动画加视频导出前"
  - "when_calling: 调用 MediaRecorder 或 requestFrame 时"
applies_to: [docs.index]
source_type: code
source: experiments/粒子动势/shockwave-burst.html
last_reviewed: 2026-12-10
review_days: 90
confidence: high
related: ["docs.index:see-also"]
---

# MediaRecorder 录 canvas 时标称帧率不等于实际帧率

## 症状

导出「1920×1920 / 60fps / 96 帧」的 WebM，脚本按帧数算出 1.6 秒，播放器解码出的真实时长却是 4.62 秒，动画像慢放；把帧率调到 120 更糟——帧数翻倍，真实时长同样被撑大。

## 根因

MediaRecorder 是实时录制 API：帧时间戳取「帧实际写入轨道」的墙钟时刻。`captureStream(0)` + `requestFrame()` 只是手动触发取帧，并不改变时间戳来源。因此当单帧渲染（本例 1920² 的双离屏图层 + 粒子绘制）耗时远超 1/60 秒时，帧间隔被真实耗时撑大，输出的时间轴跟着变长。

状态栏显示的「1.6 秒」是按帧数 ÷ 帧率算的**标称值**，不是视频真实时长，所以看起来一切正常。

## 判据

读真实时长：`document.createElement('video')` 加载导出文件，`onloadedmetadata` 里取 `duration`。
与「帧数 ÷ 帧率」比较：偏差 > 20% 即为命中；本例 4.62 / 1.60 ≈ 2.9 倍。

## 避免

需要精确帧率的定帧导出，用 WebCodecs：

```js
const frame = new VideoFrame(canvas, { timestamp: i * 1e6 / fps, duration: 1e6 / fps });
encoder.encode(frame, { keyFrame: i === 0 });
frame.close();
```

时间戳由帧号决定，与渲染快慢无关；封装用 webm-muxer（可内联，保持单文件零外部依赖）。

## 恢复

1. 导出循环改为 `VideoEncoder` 逐帧编码，`flush()` 后 `finalize()` 取 buffer；
2. 编码器用 `VideoEncoder.isConfigSupported()` 异步探测 `vp09` → `vp8` 回退；
3. 重导出后用 `<video>.duration` 复核，误差在末帧取整量级（本例 1.583 / 1.591 秒）才算修好。

## 证据

- 实验：`experiments/粒子动势/shockwave-burst.html` 的导出实现；
- 对比数据：MediaRecorder 60fps/96 帧 → 真实 4.623 秒；WebCodecs 同配置 → 1.583 秒，120fps/192 帧 → 1.591 秒；
- 事故记录：`DEVELOPMENT.md`「MediaRecorder 导出的标称 60fps 视频实际是慢动作」。

## 计数与复核

- 曝光 / 采纳 / 事故 / 误报见 `metrics/pitfalls.json`；
- 复核周期 90 天（`severity: high`），到期后确认 WebCodecs 方案仍适用。
