---
id: docs.index
title: "文档索引"
summary: "procedural-drawing-lab 的文档入口：实验清单、目录规范、问题记录、规则与开发说明。"
type: reference
kind: index
status: active
owner: "@simiely"
topics: [canvas, animation]
source_type: doc
source: README.md
last_reviewed: 2026-12-10
related: []
---
# 文档索引

实验清单以 [README 的实验清单](../README.md#实验清单索引) 为准，本页只做导航，不重复维护列表。

## 项目入口

- [README](../README.md)：实验清单、快速开始与目录规范
- [AGENTS](../AGENTS.md)：项目规则、关键坑与常用命令
- [DEVELOPMENT](../DEVELOPMENT.md)：实现细节与排查记录
- [CHANGELOG](../CHANGELOG.md)：版本变更记录

## 实验分类

- 粒子动势
- 几何生成
- 径向扫描
- 品牌动效

新增实验时按 README 的「目录规范」建目录，并登记到 README 实验清单与 AGENTS 目录表。

## 问题记录

- [MediaRecorder 导出慢动作 · 改用 WebCodecs](问题记录/media-recorder-slowmo.md)：canvas 定帧导出的帧率与时长为什么不可信，以及正确做法
