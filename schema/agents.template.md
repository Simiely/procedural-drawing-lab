# AGENTS.md · 项目规则

> 📌 **文档基线**：2026-12-10（v0.16.3，commit `342b538`）机器层升 repo-kit 2.10.0 / 规范 3.0.0；接真源 co_change 与实验自检、坑库落页
> **新增实验或变更规则基线时，请更新此行**（新日期 + 新版本 + 新 commit hash），并在 CHANGELOG 追加版本；纯维护修复不推进基线、不发版本
>
> 生成文件，勿手改。改规则请改 `schema/agents.template.md`，再运行 `python tools/repo-kit/generate.py --root . --write`。

## 技术栈
- 纯前端：原生 HTML + CSS + JS，**零依赖、零构建**（无 npm / 打包器）
- 绘图用原生 Canvas 2D 或内嵌 SVG；动效类可用 SVG + CSS 动画（见 `品牌动效`）；如需更高性能图表运行时再评估 WebGL/库，非必要不引入
- 确需第三方能力时**把库内联进单文件**（例：`webm-muxer` 约 70KB，供 WebCodecs 封装用），仍算零外部依赖；禁止 CDN / 外链脚本，保证双击离线可运行

## 关键坑
- 参数面板值变化要 `requestAnimationFrame` 防抖重绘，避免滑杆拖动卡顿
- Canvas 要按 `devicePixelRatio` 设置实际尺寸并 `setTransform(DPR,0,0,DPR,0,0)`，避免高分屏模糊
- **静态单帧渲染时透明度别设太低**（如 globalAlpha<0.1 且画一次就停 → 黑板一片看不见）；轨迹类效果普通透明度 0.2~0.35 即可
- 每个实验自包含，**不**引用其他实验脚本，保障"单文件打开即用"
- **需要精确帧率 / 时长的导出用 WebCodecs（`VideoEncoder` + muxer），别用 MediaRecorder**：后者按帧写入轨道的真实墙钟间隔打时间戳，渲染慢于帧间隔时视频会变成慢动作（实测标称 60fps 的视频真实时长 4.62 秒 ≈ 3 倍）；WebCodecs 的帧时间戳按帧号累加，与渲染耗时无关。详见 DEVELOPMENT.md
- **视频导出**走 `canvas.captureStream()` + `MediaRecorder`：导出期间必须保持标签页在前台（后台标签页 rAF 被节流会丢帧）；分辨率/帧率过高易掉帧，导出失败先降这两项
- 导出循环视频时，**`recorder.stop()` 之前不要长等**：录制器仍在跑，会把末帧的静止画面一并录进尾部，循环回接时明显停顿。末帧用 `stream.getVideoTracks()[0].requestFrame()` 推流，只等一个帧间隔即可（实测尾段由 ~300ms 压到 ~20ms）
- 循环视频的时长要按**实际录制**算，别用「总帧数 ÷ 帧率」当实际时长展示——那个是标称值，会少报
- 参数滑杆若只改状态、把重绘全交给 rAF 循环，**暂停态会失效**（循环提前 return，拖滑杆只有数字在动）。要么在控件回调里补一次立即重绘，要么统一走一个 `requestRedraw()` 入口
- 视频循环要"无缝"，导出的循环周期须按帧率对齐（`round(周期×帧率)/帧率`），否则首尾差一帧会抖动
- **剔除「整条轨迹 / 整个图形」时，判「两端是否都落在画布外」，不要判「任一端越界」**：后者在长尾长下会把仍可见的轨迹整体丢掉 —— 「电流」的向右方向曾因此永久黑屏（尾巴恒在左侧、距离=尾长，永远追不进画布），详见 DEVELOPMENT.md
- 带尾迹缓冲的轨迹类实验，开销 ∝ **轨迹点数 × 条数**。「电流」实测：数量 30 → 60fps；数量 1500 + 长度 12× → 约 26fps。**长度直接决定每条轨迹的点数**，调参时优先加数量、谨慎拉长度
- 方向可切换的实验，**每个方向都要单独验收**，不能只测默认方向（「电流」的 bug 正是只在向右时暴露）
- CSS 动画的「重播」**必须换节点**：给同一个元素重新加同名 class、或改 `animation` 值，都不会让动画从 0 重新计时（浏览器认为还是同一个动画实例）。本仓库统一做法是重建 `innerHTML`，新节点即新的动画；想保留节点就得 `animation:none` → 强制回流 → 再恢复
- **同一个元素上别让两个动画动同一个属性**（典型是 `filter`）：后声明的那个会整体覆盖前一个，「入场模糊 + 呼吸光晕」写在一个元素上就会互相顶掉。分开挂到内外两层元素
- `prefers-reduced-motion` 降级时，光写 `animation-duration:.01ms` 不够：`infinite` 的光晕会以每 0.01ms 一轮空转（视觉抖动 + 白烧 CPU），必须同时把 `animation-iteration-count` 设为 1
- **带入场动画的页面做无头截图，别指望一次成功**：`--virtual-time-budget` 只快进定时器，CSS 动画仍按墙钟走，同一个 budget 可能截到起始帧（黑屏/空白）。见「常用命令」里的取图办法
- **`@keyframes` 里不要用 `cqw` / `cqh` 等容器查询单位**：会让该子树内的动画全部卡在 0% 帧（元素永远 `opacity:0`，看起来像"动画没生效"）。关键帧里的位移改用相对自身的 `%`（`translateY(40%)`）或 `px`，`filter` 的模糊/阴影也用 `px`；`cqw` 只用在**静态布局属性**上（`width` / `font-size` / `padding`）
- 关键帧的 **100% 帧要把参与过渡的属性写全**：`anim3-icon` 的 100% 漏了 `filter`，即使动画跑到终点图标也停在 `blur(8px)` 的观感上；每个用到的属性最好首尾都显式给值
- **无头 dump-dom 模式的视口高度 ≠ `--window-size`**：window-size=1100,760 时实测 `innerHeight` 只有 668（`outerHeight`=760），且过早测量（约 <600ms）还会抓到 resize 中间态（outer 已 760、inner 还是 668）。做「760 折叠线」布局校验时要等视口稳定后按 `innerHeight` 实测值量，别信 window-size
- **亮度阈值口径要按整帧统一，且因页面版式而异**：「启动动画」整帧终态亮像素占比 ≈0.086（黑底画布占大面积）、坏状态 ≈0.049；换算到 `.screen` 裁区才是 ≈0.38。跨实验复用亮度判据前先确认量的是整帧还是裁区

