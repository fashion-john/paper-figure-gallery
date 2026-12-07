"""Identify gallery rows when a paper numbers figures by section or restarts in an appendix."""

import re


def explicit_figure_label(figure):
    label = figure.get("figure_label", "")
    if label:
        number = figure["figure_number"]
        appendix_label = f"{number}@{figure.get('page', '')}"
        is_appendix = isinstance(figure.get("page"), int) and figure["page"] > 0 and label == appendix_label
        if not is_appendix and not re.fullmatch(rf"{number}(?:\.\d+)+", label):
            raise ValueError(f"Invalid figure label {label!r}")
    return label


def figure_key(figure):
    label = explicit_figure_label(figure) or figure["figure_number"]
    return f"{figure['paper_id']}:{label}"


def figure_stem(figure):
    label = explicit_figure_label(figure) or f"{figure['figure_number']:02d}"
    return f"figure_{label}"
