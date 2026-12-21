# 手绘流程/架构图（图即代码）

`docs/assets/fig-*.png` 是 26 张手绘风格流程/架构图，由 `tools/diagrams/fig-*.json`
（Excalidraw 元素源数据）渲染生成。**不要手工改 PNG**：改源 JSON 后重新渲染。
fig-01–23 覆盖各章正文；fig-24（首页学习路线）、fig-25（仓库结构树）、fig-26（第8章控制器-子代理）于 2026-12-21 补全，至此现行教材的图形代码块全部手绘化。

## 重新渲染

依赖：Node.js（`roughjs`，与 Excalidraw 同款手绘引擎）、Python `playwright` + chromium。

```bash
# 1) 安装渲染依赖（roughjs 装到任意目录，用 NODE_PATH 指向即可）
npm install roughjs
python3 -m playwright install chromium   # 若默认目录无写权限，先 export PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/ms-playwright

# 2) 逐张渲染：元素 JSON -> 手绘 SVG -> 无头截图 PNG
export NODE_PATH=/path/to/node_modules
export PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/ms-playwright
for j in tools/diagrams/*.json; do
  n=$(basename "$j" .json)
  node tools/render_diagram.js "$j" "/tmp/$n.svg"
  python3 tools/shot_diagram.py "/tmp/$n.svg" "docs/assets/$n.png"
done

# 3) 自检（图片链接会被内部链接检查覆盖）
python3 tools/check_repo.py
```

## 约定

- 配色语义：输入蓝 / LLM 紫 / 工具橙 / 存储·成功绿青 / 判断黄 / 失败·中断红；回路与可选项用虚线。
- 中文 README 与英文 README 均插入同一张 PNG，原 ASCII 图折叠保留在 `<details>` 中，便于纯文本阅读与复制。
- 元素格式与 Excalidraw 兼容：`rectangle/ellipse/diamond/text/arrow`，`label.text` 自动居中。