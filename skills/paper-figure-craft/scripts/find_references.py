"""Search the distilled reference cards or an optional local gallery index."""

import argparse
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "references" / "examples.json"
ILLUSTRATED = CATALOG.with_name("illustrated-index.json")
ROLE_LABELS = {
    "background": "研究背景",
    "method": "方法框架",
    "data-eval": "数据与评测流程",
}
ROLE_KEYS = {label: role for role, label in ROLE_LABELS.items()}
PATTERN_HINTS = {
    "comparison": ("same input", "comparison", "motivation", "对照", "动机"),
    "evidence": ("failure case", "evidence", "ambiguity", "证据", "失败"),
    "sequence": ("trajectory", "temporal", "frames", "时序", "帧"),
    "scene": ("scene", "region", "point cloud", "场景", "局部画面"),
    "flow": ("architecture", "pipeline", "overview", "流程", "框架"),
    "inset": ("detail", "zoom", "module", "机制", "局部"),
    "branch": ("fusion", "branch", "two streams", "分支", "融合"),
    "phase": ("training", "inference", "offline", "训练", "推理"),
    "loop": ("feedback", "iterative", "multi-turn", "反馈", "循环"),
    "hierarchy": ("hierarchy", "coarse-to-fine", "multi-scale", "层次", "多尺度"),
    "data-eval": ("annotation", "benchmark", "evaluation", "标注", "评测"),
}
WORD = re.compile(r"[a-z0-9][a-z0-9-]*|[\u3400-\u9fff]+", re.I)
COMMON = {"and", "for", "the", "of", "a", "an", "with", "to", "in", "图", "的"}
GALLERY_ROLES = tuple(ROLE_LABELS.values())


def query_terms(query):
    return tuple(dict.fromkeys(word for word in WORD.findall(query.casefold())
                               if word not in COMMON and len(word) > 1))


def relevance(haystack, terms):
    text = haystack.casefold()
    score = 0
    for term in terms:
        if re.fullmatch(r"[a-z0-9]{2,4}", term):
            if re.search(r"(?<![a-z0-9])" + term + r"(?![a-z0-9])", text):
                score += 4
            continue
        if term in text:
            score += 4
        elif re.fullmatch(r"[\u3400-\u9fff]{3,}", term):
            bigrams = [term[i:i + 2] for i in range(len(term) - 1)]
            score += sum(part in text for part in bigrams) / len(bigrams)
    return score


def card_text(card):
    return " ".join((card["title"], card.get("lesson", ""), " ".join(card["tags"])))


def catalog_lookup(args, terms):
    with CATALOG.open(encoding="utf-8") as source:
        catalog = json.load(source)
    examples = catalog["examples"]
    if args.pairs:
        by_key = {card["key"]: card for card in examples}
        options = []
        for pair in catalog["pairs"]:
            background, method = (by_key[pair[k]] for k in ("background", "method"))
            if args.pattern and all(card["pattern"] != args.pattern for card in (background, method)):
                continue
            text = " ".join((pair["lesson"], card_text(background), card_text(method)))
            options.append((relevance(text, terms), {
                "lesson": pair["lesson"], "background": background, "method": method
            }))
        return [pair for _, pair in sorted(options, key=lambda entry: -entry[0])[:args.limit]]

    options = [card for card in examples
               if (not args.pattern or card["pattern"] == args.pattern)
               and (not args.role or card["role"] == args.role)]
    ranked = sorted(options, key=lambda card: -relevance(card_text(card), terms))
    return distinct_papers(ranked, args.limit)


def illustrated_score(card, terms):
    visual_match = relevance(card_text(card), terms)
    topic_match = relevance(" ".join(card.get("search_tags", [])), terms)
    media_match = relevance(" ".join(card.get("media_tags", [])), terms)
    score = visual_match + min(5, 0.4 * topic_match) + min(8, media_match)
    return score, media_match


def illustrated_lookup(args, terms):
    with ILLUSTRATED.open(encoding="utf-8") as source:
        examples = json.load(source)["examples"]
    ranked = sorted(examples, key=lambda card: illustrated_score(card, terms), reverse=True)
    if not args.pairs:
        options = [card for card in ranked if not args.role or card["role"] == args.role]
        return distinct_papers(options, args.limit)

    by_paper = {}
    for card in ranked:
        by_paper.setdefault(card["paper_id"], {}).setdefault(card["role"], card)
    pairs = [cards for cards in by_paper.values() if len(cards) == 2]
    return pairs[:args.limit]


def distinct_papers(figures, limit):
    selected = []
    seen = set()
    for figure in figures:
        if figure["paper_id"] in seen:
            continue
        selected.append(figure)
        seen.add(figure["paper_id"])
        if len(selected) == limit:
            break
    return selected