## 约定
- UI 标签、注释一律中文；标题中英文皆可
- 一个实验 = 一个独立 HTML，从 `experiments/_template/` 复制骨架
- **文件命名**：分类目录用中文（见下目录表），实验文件名用英文 slug（如 `star-spikes.html`）
- 每个实验需要一张真实截图，存到 `screenshots/<实验英文名>.png`，并在 README 索引 + index.html 卡片登记
- 新增**分类**时：在 `experiments/` 下建中文文件夹，并把分类登记进本文件下方「目录分类表」

## 目录分类表
| 分类目录 | 收什么 |
|---|---|
| `粒子动势` | 粒子 / 湍流 / 流动类动态效果 |
| `几何生成` | 参数化几何图形、星芒、分形、对称图案 |
| `径向扫描` | 旋转光束、雷达扫描类径向扫描动效 |
| `品牌动效` | 品牌 Logo 入场、启动动画、界面转场类动效（CSS / SVG 动画，无 Canvas） |

## 常用命令
- 无需构建。本地预览：浏览器直接打开文件，或 `python -m http.server`
- 截图（无头 Edge）：`msedge --headless=new --screenshot=out.png --window-size=..., --force-device-scale-factor=1 文件url`
  - **带入场动画的页面要多截几张挑**：`--virtual-time-budget` 只快进 `setTimeout/setInterval`，CSS 动画时钟仍走墙钟，同一 budget 可能截到起始帧（全黑）。取终态图的两种可靠办法：① 同参数连拍 3～5 张，用亮度指标挑（终态 `bright%`≈2.5、`mean`≈6.6；起始帧 `bright%`=0），别靠肉眼；② 加 `--force-prefers-reduced-motion` 让页面自身降级到终态再截
- 发布：改 CHANGELOG + 更新 README 索引表 + index.html 卡片 + 编辑 `schema/agents.template.md` 基线行后运行 `python tools/repo-kit/generate.py --root . --write`（`AGENTS.md` 为生成文件，勿手改）

## 详细规则（机器层：唯一真源是 schema/agents.template.md）
- 规则正文内联在上面各节；`AGENTS.md` 由模板与占位符生成，改完必须 `--write` 重建再 `--check`，不再按词数手拆
- 旧文档提到的 `rules/技术栈.md` / `rules/常见坑.md` / `rules/实验规范.md` 从未创建，也不再作为拆分目标，别去打开

## 当前规模

- 页面：{{PAGES}}（critical={{CRITICAL}}）
- 按 type：{{TYPES}}
- 词表版本：{{VERSION}}
