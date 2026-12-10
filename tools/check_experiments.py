#!/usr/bin/env python3
"""实验一致性自检：把握手约定变成可机读断言。

检查项（ERROR 会退出码 1）：
1. 每个 experiments/<分类>/<slug>.html 都有 screenshots/<slug>.png
2. 每个实验在 index.html 有卡片、在 README.md 索引表有一行
3. 每张截图都有对应实验（无孤儿图）
4. index.html 卡片引用的截图真实存在
5. 截图尺寸统一 1100×760（历史遗留见 SIZE_EXCEPTIONS，仅提示不阻塞）

无第三方依赖，CI 与本地同一份脚本。
"""
from __future__ import annotations

import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHOT_SIZE = (1100, 760)
# 接入本检查之前的历史截图，尺寸待统一；新实验不再豁免。
SIZE_EXCEPTIONS = {"snowflake", "star-spikes"}


def png_size(path: Path) -> tuple[int, int] | None:
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    htmls = sorted(
        p for p in (ROOT / "experiments").glob("*/*.html") if p.parent.name != "_template"
    )
    slugs = {p: p.stem for p in htmls}
    shots = {p.stem: p for p in (ROOT / "screenshots").glob("*.png")}
    index_text = (ROOT / "index.html").read_text(encoding="utf-8")
    readme_text = (ROOT / "README.md").read_text(encoding="utf-8")

    for path, slug in slugs.items():
        rel = path.relative_to(ROOT).as_posix()
        if slug not in shots:
            errors.append(f"缺少截图：screenshots/{slug}.png")
        if rel not in index_text:
            errors.append(f"index.html 缺少卡片：{rel}")
        if rel not in readme_text:
            errors.append(f"README 索引缺少行：{rel}")

    for slug, path in shots.items():
        if slug not in slugs.values():
            errors.append(f"截图无对应实验：screenshots/{slug}.png")
        size = png_size(path)
        if size != SHOT_SIZE and slug not in SIZE_EXCEPTIONS:
            errors.append(f"截图尺寸应为 {SHOT_SIZE[0]}×{SHOT_SIZE[1]}，实际 {size}：screenshots/{slug}.png")
        elif size != SHOT_SIZE:
            warnings.append(f"历史截图尺寸 {size}，待统一：screenshots/{slug}.png")

    for ref in re.findall(r'thumb:"([^"]+)"', index_text):
        if not (ROOT / ref).exists():
            errors.append(f"index 卡片引用了不存在的截图：{ref}")

    for w in warnings:
        print(f"  WARN  {w}")
    if errors:
        print("EXPERIMENTS CHECK: FAIL")
        for e in errors:
            print(f"  ERROR {e}")
        return 1
    print(f"EXPERIMENTS CHECK: PASS (experiments={len(htmls)}, screenshots={len(shots)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
