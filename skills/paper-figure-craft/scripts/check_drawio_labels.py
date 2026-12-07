#!/usr/bin/env python3
"""Estimate simple Draw.io label fit and printed font sizes. Open the export to confirm."""

import argparse
import base64
from functools import lru_cache
from html import unescape
import json
from pathlib import Path
import os
import re
from urllib.parse import unquote
from xml.etree import ElementTree
import zlib


FONT_FILES = {
    "arial": ("arial", "arialbd", "ariali", "arialbi", "LiberationSans"),
    "helvetica": ("arial", "arialbd", "ariali", "arialbi", "LiberationSans"),
    "times new roman": ("times", "timesbd", "timesi", "timesbi", "LiberationSerif"),
    "courier new": ("cour", "courbd", "couri", "courbi", "LiberationMono"),
    "comic sans ms": ("comic", "comicbd", "comici", "comicz", None),
    "calibri": ("calibri", "calibrib", "calibrii", "calibriz", None),
    "segoe ui": ("segoeui", "segoeuib", "segoeuii", "segoeuiz", None),
}
LIBERATION_STYLES = ("Regular", "Bold", "Italic", "BoldItalic")


def pages(path):
    document = ElementTree.parse(path).getroot()
    if document.tag == "mxGraphModel":
        yield "Page 1", document
    for index, diagram in enumerate(document.findall("./diagram"), start=1):
        graph = diagram.find("mxGraphModel")
        if graph is None:
            payload = (diagram.text or "").strip()
            if not payload:
                continue
            xml = payload if payload.startswith("<") else unquote(
                zlib.decompress(base64.b64decode(payload), -15).decode("ascii")
            )
            graph = ElementTree.fromstring(xml)
        yield diagram.get("name") or f"Page {index}", graph


def style_map(cell):
    return dict(item.split("=", 1) for item in cell.get("style", "").split(";") if "=" in item)


@lru_cache(maxsize=256)
def metric_font(family, style, size):
    try:
        from PIL import ImageFont
    except ImportError:
        return None
    filenames = FONT_FILES.get(family)
    if filenames is None:
        return None
    variant = style & 3
    names = [filenames[variant] + ".ttf"]
    if filenames[-1]:
        names.append(f"{filenames[-1]}-{LIBERATION_STYLES[variant]}.ttf")
    system_fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    for name in names:
        for candidate in (str(system_fonts / name), name):
            try:
                return ImageFont.truetype(candidate, size)
            except OSError:
                continue
    return None


def simple_lines(value):
    value = re.sub(r"<br\s*/?>", "\n", value, flags=re.I)
    value = unescape(value).replace("\u00a0", " ")
    if re.search(r"</?[a-z][^>]*>|\\[(\[]|\$\$", value, re.I):
        return None
    # The known metric fonts have dependable coverage for Latin and Greek.
    if any(ord(char) > 0x052f for char in value):
        return None
    return value.strip().splitlines()


def line_widths(lines, font, room, wrap):
    measured = []
    for line in lines:
        words = line.split()
        if not wrap or not words:
            measured.append(font.getlength(line) / 4)
            continue
        current = words[0]
        for word in words[1:]:
            combined = current + " " + word
            if font.getlength(combined) / 4 > room:
                measured.append(font.getlength(current) / 4)
                current = word
            else:
                current = combined
        measured.append(font.getlength(current) / 4)
    return measured


def positioned_boxes(cells):
    @lru_cache(maxsize=None)
    def box_for(identifier):
        cell = cells[identifier]
        geom = cell.find("./mxGeometry")
        if geom is None or cell.get("edge") == "1":
            return None
        x, y, width, height = (float(geom.get(key, "0")) for key in ("x", "y", "width", "height"))
        parent = cell.get("parent")
        outer = box_for(parent) if parent in cells else None
        if outer:
            origin_x, origin_y, parent_width, parent_height = outer
            if geom.get("relative") == "1":
                x, y = x * parent_width, y * parent_height
            x, y = x + origin_x, y + origin_y
        offset = geom.find("./mxPoint[@as='offset']")
        if geom.get("relative") == "1" and offset is not None:
            x += float(offset.get("x", "0"))
            y += float(offset.get("y", "0"))
        return x, y, width, height

    return {identifier: box for identifier in cells if (box := box_for(identifier))}


