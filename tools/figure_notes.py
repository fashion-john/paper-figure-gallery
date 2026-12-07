"""Normalize legacy automatic labels shared by the gallery and note downloads."""

import re


NOTE_LABEL = re.compile(r"^\s*(方法框架|研究背景|实验结果|数据与评测流程|其他)\s*[：:]\s*")


def without_conflicting_label(summary, category):
    label = NOTE_LABEL.match(summary)
    if label and label[1] != category and summary[label.end():].strip():
        return summary[label.end():]
    return summary


def normalize_note(markdown, category):
    preceding, heading, remainder = markdown.partition("\n**类别**")
    _, blank_line, summary = remainder.partition("\n\n")
    if not blank_line:
        return markdown
    return preceding + heading + " " + category + blank_line + without_conflicting_label(summary, category)
