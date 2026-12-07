# Paper Figure Craft 外部案例验证

2026-12-07 · 6 张外部参考图，12 次完整重绘与 2 次局部精修。

## 测试方法

从 5 个公开 GitHub 项目选择 6 张图，以提交哈希固定来源。4 张用于改进流程，另外 2 张在新版冻结后才打开。每张图使用同一提示词和对应版本的 Skill 独立重绘一次，提供 SVG、实际渲染的 PNG 和 174 mm 通栏预览。

每图预先列出 5 项可观察的关系检查，包括流向、分支、图例或公式对应位置。将原图和渲染统一为 1,028 px 宽，计算可见内容的灰度 SSIM 和容许 2 px 偏差的边缘 F1。两项分数越高，表示在该尺度下的图像越相近。混合图的分数也包含保留的局部图像。源稿另查原生文字及可独立替换的素材。

### 实际使用的提示词

```text
用 $paper-figure-craft，根据附图尽量忠实地重绘科研图。保持原图比例，保留可读的文字、符号、图例和科学关系。主要文字、模块、连线和箭头保留为可编辑对象，必要的局部图片保持独立可替换。交付可编辑 SVG 和实际渲染的 PNG，按 174 mm 通栏宽度检查，简短记录仍可观察到的差异。
```

## 独立重绘结果

两版都通过 30 项关系检查。新版首轮在 Janus、CUT3R 和六面板双语图上的前景 SSIM 更高。中文系统图、密集说明图和染色质流程图首轮由旧版取得更高的前景 SSIM。新版 6 张均保持原图比例，主文字和流程可编辑。

| 外部原图 | 用途 | 关系检查 旧版 → 新版 | 前景 SSIM 旧版 → 新版 | 边缘 F1 旧版 → 新版 |
| --- | --- | --- | --- | --- |
| [Janus 双路径架构](https://github.com/plbbl/academic-diagram-skill/blob/501efb0208bf865897079fa05844c249f0736077/examples/figures/05-janus.png) | 开发 | 5/5 → 5/5 | 0.9937 → 0.9964 | 0.9998 → 1.0000 |
| [CUT3R 时序更新](https://github.com/plbbl/academic-diagram-skill/blob/501efb0208bf865897079fa05844c249f0736077/examples/figures/03-cut3r.png) | 开发 | 5/5 → 5/5 | 0.9940 → 0.9945 | 0.9999 → 0.9999 |
| [中文系统架构](https://github.com/jupiternaut/draw-research-system-figure/blob/3fa88b9e840b96474b3135ba0fe463ed510e238a/examples/prompt-community/figure.png) | 开发 | 5/5 → 5/5 | 0.8641 → 0.8555 | 0.9954 → 0.9941 |
| [密集框架图说明](https://github.com/c-narcissus/paper-framework-figure-studio-pro/blob/77557418b4ca8c24fa8961206bf9b8f7f6d030e1/3.2.15b_figure/architecture-v32.15b-en.png) | 开发 | 5/5 → 5/5 | 0.8274 → 0.7744 | 0.9907 → 0.9907 |
| [中英双语六面板图](https://github.com/Yuhang-Xiao/scientific-figure/blob/9b42f4083a7af5ef0e33422dd02789393f7e5b72/examples/lightweight/08_previews/preview_pptx.png) | 留出 | 5/5 → 5/5 | 0.9411 → 0.9691 | 0.9864 → 0.9944 |
| [染色质数据与 GNN 流程](https://github.com/JiahaoZhang-Public/reproduce-any-figure/blob/f983de4c3c9047d07d94e17fe76f4ddd0dc5fe89/examples/g3/reference/reference.png) | 留出 | 5/5 → 5/5 | 0.9863 → 0.9731 | 0.9998 → 0.9996 |

## 小字和标题的第二轮修订

在独立测试后，用同尺寸差异图定位两张开发图的偏差，并在首轮 SVG 上校准文字。中文架构图的前景 SSIM 从 0.8555 升到 0.8814。密集框架图从 0.7744 升到 0.8110，两行标题裁切的 RGB 平均绝对差从 23.63 降到 9.91。密集框架图的整图前景 SSIM 仍低于旧版，细字号和字形是可见差异。

每张每版各独立绘制一次。结果描述此组案例的关系保真、可编辑性与视觉接近程度。

## Skill 改动

用户明确要求复刻时，按参考图转录标签及公式，逐条核对箭头端点、方向和线型，并按原比例重建可编辑对象。对齐渲染后检查版面和细字，把差异修回源稿。发布版附带此次精修所用的差异对照工具，可查看整图与原图坐标内的局部差异。[可编辑重绘流程](../skills/paper-figure-craft/references/redraw.md) · [差异对照脚本](../skills/paper-figure-craft/scripts/compare_redraw.py)
