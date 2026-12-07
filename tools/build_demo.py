"""Build the GitHub Pages site from the public, attributed samples in docs/."""

import json
import re
from html import escape
from pathlib import Path
from shutil import copyfile
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
SITE = ROOT / "docs"
SHOWCASE = SITE / "showcase"
PUBLIC_URL = "https://fashion-john.github.io/paper-figure-gallery/"
REPOSITORY = "https://github.com/fashion-john/paper-figure-gallery"


def check_catalog():
    catalog = json.loads((SITE / "catalog.json").read_text(encoding="utf-8"))
    keys, declared_assets = set(), set()
    for item in catalog["figures"]:
        if item["key"] in keys or item["category"] not in ("研究背景", "方法框架"):
            raise ValueError(f"Invalid public figure {item['key']}")
        keys.add(item["key"])
        if not all(item.get(field) for field in ("credit", "license_name", "license_url")):
            raise ValueError(f"Missing attribution for {item['key']}")
        for field, suffixes in (("image_path", {".webp", ".svg"}), ("note_path", {".md"})):
            relative = Path(item[field])
            if len(relative.parts) != 2 or relative.parts[0] != "samples" or relative.suffix not in suffixes:
                raise ValueError(f"Invalid public asset path {relative}")
            path = SITE / relative
            if not path.is_file() or path.resolve().parent != SITE / "samples":
                raise ValueError(f"Missing public asset {path}")
            declared_assets.add(path)
    actual = set((SITE / "samples").iterdir())
    if not keys or actual != declared_assets:
        raise ValueError("The public site must contain exactly the declared samples")
    return catalog


