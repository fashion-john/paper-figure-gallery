# Paper Figure Gallery · 顶会论文图集

Find ways to draw a research motivation or explain a method. Browse paired figures from the same paper, inspect the composition, and use the included Codex skill to draw your own editable figure.

[在线图集](https://fashion-john.github.io/paper-figure-gallery/) · [Codex Skill](skills/paper-figure-craft/SKILL.md)

| 研究背景 · Motivation | 方法流程 · Method |
| :---: | :---: |
| ![遮挡后如何识别原来的推车](skills/paper-figure-craft/assets/object-permanence.svg) | ![文档问答的检索和证据核验流程](skills/paper-figure-craft/assets/document-qa-method.svg) |

## 画廊

按论文浏览背景图和框架图。样例保留原文图号，同篇论文的图 1 和图 3 可以并排看。每张图有中文解读、构图笔记、来源和许可。通过收藏和个人笔记可以导出一份 `SKILL.md` 草稿。

公开版包含精选论文图和两张原创示例。完整的论文配图、索引和备注保存在项目作者的本地资料库。

## 安装 Skill

在 Codex 中进入项目，调用 `$skill-installer`，输入仓库中的 Skill 文件夹地址。

```text
$skill-installer https://github.com/fashion-john/paper-figure-gallery/tree/main/skills/paper-figure-craft
```

也可以把整个 `skills/paper-figure-craft/` 复制到项目的 `.agents/skills/`。启动或刷新 Codex 后，输入 `$paper-figure-craft`，附上摘要或方法段，并说明图的用途和发表栏宽。

> 把这个失败案例画成研究背景图。让两种方法共享同一个输入，并把造成差异的证据标出来。交付可编辑图稿。

Skill 自带可检索的参考卡和原创例图，可独立使用。可以在仓库根目录试跑一次检索。

```sh
python skills/paper-figure-craft/scripts/find_references.py --query "会话 树 检索" --pairs
```

## 本地预览与部署

GitHub Pages 从 `main` 的 `/docs` 发布静态站。可用 Python 3.11 或更新版本预览。

```sh
python tools/build_demo.py
python -m http.server --bind 127.0.0.1 --directory docs 8000
```

浏览 [本地静态预览](http://127.0.0.1:8000/)。`web/` 是共享页面和脚本。`docs/catalog.json` 和 `docs/samples/` 提供公开案例，构建脚本校对其来源字段和文件清单。

`gallery.py` 与 `build_index.py` 为本地 Python/SQLite 画廊源码。已有兼容的本地图集时，把数据放在 `data/`，安装 `requirements.txt` 后运行 `python gallery.py`。本地 API 和静态版共用画廊的浏览、并排阅读、收藏和 Skill 导出界面。

## 许可与署名

画廊代码与原创 Skill 文档采用 [MIT](LICENSE)。示例图采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。论文示例取自出版 PDF，保留作者、原图图号和原文链接，并注明裁切和压缩。每张图的署名与许可见网页详情、同名备注及 [公开样例目录](docs/catalog.json)。[ACL Anthology 版权说明](https://aclanthology.org/faq/copyright/)
