# DEVELOPMENT.md · 开发说明

## 项目概览
- 目的：程序化作图（生成式 / 算法绘图）的前瞻实验场，纯前端零依赖单 HTML，浏览器内调参看效果
- 范围：experiments/ 每个文件即一个独立实验；index.html 为总入口卡片浏览
- 原则：单文件自包含、零依赖、中文命名、参数面板 + 可复现随机种子（确定性几何图形无需种子）

## 架构说明
- index.html：实验总览，卡片 + 分类/标签筛选（清单是 index.html 内硬编码的 `EXPERIMENTS` 数组，**不**自动扫描目录，新增实验必须手动登记）
- experiments/<名>.html：单实验，结构 = 画布 + 参数面板 + 重绘逻辑
- 品牌动效类没有 Canvas：结构 = 16:9 预览画布（`container-type: size`，内部尺寸用 `cqw`）+ 右侧参数面板 + CSS 动画；时长/延迟/缓动曲线以 CSS 变量（`--dur-*` / `--delay-*` / `--stagger-*` / `--ease-*`）下发，改参数即按模板重建节点重播
- experiments/_template/：新实验的复制骨架
- 无构建链：全部浏览器原生运行

## 如何新增一个实验（工作流）
1. 复制 `experiments/_template/index.html` 到 `experiments/<中文分类>/<英文 slug>.html`
2. 调整标题 / 描述 / 参数定义（面板自动生成滑杆；`color` / `select` 需模板支持）
3. 在绘图函数里写生成逻辑（读参数 → 画到 Canvas / SVG）
4. 本地打开验证调参流畅、控制台零报错
5. 出一张**真实截图**存到 `screenshots/<英文 slug>.png`（尺寸对齐同分类已有截图）
6. 在 `index.html` 的 `EXPERIMENTS` 数组加一张卡片（标题 / 说明 / 分类 / 标签 / 截图路径）
7. 更新 README 实验索引表（行序与 index 卡片顺序保持一致）+ CHANGELOG 追加版本
8. 更新**文档基线**：编辑 `schema/agents.template.md` 顶部的「文档基线」行（新日期 + 新版本 + **真实 commit hash**），再运行 `python tools/repo-kit/generate.py --root . --write` 重建 `AGENTS.md`、`llms.txt` 与 `docs/_generated/*`。`AGENTS.md` 是生成文件，**禁止手改**

> 第 5～8 步是硬性要求：漏登记会留下"有截图没卡片、有实验没索引"的不一致状态。第 8 步必须走「改模板 → 重生成」，直接改 `AGENTS.md` 会被 `generate.py --check` 判 `GENERATED_STALE`，CI 直接红灯。
>
> 基线行要填真实 commit hash，而单 commit 的 hash 在写入前不可知：按仓库现行做法拆成两个快进提交——`feat`（实验 + 四件套）与 `docs`（模板基线行 + 生成文件回填），后者引用前者的短 hash；也可用本地 git 预计算 commit 对象 sha 后单提交回填。

## 机器层校验（repo-kit 2.4.0 / spec 2.0.0）

2026-11-13 接入。push / PR 到 `main` 时 `.github/workflows/repo-check.yml` 自动跑三道闸门：

1. `python tools/repo-kit/check_repo.py --root .` —— frontmatter 词表与字段闭集、`source` 指向仓库内真实文件、链接与锚点、新鲜度
2. `python tools/repo-kit/generate.py --root . --check` —— 5 个生成文件是否与模板 / 页面一致
3. `tools/update-repo-kit.ps1 -Check` —— 按 `schema/kit.lock.json` 复核 4 个 kit 文件的 SHA256

推送前本地先跑一遍。改 `schema/agents.template.md` 或新增 `docs/` 页面后，必须 `--write` 重建再 `--check`。范围边界见 `schema/taxonomy.json`：`experiments/**`、`screenshots/**`、`.github/**`、`**/__pycache__/**` 在 ignore 里；`README.md` / `CHANGELOG.md` 免 frontmatter；`docs/` 下每页要有完整 frontmatter，`id` 点分小写、字段闭集、词表受控。

## 关键问题与方案（一坑一篇，格式与 knowledge-base 一致）

### 问题：轨迹按「任一端越界」剔除，导致某个流动方向永久黑屏