def inspect_graph(graph, width_mm, min_pt, known_canvas):
    cells = {}
    for cell in graph.findall("./root/mxCell"):
        cells[cell.get("id")] = cell
    for wrapper in list(graph.findall("./root/object")) + list(graph.findall("./root/UserObject")):
        cell = wrapper.find("./mxCell")
        if cell is not None:
            cell.set("value", wrapper.get("label") or cell.get("value", ""))
            cells[wrapper.get("id") or cell.get("id")] = cell
    boxes = positioned_boxes(cells)
    visible = [box for identifier, box in boxes.items() if cells[identifier].get("visible") != "0"]
    canvas = known_canvas or (max(x+w for x, _, w, _ in visible) - min(x for x, *_ in visible) if visible else 0)
    report = {"canvas_units": round(canvas, 2), "labels": 0, "fit_measured": 0, "fit_skipped": 0, "warnings": []}
    if canvas <= 0:
        return report
    for identifier, cell in cells.items():
        value = cell.get("value", "").strip()
        style = style_map(cell)
        if not value or cell.get("visible") == "0" or style.get("noLabel") == "1":
            continue
        report["labels"] += 1
        size = float(style.get("fontSize", "12"))
        point_size = 72 * width_mm * size / (25.4 * canvas)
        preview = re.sub(r"<[^>]+>", " ", unescape(value)).strip()[:100]
        entry = {"id": identifier, "text": preview}
        if point_size < min_pt:
            report["warnings"].append(dict(entry, issue="small type", estimate_pt=round(point_size, 2)))
        lines = simple_lines(value)
        if (not lines or identifier not in boxes or style.get("shape", "rectangle") not in ("rectangle", "label")
                or style.get("labelPosition", "center") != "center" or style.get("verticalLabelPosition", "middle") != "middle"
                or style.get("fontColor") == "none" or style.get("rotation", "0") != "0"
                or style.get("image") or "ellipse;" in cell.get("style", "")
                or size < 1 or size > 160):
            report["fit_skipped"] += 1
            continue
        font = metric_font(style.get("fontFamily", "Arial").lower(), int(style.get("fontStyle", "0")), round(size*4))
        if font is None:
            report["fit_skipped"] += 1
            continue
        _, _, width, height = boxes[identifier]
        spacing = float(style.get("spacing", "2"))
        room_x = width - 2 * spacing - float(style.get("spacingLeft", "0")) - float(style.get("spacingRight", "0"))
        room_y = height - 2 * spacing - float(style.get("spacingTop", "0")) - float(style.get("spacingBottom", "0"))
        if room_x <= 0 or room_y <= 0:
            report["fit_skipped"] += 1
            continue
        report["fit_measured"] += 1
        widths = line_widths(lines, font, room_x, style.get("whiteSpace") == "wrap")
        required_y = size * (1 + 1.2 * (len(widths) - 1))
        if max(widths) > room_x * 1.08:
            report["warnings"].append(dict(entry, issue="width", needed=round(max(widths), 1), room=round(room_x, 1)))
        if required_y > room_y * 1.12:
            report["warnings"].append(dict(entry, issue="height", needed=round(required_y, 1), room=round(room_y, 1)))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figure", type=Path)
    parser.add_argument("--width-mm", type=float, required=True)
    parser.add_argument("--min-pt", type=float, default=7.5)
    parser.add_argument("--canvas-width", type=float, help="Known export width in Draw.io source units")
    args = parser.parse_args()
    if args.width_mm <= 0 or args.min_pt <= 0 or (args.canvas_width is not None and args.canvas_width <= 0):
        parser.error("width and minimum point size must be positive")
    report = [dict(inspect_graph(graph, args.width_mm, args.min_pt, args.canvas_width), page=name)
              for name, graph in pages(args.figure)]
    if not report:
        parser.error("no Draw.io page could be read")
    print(json.dumps(report, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
