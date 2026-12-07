"""Build the GitHub Pages site from the public, attributed samples in docs/."""

import json
from pathlib import Path
from shutil import copyfile


ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
SITE = ROOT / "docs"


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


def main():
    check_catalog()
    for name in ("app.js", "static-catalog.js", "style.css", "favicon.ico"):
        copyfile(WEB / name, SITE / name)
    page = (WEB / "index.html").read_text(encoding="utf-8")
    page = page.replace('  <script src="./app.js" defer></script>',
                        '  <script src="./static-catalog.js" defer></script>\n  <script src="./app.js" defer></script>')
    page = page.replace("按论文浏览研究背景示意图、方法流程图和中文解读。",
                        "浏览有出处的论文背景图和方法流程图。收藏构图案例，导出自己的科研绘图 Skill 草稿。")
    page = page.replace("正在读取本地图集", "正在读取公开样例").replace("图片、图注和论文来源来自本地资料库", "公开样例正在加载")
    page = page.replace('id="local-label">本地画廊', 'id="local-label">公开样例')
    page = page.replace("<dt>篇论文</dt>", "<dt>组案例</dt>")
    (SITE / "index.html").write_text(page, encoding="utf-8")
    (SITE / ".nojekyll").touch()


if __name__ == "__main__":
    main()
