# 范例来源

构图指引来自按原文图号和 PDF 页码核看的论文插图。筛选优先保留能解释研究动机、问题情境、方法架构或操作流程的图。范例卡记录标题、图号、会议、原文链接与可迁移的构图经验。

- [范例库](examples.json) 支持按模式、用途或同论文的图对查找。用 [风格索引](illustrated-index.json) 按可见结构筛选。
- 通过原文链接可以查看作者的图和图注。跟随构图规则画新图时，使用自己研究中的例子、术语、证据与图例。
- [原创背景图](../assets/object-permanence.svg) 用相同机位对照两种对象状态。[原创流程图](../assets/document-qa-method.svg) 示范训练前的文档索引与在线核验回路。两个文件都能在支持 SVG 的工具中进一步编辑。
- 有兼容的本地画廊 SQLite 索引时，可给检索脚本传 `--gallery`，用自己的图集补充公开范例。

从 Skill 目录运行 [范例检索](../scripts/find_references.py)。把任务域与构图需求一起传给 `--query`。例如 `python scripts/find_references.py --role method --pattern inset --query "视频 递归 局部机制"`。叙事配对用 `--pairs`，插画式范例可用 `--illustrated --role background`。给 `--gallery /path/to/gallery.sqlite3` 可返回本地图片路径和原文位置。