**TL;DR**：剔除整条轨迹要判「两端是否都在画布外」；只判「任一端越界」会在长尾长下把尚在画布内的轨迹整体丢掉 —— 表现是某个方向按下去一片黑。

- 问题：「电流」实验的「向右」方向在默认参数下画面全黑（画面覆盖率实测 **0.0000**），而「向上」方向一切正常。
- 根因：`drawLine` 原逻辑为「head 或 tail 任一端越界 → 丢弃整条轨迹」（向右时判 x 轴）。向右流动时轨迹沿 +x 推进，尾巴恒在画布**左侧**、与头部的距离等于 `tailLen`；默认长度 12.0× 下 `tailLen ≈ 9450px`，而重生阈值 `respawn = w + min(w,h)×0.3 = 1470px` —— 尾巴永远追不进画布，剔除条件恒真。「向上」方向只是**侥幸**正常：它的尾巴在画布**下方**，而该分支的越界判据检查的是上方（`tail.y < -margin`），方向相反所以不触发。
- 解决：改为「整条轨迹都落在画布外才剔除」，即同时判断 head 与 tail 是否落在同一侧之外（未进入 / 已完全离开各一条）。实测画面覆盖率 **0 → 0.073**，向上方向观感不变。
- 预防：① 凡「带尾迹的运动物体」的裁剪判断，一律用「轨迹包围盒是否与画布相交」，不要用「某个端点越界」；② **方向 / 轴可切换的实验必须每个方向单独验收**，只测默认方向会漏掉只在另一轴暴露的 bug；③ 验收用可量化指标（画布非黑采样点占比），不靠肉眼「看着有东西」。

---

### 问题：改参数重播，CSS 动画却纹丝不动；无头截图截到全黑的起始帧

**TL;DR**：① CSS 动画不认「重新加同名 class」，要重播只能换节点；② 截图黑屏是**采样时机**问题（虚拟时钟只快进定时器，动画走墙钟），不是页面 bug。

- 问题：调完节奏参数后画面没有从头播；同一份代码无头截图有时完整、有时全黑，且黑屏那张的 CSSOM 里 `opacity` 明明是 1。
- 根因：
  - 动画：`el.classList.remove('play-1'); el.classList.add('play-1')` 在同一帧内完成时，浏览器认为动画实例没变，不会重置计时（哪怕 `void offsetWidth` 也没用，只有 `animation:none` 后再回流才真的换实例）。
  - 截图：`--virtual-time-budget` 快进的是 `setTimeout / setInterval` 等虚拟时间，**CSS 动画时钟仍按墙钟走**。同一个 budget 两次执行，一次动画已跑完（终态）、一次刚起步（起始帧 opacity:0）——所以「黑屏」出现的时机与 budget 数值没有稳定对应关系，实测 budget=1200 黑、1600 亮、1200 再跑又亮。
- 解决：动画重播改为按模板重建节点（`contentTemplate` 克隆 → `replaceChild`，新节点 = 新动画实例），参数变化加 300ms 防抖 + 一帧 rAF 再重建，避免拖滑杆时每帧重建。截图改为连拍多张后用**亮度指标**挑（亮像素占比 / 均值，起始帧接近 0），不靠肉眼。
- 预防：① 凡「点一下要重播」的动效，一律走重建节点的入口，别指望切 class；② 验收动画截图必须量化（亮/暗像素占比、`getComputedStyle` 的 opacity），肉眼看「好像有东西」会把起始帧当成终态；③ 别拿 `--virtual-time-budget` 当「等待 N 毫秒」用。

---

### 问题：`@keyframes` 里用 `cqw`，整棵子树的动画卡在 0% 帧

**TL;DR**：容器查询单位只能用在静态布局属性上；写进 `@keyframes` 会让该容器内**所有**动画停在第 0 帧 —— 表现是"这个方案完全不显示"，而且换关键帧名、换缓动、加父层动画都救不回来。