def gallery_candidates(connection, args, terms):
    categories = (ROLE_LABELS[args.role],) if args.role else GALLERY_ROLES
    criteria = ["items.category IN (" + ",".join("?" for _ in categories) + ")"]
    values = list(categories)
    searchable = "items.title || ' ' || items.caption || ' ' || items.summary"
    hints = PATTERN_HINTS.get(args.pattern, ())
    phrases = tuple(dict.fromkeys((*terms, *hints)))
    long_phrases = [phrase for phrase in phrases if len(phrase) >= 3][:12]
    if long_phrases:
        fts = " OR ".join('"' + term.replace('"', '""') + '"' for term in long_phrases)
        criteria.append("search MATCH ?")
        values.append(fts)
        source = "items JOIN search ON items.id = search.rowid"
        order = "bm25(search, 5, 3, 2), items.rank, items.id"
    else:
        if phrases:
            criteria.append("(" + " OR ".join(
                f"instr(lower({searchable}), ?) > 0" for _ in phrases
            ) + ")")
            values.extend(phrases)
        source = "items"
        order = "(items.summary_kind NOT IN ('curated','manual_interpretation')), items.rank, items.id"
    where = " AND ".join(criteria)
    return list(connection.execute(
        f"SELECT items.* FROM {source} WHERE {where} ORDER BY {order} LIMIT 500", values
    ))


def candidate_rank(row, terms, pattern):
    hints = PATTERN_HINTS.get(pattern, ())
    caption = " ".join((row["caption"], row["summary"], row["layout_pattern"]))
    pertinent = relevance(caption, hints)
    topical = relevance(row["title"], terms) + relevance(caption, terms)
    curated = row["summary_kind"] in {"curated", "manual_interpretation"}
    return (topical, pertinent, bool(row["layout_pattern"]), curated,
            row["source_version"] == "published", "@" not in row["key"], -row["rank"])


def figure_candidate(row, index_dir):
    result = {name: row[name] for name in (
        "key", "paper_id", "title", "venue", "year", "number", "page",
        "paper_url", "pdf_url", "caption", "layout_pattern", "layout_observation", "layout_tip",
    )}
    result["role"] = ROLE_KEYS[row["category"]]
    result["figure_label"] = row["key"].rsplit(":", 1)[-1]
    image = (index_dir / row["image_path"]).resolve()
    if image.is_relative_to(index_dir) and image.is_file():
        result["image"] = str(image)
    return result


def gallery_pairs(connection, ranked, index_dir, args, terms):
    matches = []
    visited = set()
    for candidate in ranked:
        paper = candidate["paper_id"]
        if paper in visited:
            continue
        visited.add(paper)
        related = list(connection.execute(
            """SELECT * FROM items WHERE paper_id = ? AND category IN (?, ?)
               AND instr(key, '@') = 0 ORDER BY page,number,id""",
            (paper, ROLE_LABELS["background"], ROLE_LABELS["method"]),
        ))
        halves = {}
        for role in ("background", "method"):
            figures = [row for row in related if row["category"] == ROLE_LABELS[role]]
            if figures:
                pattern = args.pattern if ROLE_LABELS[role] == candidate["category"] else None
                best = max(figures, key=lambda row: candidate_rank(row, terms, pattern))
                halves[role] = figure_candidate(best, index_dir)
        if len(halves) == 2:
            matches.append(halves)
            if len(matches) == args.limit:
                break
    return matches


def gallery_lookup(args, terms):
    index = args.gallery.resolve()
    if index.is_dir():
        index = index / "data" / "gallery.sqlite3"
    if not index.is_file():
        raise FileNotFoundError(index)
    with closing(sqlite3.connect(index.as_uri() + "?mode=ro&immutable=1", uri=True)) as connection:
        connection.row_factory = sqlite3.Row
        rows = gallery_candidates(connection, args, terms)
        ranked = sorted(rows, key=lambda row: candidate_rank(row, terms, args.pattern), reverse=True)
        if args.pairs:
            return gallery_pairs(connection, ranked, index.parent, args, terms)
        figures = distinct_papers(ranked, args.limit)
        return [figure_candidate(row, index.parent) for row in figures]


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", default="", help="Topic and layout cues in plain text")
    parser.add_argument("--pattern", choices=PATTERN_HINTS, help="Preferred composition")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--role", choices=ROLE_LABELS, help="Figure's narrative job")
    selection.add_argument("--pairs", action="store_true", help="Find background and method from the same paper")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--gallery", type=Path, help="Local gallery repo directory or gallery.sqlite3")
    source.add_argument("--illustrated", action="store_true", help="Search the visually screened illustrated library")
    parser.add_argument("--limit", type=int, default=4, help="Number of results from 1 to 12")
    args = parser.parse_args()
    if not 1 <= args.limit <= 12:
        parser.error("--limit must be from 1 to 12")
    if len(args.query) > 240:
        parser.error("--query must be 240 characters or fewer")
    if args.illustrated and args.pattern:
        parser.error("use --query for visual cues with --illustrated")
    return parser, args


def main():
    parser, args = parse_args()
    terms = query_terms(args.query)
    try:
        if args.gallery:
            source, matches = "gallery_candidates", gallery_lookup(args, terms)
        elif args.illustrated:
            source, matches = "illustrated_examples", illustrated_lookup(args, terms)
        else:
            source, matches = "visually_reviewed_examples", catalog_lookup(args, terms)
    except (OSError, sqlite3.Error) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps({"source": source, "matches": matches}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
