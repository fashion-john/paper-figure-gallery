# Paper Figure Craft · 科研绘图 Skill

**用 Codex 从论文稿件、方法描述或参考图绘制可编辑的科研配图。**

Paper Figure Craft 会读你的研究内容，找到一张图需要解释的科学关系，再把它变成研究动机图、方法框架图、局部机制图或评测流程图。它从顶会论文图中提炼构图方法，交付可编辑源稿和预览，并按投稿栏宽检查标签和连线。

An open-source Codex skill for designing research teasers and method diagrams, or rebuilding reference figures as editable drawings.

[安装 Skill · Install](#安装-skill--install) · [8 组原图与重绘 · Examples](#重绘案例--worked-examples) · [6 张外部图复测 · Benchmark](docs/skill-cross-validation.md) · [查看 Skill 源文件](skills/paper-figure-craft/SKILL.md)

| 论文原图 · ReBound Figure 1 | Paper Figure Craft · 可编辑重绘 |
| :---: | :---: |
| [![ReBound 原图，左右对照两种推理路径](docs/samples/2026.findings-emnlp.2402-fig-1.webp)](docs/samples/2026.findings-emnlp.2402-fig-1.webp) | [![Paper Figure Craft 重绘，角色、文字、箭头和路径可编辑](docs/showcase/rebound.png)](docs/showcase/rebound.svg) |

ReBound 图 1，EMNLP 2026。原图由 Jiahui Long、Lidan Shou、Huan Li 和 Ke Chen 创作，从论文 PDF 裁切并压缩为 WebP。[原论文](https://aclanthology.org/2026.findings-emnlp.2402/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [本次重绘提示词](docs/showcase/rebound-prompt.md) · [可编辑 SVG](docs/showcase/rebound.svg)

## 能帮你画什么 · What you can make

| 你提供的材料 | Skill 如何组织图面 |
| --- | --- |
| 摘要、失败例子或研究场景 | **研究动机图与 Teaser**。让读者看到输入、现有方法在哪里失效，以及差异由什么造成。 |
| 方法段、公式或模块草图 | **方法框架图与机制图**。画清输入到输出的路径，把论文贡献放在真正发生变化的步骤，并展开关键模块或反馈回路。 |
| 数据构造、实验流程或评价规则 | **评测流程图**。把样本构造、判断依据和可核验结果串起来。 |
| 论文原图、截屏或旧图稿 | **可编辑重绘**。重建面板、文字、节点和箭头，保留读图顺序和图中表达的关系。 |

- **背景图与框架图可以成对设计。** 两张图沿用同一个例子。读者看完失败在哪里，接着就能在方法图里找到对应的解决步骤。
- **源稿能接着改。** 可交付 SVG 或 Draw.io 文件以及 PNG 或 PDF 预览。标签、节点、箭头和面板可以单独调整。
- **缩到投稿栏宽再检查。** 在实际单栏或通栏尺寸查看文字、连线和留白。Draw.io 标签检查脚本可定位多行文字和边界裁切的风险。[绘图与验收说明](skills/paper-figure-craft/references/layout-pass.md)

## 安装 Skill · Install

在 Codex 中用 `$skill-installer` 安装仓库里的 Skill。

```text
$skill-installer https://github.com/fashion-john/paper-figure-gallery/tree/main/skills/paper-figure-craft
```

也可以把 `skills/paper-figure-craft/` 复制到项目的 `.agents/skills/`。重新启动 Codex 后，附上摘要、方法段或参考图，再调用 `$paper-figure-craft`。

```text
用 $paper-figure-craft 基于下面的稿件，画一张研究动机图和一张方法框架图。
两张图沿用同一个样例。背景图标出失败发生在哪里，框架图标出我们的具体改进。
交付可编辑 SVG 或 Draw.io 源稿和 PNG 预览，并按 174 mm 通栏宽度检查。
```

Skill 可以独立使用，自带可检索的构图范例、同篇论文图对和两张原创可编辑例图。可在仓库根目录试一次成对范例检索。[范例来源与使用方法](skills/paper-figure-craft/references/evidence.md)

```sh
python skills/paper-figure-craft/scripts/find_references.py --query "会话 树 检索" --pairs
```

## 重绘案例 · Worked examples

这 8 组案例覆盖同输入对照、对话时间线、多轮检索、局部机制和双路径框架。每组给出论文原图、重绘预览、可编辑 SVG、实际使用的提示词，以及重绘时处理的细节。[在线并排查看 · Before and after](https://fashion-john.github.io/paper-figure-gallery/showcase/)

<!-- showcase:start -->

### ReBound · Reasoning with distractors

**把干扰信息带进推理，会算错在哪里？**　EMNLP 2026 · 图 1 · 研究背景

| 论文原图 · Original | Skill 重绘 · Editable redraw |
| :---: | :---: |
| [![论文原图](docs/samples/2026.findings-emnlp.2402-fig-1.webp)](docs/samples/2026.findings-emnlp.2402-fig-1.webp) | [![Skill 重绘](docs/showcase/rebound.png)](docs/showcase/rebound.png) |

重绘保留同一道题、信号与干扰的颜色、两条解题路径和各自的计算结果。人物和机器人用可编辑矢量重画，精简了部分题面文字。

[原论文 · Paper](https://aclanthology.org/2026.findings-emnlp.2402/) · [可编辑 SVG](docs/showcase/rebound.svg) · [在线对照 · Compare](https://fashion-john.github.io/paper-figure-gallery/showcase/#rebound)

<sub>Jiahui Long, Lidan Shou, Huan Li, Ke Chen. © 2026 Association for Computational Linguistics. 图 1，从论文 PDF 裁切并压缩为 WebP。 <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></sub>

<details>
<summary>本次重绘提示词 · Prompt used</summary>

```text
Use $paper-figure-craft to redraw the attached ReBound Figure 1 as an editable SVG. The reference is also available at https://fashion-john.github.io/paper-figure-gallery/samples/2026.findings-emnlp.2402-fig-1.webp.

Match its wide canvas, the single shared question at the top, and the asymmetric side-by-side comparison. Keep green for relevant facts and red for distractors. Preserve the values 320 cubic feet, 2 cubic feet per bag, $12 per bag, 40 pounds, and a 320-pound cart. On the left, show the CoT-style path that uses the cart capacity and arrives at $96. On the right, show the Boundary-First path listing relevant facts separately, calculating 160 bags and $1920. Keep the illustrated person, the two robot roles, and the verdict marks as editable vector shapes. Keep the question, calculations, and highlighting editable. Use the reference aspect ratio and review the SVG at 174 mm wide.
```

</details>

### ARR · Multi-perspective reasoning

**检索与核验怎样在多轮中配合？**　ACL 2026 · 图 3 · 方法框架

| 论文原图 · Original | Skill 重绘 · Editable redraw |
| :---: | :---: |
| [![论文原图](docs/samples/2026.findings-acl.1868-fig-3.webp)](docs/samples/2026.findings-acl.1868-fig-3.webp) | [![Skill 重绘](docs/showcase/arr-method.png)](docs/showcase/arr-method.png) |

重绘保留查询、第一次检索核验、虚线包住的多轮交互和最后作答。角色图标重新绘制，部分对话措辞缩短。

[原论文 · Paper](https://aclanthology.org/2026.findings-acl.1868/) · [可编辑 SVG](docs/showcase/arr-method.svg) · [在线对照 · Compare](https://fashion-john.github.io/paper-figure-gallery/showcase/#arr-method)

<sub>Can Xu, Lingyong Yan, Jiayi Wu, Haosen Wang, Shuaiqiang Wang, Yuchen Li, Jizhou Huang, Dawei Yin, Xiang Li. © 2026 Association for Computational Linguistics. 图 3，从论文 PDF 裁切并压缩为 WebP。 <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></sub>

<details>
<summary>本次重绘提示词 · Prompt used</summary>

```text
Use $paper-figure-craft to redraw the attached ARR Figure 3 as an editable SVG. The reference is also available at https://fashion-john.github.io/paper-figure-gallery/samples/2026.findings-acl.1868-fig-3.webp.

Keep the portrait-leaning panel, pink input query, reasoners in blue blocks, search and document icons on the right, and verifier replies in pale yellow. Frame the middle multi-turn interaction with the same dashed perimeter. Draw the search, verification, retry, and final-answer connectors so the flow can be traced from top to bottom. Preserve the action tags and short illustrative dialogue, including Selected_Doc and Final_Answer. Rebuild the role icons as editable vector shapes and keep the status labels as text. Preserve the original figure's role locations and the green final-answer strip. Review at 174 mm wide.
```

</details>

### ARR · Certainty through search

**多轮检索中，模型如何从困惑走向确定？**　ACL 2026 · 图 1 · 研究背景

| 论文原图 · Original | Skill 重绘 · Editable redraw |
| :---: | :---: |
| [![论文原图](docs/samples/2026.findings-acl.1868-fig-1.webp)](docs/samples/2026.findings-acl.1868-fig-1.webp) | [![Skill 重绘](docs/showcase/arr-motivation.png)](docs/showcase/arr-motivation.png) |

重绘保留起伏的概念曲线、三种确定性状态和核验节点。机器人与文档图标重新绘制，曲线依然只表达过程示意。

[原论文 · Paper](https://aclanthology.org/2026.findings-acl.1868/) · [可编辑 SVG](docs/showcase/arr-motivation.svg) · [在线对照 · Compare](https://fashion-john.github.io/paper-figure-gallery/showcase/#arr-motivation)

<sub>Can Xu, Lingyong Yan, Jiayi Wu, Haosen Wang, Shuaiqiang Wang, Yuchen Li, Jizhou Huang, Dawei Yin, Xiang Li. © 2026 Association for Computational Linguistics. 图 1，从论文 PDF 裁切并压缩为 WebP。 <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></sub>

<details>
<summary>本次重绘提示词 · Prompt used</summary>

```text
Use $paper-figure-craft to redraw the attached ARR Figure 1 as an editable SVG. The reference is also available at https://fashion-john.github.io/paper-figure-gallery/samples/2026.findings-acl.1868-fig-1.webp.

Match the illustrated certainty curve, including the dips between search rounds. Keep the three labeled states Confused (High), Ambiguous (Medium), and Crystallized (Low). Place the reasoner variants above successive parts of the curve and the verification activities below it. Retain the Evidence and Verify & Extract callouts and their arrows. Draw the robots, document, and cloud with individual vector shapes. The curve is a conceptual sketch, so keep the verbal levels and avoid numerical scales or measured points. Keep the same canvas ratio and review at 85 mm wide.
```

</details>

### IMPLEXCONV · Parallel conversation histories

**旧对话里的哪条线索会改变答案？**　EMNLP 2025 · 图 1 · 研究背景

| 论文原图 · Original | Skill 重绘 · Editable redraw |
| :---: | :---: |
| [![论文原图](docs/samples/2025.emnlp-main.580-fig-1.webp)](docs/samples/2025.emnlp-main.580-fig-1.webp) | [![Skill 重绘](docs/showcase/tacitree-motivation.png)](docs/showcase/tacitree-motivation.png) |

重绘保留两列时间线、红蓝对话、绿色回答和橙色关键词。小头像使用矢量形状重建，部分句子换行重新安排。

[原论文 · Paper](https://aclanthology.org/2025.emnlp-main.580/) · [可编辑 SVG](docs/showcase/tacitree-motivation.svg) · [在线对照 · Compare](https://fashion-john.github.io/paper-figure-gallery/showcase/#tacitree-motivation)

<sub>Xintong Li, Jalend Bantupalli, Ria Dharmani, Yuwei Zhang, Jingbo Shang. © 2025 Association for Computational Linguistics. 图 1，从论文 PDF 裁切并压缩为 WebP。 <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></sub>

<details>
<summary>本次重绘提示词 · Prompt used</summary>

```text
Use $paper-figure-craft to redraw the attached IMPLEXCONV Figure 1 as an editable SVG. The reference is also available at https://fashion-john.github.io/paper-figure-gallery/samples/2025.emnlp-main.580-fig-1.webp.

Place the two conversation histories side by side on the original canvas ratio, with a single divider down the center. Keep the dated message order, the red messages containing implicit clues, the blue context messages, and the green assistant reply in each column. Highlight the same words about sports injury and the blog as in the reference. Recreate the person icons with a few editable shapes and use text spans for the word highlights. Keep each date attached to its message and give multi-line replies enough room. Preserve the different reply lengths and review the strings and alignments at 174 mm wide.
```

</details>

### TACITREE · Conversations, facts and personas

**跨会话的线索怎样组织成树？**　EMNLP 2025 · 图 3 · 方法框架

| 论文原图 · Original | Skill 重绘 · Editable redraw |
| :---: | :---: |
| [![论文原图](docs/samples/2025.emnlp-main.580-fig-3.webp)](docs/samples/2025.emnlp-main.580-fig-3.webp) | [![Skill 重绘](docs/showcase/tacitree-method.png)](docs/showcase/tacitree-method.png) |

重绘保留原始对话、事实聚类、人物画像三个层次，以及对应的卡片和连接。会话头像重新绘制，少数长句做了压缩。

[原论文 · Paper](https://aclanthology.org/2025.emnlp-main.580/) · [可编辑 SVG](docs/showcase/tacitree-method.svg) · [在线对照 · Compare](https://fashion-john.github.io/paper-figure-gallery/showcase/#tacitree-method)

<sub>Xintong Li, Jalend Bantupalli, Ria Dharmani, Yuwei Zhang, Jingbo Shang. © 2025 Association for Computational Linguistics. 图 3，从论文 PDF 裁切并压缩为 WebP。 <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></sub>

<details>
<summary>本次重绘提示词 · Prompt used</summary>

```text
Use $paper-figure-craft to redraw the attached TACITREE Figure 3 as an editable SVG. The reference is also available at https://fashion-john.github.io/paper-figure-gallery/samples/2025.emnlp-main.580-fig-3.webp.

Use the wide figure's three horizontal bands in the same order: Persona Hierarchy at the top, Fact Clustering in the middle, and Raw Conversation at the bottom. Keep both dotted dividers, the Music, Health, Sport, and Technology branches, the dated fact cards and the visible links between them. Reconstruct the three conversation snapshots with editable dates, speech balloons, and vector role icons. Preserve the color mapping across facts and the tree. The lower cards and the LLM Retrieval label should remain recognizable at 174 mm wide. Keep text and connectors separately editable.
```

</details>

### HyperCL · Linked pipelines and graph detail

**把主路径和局部对比学习放在同一张图**　ACL 2024 · 图 3 · 方法框架

| 论文原图 · Original | Skill 重绘 · Editable redraw |
| :---: | :---: |
| [![论文原图](docs/samples/2024.findings-acl.171-fig-3.webp)](docs/samples/2024.findings-acl.171-fig-3.webp) | [![Skill 重绘](docs/showcase/hypercl.png)](docs/showcase/hypercl.png) |

重绘保留上下两条路径、虚线反馈、实例视图与本体视图。图节点、拉近与推远的连线和图例都能单独编辑。

[原论文 · Paper](https://aclanthology.org/2024.findings-acl.171/) · [可编辑 SVG](docs/showcase/hypercl.svg) · [在线对照 · Compare](https://fashion-john.github.io/paper-figure-gallery/showcase/#hypercl)

<sub>Yuhuan Lu, Weijian Yu, Xin Jing, Dingqi Yang. © 2024 Association for Computational Linguistics. 图 3，从论文 PDF 裁切并压缩为 WebP。 <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></sub>

<details>
<summary>本次重绘提示词 · Prompt used</summary>

```text
Use $paper-figure-craft to redraw the attached HyperCL Figure 3 as an editable SVG. The reference is also available at https://fashion-john.github.io/paper-figure-gallery/samples/2024.findings-acl.171-fig-3.webp.

Match the two horizontal pipelines. Put the encoder, updated embeddings, node-to-sequence step, decoder, and link prediction in the grey upper band. Keep the relation-aware GATs and concept-aware contrastive loss grouped in the yellow lower band. Preserve the dashed connections from the encoder to the lower entity embeddings and from the contrastive output back to Nodes to Sequences. In the inset, reconstruct both node-link graphs and distinguish the matching and nonmatching pairs with blue and red arrows. Keep the mathematical symbols, arrows, and inset nodes editable, and review the two pipelines at 174 mm wide.
```

</details>

### Lost in Multilinguality · Layer-by-layer explanation

**模型在哪一层把 Ottawa 答成了 Toronto？**　ACL 2025 · 图 1 · 研究背景

| 论文原图 · Original | Skill 重绘 · Editable redraw |
| :---: | :---: |
| [![论文原图](docs/samples/2025.acl-long.253-fig-1.webp)](docs/samples/2025.acl-long.253-fig-1.webp) | [![Skill 重绘](docs/showcase/language-transition.png)](docs/showcase/language-transition.png) |

重绘保留层号、三段处理区、蓝紫两条输出及中文问题。节点、推断路径和图例使用独立矢量对象。

[原论文 · Paper](https://aclanthology.org/2025.acl-long.253/) · [可编辑 SVG](docs/showcase/language-transition.svg) · [在线对照 · Compare](https://fashion-john.github.io/paper-figure-gallery/showcase/#language-transition)

<sub>Mingyang Wang, Heike Adel, Lukas Lange, Yihong Liu, Ercong Nie, Jannik Strötgen, Hinrich Schütze. © 2025 Association for Computational Linguistics. 图 1，从论文 PDF 裁切并压缩为 WebP。 <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></sub>

<details>
<summary>本次重绘提示词 · Prompt used</summary>

```text
Use $paper-figure-craft to redraw the attached Lost in Multilinguality Figure 1 as an editable SVG. The reference is also available at https://fashion-john.github.io/paper-figure-gallery/samples/2025.acl-long.253-fig-1.webp.

Keep the vertical stack of layer representations, with the three translucent brackets for relation processing, object extraction, and language transition. Preserve the layer-number anchors and distinguish embeddings, layer representations, and unembeddings with their own shapes. Route the purple intermediate path to Ottawa and the blue final path to Toronto. Keep the Chinese input and the correct/incorrect results in the same positions. Keep the diagram conceptual, all labels and shapes editable, and review the text, arrows and legend at 85 mm wide.
```

</details>

### DSR-SQL · A missing table, two query paths

**少一张表，SQL 为什么会走错？**　EMNLP 2026 · 图 7 · 研究背景

| 论文原图 · Original | Skill 重绘 · Editable redraw |
| :---: | :---: |
| [![论文原图](docs/samples/2026.emnlp-main.1688-fig-7.webp)](docs/samples/2026.emnlp-main.1688-fig-7.webp) | [![Skill 重绘](docs/showcase/dsr-sql.png)](docs/showcase/dsr-sql.png) |

重绘保留同一个自然语言问题、两列 Schema 和 SQL 片段。红绿高亮直接落在缺失的表与各自的日期处理上。

[原论文 · Paper](https://aclanthology.org/2026.emnlp-main.1688/) · [可编辑 SVG](docs/showcase/dsr-sql.svg) · [在线对照 · Compare](https://fashion-john.github.io/paper-figure-gallery/showcase/#dsr-sql)

<sub>Hu Lu, Fanghao Li, Dongqi Han, Yao Zhang. © 2026 Association for Computational Linguistics. 图 7，从论文 PDF 裁切并压缩为 WebP。 <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></sub>

<details>
<summary>本次重绘提示词 · Prompt used</summary>

```text
Use $paper-figure-craft to redraw the attached DSR-SQL Figure 7 as an editable SVG. The reference is also available at https://fashion-john.github.io/paper-figure-gallery/samples/2026.emnlp-main.1688-fig-7.webp.

Keep the shared natural-language question about gas station transactions in June 2013 above two equal-width columns. Match the two vertically aligned steps within each column. In the red column, show that the pruned schema misses yearmonth and that the resulting SQL uses the substring workaround shown in the source. In the green column, keep yearmonth and show the corresponding relational query fragment. Preserve the example's ellipses and line breaks where they affect comprehension. Use editable monospaced text for schema and SQL, retain the red/green semantic highlights, and check both columns at 174 mm wide.
```

</details>

<!-- showcase:end -->

## 配套构图素材库 · Reference gallery

画图前可以到论文图集找构图参考。公开图集包含 AAAI、ACL、EMNLP、ICLR、ICML 和 NeurIPS 的 **32,107 张**研究背景图与方法框架图。可以按图号或用途筛选、并排看同一篇论文的图，并查看中文解读和原文出处。[打开在线论文图集](https://paper-figure-gallery.fashion-john.workers.dev/)

<details>
<summary>图集的本地预览与部署</summary>

GitHub Pages 从 `main` 的 `/docs` 发布静态站。可用 Python 3.11 或更新版本预览。

```sh
python tools/build_demo.py
python -m http.server --bind 127.0.0.1 --directory docs 8000
```

浏览 [本地静态预览](http://127.0.0.1:8000/)。`web/` 是共享页面和脚本。`docs/catalog.json` 和 `docs/samples/` 提供公开案例，构建脚本校对其来源字段和文件清单。

`gallery.py` 与 `build_index.py` 为本地 Python/SQLite 画廊源码。已有兼容的本地图集时，把数据放在 `data/`，安装 `requirements.txt` 后运行 `python gallery.py`。本地 API 和静态版共用画廊的浏览、并排阅读、收藏和 Skill 导出界面。

</details>

## 许可与署名

画廊代码与原创 Skill 文档采用 [MIT](LICENSE)。示例图采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。论文示例取自出版 PDF，保留作者、原图图号和原文链接，并注明裁切和压缩。每张图的署名与许可见网页详情、同名备注及 [公开样例目录](docs/catalog.json)。[ACL Anthology 版权说明](https://aclanthology.org/faq/copyright/)