- 问题：「启动动画」改用 `container-type: size` + `cqw` 做尺寸后，方案 3「弹性错位」整体不显示：画布内只剩副标题，图标与主标全无。奇怪的是方案 1 用同样的机制却正常。
- 排查（全部可复现，各跑 3 遍指标稳定）：
  - 把 CSS 单独拿出来写死 `class="play-3"`（不跑 JS）→ 仍然不显示 ⇒ 排除 JS 与重播逻辑。
  - `document.styleSheets[0].cssRules` 里 55 条规则、9 个 keyframes 全部解析成功 ⇒ 排除语法错误。
  - 计算样式：图标 `animation-name=anim3-icon`、`playState=running`、`currentTime=0`，且 rect 恰为 `31.5 × scale(.5) = 16px` ⇒ 动画**存在但永远停在 0% 帧**。
  - 只留图标规则（删掉文字与副标题规则）→ 图标正常显示；只要把带 `translateX(-2cqw)` 的那两条规则加回来，图标也跟着一起失效。
  - 把 `translateX(±2cqw)` 换成 `±12px` → 文字恢复；再把 `anim3-icon` 的 100% 帧补上 `filter` → 图标恢复。三方案终态亮像素占比由 **0.049 → 0.378~0.386**。
- 根因：`@keyframes` 中的容器查询单位在当前内核下解析不可靠，会让动画一直处于"未开始"状态（`currentTime=0` 且不推进），并且影响同一子树内的其它动画。方案 1 之所以"正常"，只是它的 0% 帧同样 `opacity:0`，肉眼分不清是"跑完了"还是"没开始"。
- 解决：关键帧里的位移一律改成相对自身的 `%`（`translateY(40%)` / `translateX(±55%)`），模糊与阴影用 `px`；`cqw` 只保留在 `width` / `font-size` / `padding` 等静态属性上。
- 预防：① 写动效前先确认关键帧里没有 `cqw` / `cqh` / `cqi`；② 每个方案都要单独截图验收，别只测默认方案（方案 1 的"正常"是假象）；③ 验收看**动画是否真的推进**（`getAnimations()[0].currentTime` 是否 > 0、终态 opacity 是否为 1），而不是看元素"有没有那么点影子"。

---

### 问题：MediaRecorder 导出的「60fps」视频实际是慢动作，时长被拉长约 3 倍

**TL;DR**：MediaRecorder 按**帧进入轨道的真实墙钟间隔**打时间戳，`requestFrame()` 只决定「何时取帧」，不能指定帧时间戳。渲染一帧的耗时超过帧间隔时，视频就被拉长；要帧率与时长精确，改用 WebCodecs（`VideoEncoder`）按帧号累加时间戳，再用 muxer 封装。

- 问题：冲击波实验导出「1920×1920 / 60fps / 96 帧」，脚本按帧数算出 1.6 秒，播放器解码出的真实时长却是 **4.62 秒**，动画像慢放；设 120fps 更糟（墙钟 4.1 秒、真实时长同样被撑大）。
- 根因：MediaRecorder 面向实时流，时间基准取帧写入轨道的实际时刻。1920² 下单帧「渲染 + requestFrame」远超 1/60 秒，帧间隔被真实耗时撑大，标称帧率形同虚设。`captureStream(0)` 只是手动触发取帧，不改变时间戳来源。
- 解决：改为 `VideoEncoder` 逐帧编码，`new VideoFrame(canvas, {timestamp: i * 1e6 / fps, duration: 1e6 / fps})`，时间戳与渲染耗时完全解耦；用 webm-muxer 的 `ArrayBufferTarget` 封装，首帧 `keyFrame:true`，`flush()` 后 `finalize()` 取 buffer。实测 60fps/512 墙钟 0.9 秒、真实 **1.583 秒**；120fps/1920 共 192 帧、真实 **1.591 秒**。
- 预防：① 导出后必须用播放器读 `video.duration` 验收，别把状态栏「总帧数 ÷ 帧率」的标称值当真实时长；② 需要精确帧率 / 时长的定帧动画一律走 WebCodecs，MediaRecorder 只适合真实时录制；③ 编码器用 `VideoEncoder.isConfigSupported()` 异步探测 vp09 → vp8 回退，别硬编码一种 codec。

---

> 生长式规则：README 超 150 行拆 docs/使用指南.md、docs/API.md；本文件超 200 行拆 docs/架构.md、docs/问题记录/。`AGENTS.md` 是生成文件，不再按词数手拆 `rules/*.md`，规则增删一律改 `schema/agents.template.md` 后重生成；新增 docs 页要按 `docs/_template.md` 补齐 frontmatter 并纳入机器层校验。