def load_cases(catalog):
    public_figures = {item["key"]: item for item in catalog["figures"]}
    case_slugs, figure_keys = set(), set()
    cases = json.loads((SHOWCASE / "cases.json").read_text(encoding="utf-8"))
    for case in cases:
        slug, key = case["slug"], case["key"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in case_slugs or key in figure_keys:
            raise ValueError(f"Invalid or repeated showcase case {slug}")
        case_slugs.add(slug)
        figure_keys.add(key)
        case["figure"] = public_figures[key]
        original = Path(case["figure"]["image_path"]).as_posix()
        if case["figure"]["license_name"] != "CC BY 4.0":
            raise ValueError(f"Unexpected source license in showcase case {slug}")
        case["original"] = original
        case["prompt"] = (SHOWCASE / f"{slug}-prompt.md").read_text(encoding="utf-8").strip()
        if "$paper-figure-craft" not in case["prompt"] or PUBLIC_URL + original not in case["prompt"]:
            raise ValueError(f"Prompt is missing the skill or its original image in case {slug}")
        redraw = ElementTree.parse(SHOWCASE / f"{slug}.svg").getroot()
        if not redraw.findall(".//{http://www.w3.org/2000/svg}text"):
            raise ValueError(f"Missing editable text in case {slug}")
        if not (SHOWCASE / f"{slug}.png").is_file():
            raise ValueError(f"Missing rendered preview in case {slug}")
        case["redraw_width"] = int(redraw.attrib["width"])
        case["redraw_height"] = int(redraw.attrib["height"])
    return cases


def showcase_card(case):
    fig = case["figure"]
    slug = case["slug"]
    title = escape(case["title"])
    english = escape(case["english"])
    src = "../" + escape(case["original"])
    pdf = f'{escape(fig["pdf_url"])}#page={fig["page"]}'
    return f"""    <article class="showcase-case" id="{slug}" aria-labelledby="{slug}-title">
      <header class="showcase-case-head">
        <p class="showcase-context">{escape(fig["venue"])} {fig["year"]} · 原图 {fig["number"]} · {escape(fig["category"])}</p>
        <h2 id="{slug}-title">{title}</h2>
        <p class="showcase-english" lang="en">{english}</p>
      </header>
      <div class="showcase-comparison">
        <figure>
          <figcaption>论文原图 <span lang="en">Original</span></figcaption>
          <a href="{src}" aria-label="打开论文原图大图"><img src="{src}" width="{fig["width"]}" height="{fig["height"]}" loading="lazy" decoding="async" alt="{english} — original"></a>
        </figure>
        <figure>
          <figcaption>Skill 重绘 <span lang="en">Editable redraw</span></figcaption>
          <a href="./{slug}.png" aria-label="打开 Skill 重绘大图"><img src="./{slug}.png" width="{case["redraw_width"]}" height="{case["redraw_height"]}" loading="lazy" decoding="async" alt="{english} — redraw"></a>
        </figure>
      </div>
      <p class="showcase-note">{escape(case["note"])}</p>
      <div class="showcase-actions">
        <button type="button" class="primary-button" data-copy="{slug}-prompt" hidden>复制提示词</button>
        <a href="./{slug}.svg" download>下载可编辑 SVG</a>
        <a href="{pdf}">查看原文版面</a>
        <a href="#{slug}" aria-label="链接到这组对照">案例链接</a>
      </div>
      <details class="showcase-prompt">
        <summary>查看本次完整提示词 <span lang="en">Prompt</span></summary>
        <pre id="{slug}-prompt" lang="en">{escape(case["prompt"])}</pre>
        <a href="./{slug}-prompt.md">提示词 Markdown</a>
      </details>
      <p class="showcase-credit">{escape(fig["credit"])} 重绘稿保留源图出处。
        <a href="{escape(fig["paper_url"])}">{escape(fig["title"])}</a> · <a href="{escape(fig["license_url"])}">CC BY 4.0</a>
      </p>
    </article>"""


def write_showcase(cases):
    links = "\n".join(f'      <a href="#{case["slug"]}">{escape(case["label"])}</a>' for case in cases)
    cards = "\n".join(showcase_card(case) for case in cases)
    title = "论文原图与 Skill 重绘 · Paper Figure Gallery"
    description = f"{len(cases)} 组顶会论文原图与可编辑重绘，附本次提示词和 SVG 源文件。"
    (SHOWCASE / "index.html").write_text(f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="{PUBLIC_URL}showcase/social-preview.png">
  <meta property="og:url" content="{PUBLIC_URL}showcase/">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="../favicon.ico">
  <link rel="stylesheet" href="../style.css">
  <link rel="stylesheet" href="./style.css">
  <script src="./copy-prompt.js" defer></script>
</head>
<body class="showcase">
  <header class="topbar">
    <div class="shell topbar-inner">
      <a class="brand" href="../"><span class="brand-mark" aria-hidden="true"><i></i><i></i><i></i></span>论文图集</a>
      <nav aria-label="主导航">
        <a class="nav-button" href="../">图集</a>
        <a class="nav-button current" href="./" aria-current="page">重绘案例</a>
      </nav>
      <a class="source-link" href="{REPOSITORY}#安装-skill--install">安装 Skill</a>
    </div>
  </header>
  <main class="shell">
    <header class="showcase-hero">
      <h1>论文原图与 Skill 重绘</h1>
      <p>{description} 点击任一图片查看大图。</p>
    </header>
    <nav class="showcase-jumps" aria-label="跳到案例">
{links}
    </nav>
    <div id="copy-status" class="showcase-status" role="status"></div>
{cards}
  </main>
  <footer class="shell footer">
    <a href="../">浏览论文图集</a>
    <a href="{REPOSITORY}">GitHub 源码</a>
  </footer>
</body>
</html>
""", encoding="utf-8")


def write_readme_cases(cases):
    readme = ROOT / "README.md"
    start, end = "<!-- showcase:start -->", "<!-- showcase:end -->"
    before, marker, tail = readme.read_text(encoding="utf-8").partition(start)
    _, closing, after = tail.partition(end)
    if not marker or not closing:
        raise ValueError("The README is missing its showcase markers")
    cards = []
    for case in cases:
        fig, slug = case["figure"], case["slug"]
        cards.append(f"""### {case["english"]}

**{case["title"]}**　{fig["venue"]} {fig["year"]} · 图 {fig["number"]} · {fig["category"]}

| 论文原图 · Original | Skill 重绘 · Editable redraw |
| :---: | :---: |
| [![论文原图](docs/{case["original"]})](docs/{case["original"]}) | [![Skill 重绘](docs/showcase/{slug}.png)](docs/showcase/{slug}.png) |

{case["note"]}

[原论文 · Paper]({fig["paper_url"]}) · [可编辑 SVG](docs/showcase/{slug}.svg) · [在线对照 · Compare]({PUBLIC_URL}showcase/#{slug})

<sub>{escape(fig["credit"])} <a href="{fig["license_url"]}">CC BY 4.0</a></sub>

<details>
<summary>本次重绘提示词 · Prompt used</summary>

```text
{case["prompt"]}
```

</details>""")
    readme.write_text(before + start + "\n\n" + "\n\n".join(cards) + "\n\n" + end + after, encoding="utf-8")


def main():
    cases = load_cases(check_catalog())
    for name in ("app.js", "static-catalog.js", "style.css", "favicon.ico"):
        copyfile(WEB / name, SITE / name)
    page = (WEB / "index.html").read_text(encoding="utf-8")
    page = page.replace('  <script src="./app.js" defer></script>',
                        '  <script src="./static-catalog.js" defer></script>\n  <script src="./app.js" defer></script>')
    page = page.replace("按论文浏览研究背景示意图、方法流程图和中文解读。",
                        "浏览有出处的论文背景图和方法流程图。收藏构图案例，导出自己的科研绘图 Skill 草稿。")
    page = page.replace('      </nav>', '        <a class="nav-button" href="./showcase/">重绘案例</a>\n      </nav>', 1)
    page = page.replace("正在读取本地图集", "正在读取公开样例").replace("图片、图注和论文来源来自本地资料库", "公开样例正在加载")
    page = page.replace('id="local-label">本地画廊', 'id="local-label">公开样例')
    page = page.replace("<dt>篇论文</dt>", "<dt>组案例</dt>")
    (SITE / "index.html").write_text(page, encoding="utf-8")
    (SITE / ".nojekyll").touch()
    write_showcase(cases)
    write_readme_cases(cases)


if __name__ == "__main__":
    main()
