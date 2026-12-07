"""Build the gallery search index from the preserved archive. The archive is read-only."""

import argparse
import gzip
import hashlib
import json
from contextlib import closing
from itertools import chain
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import time

from tools.figure_identity import figure_key
from tools.figure_notes import without_conflicting_label
from tools.figure_roles import BACKGROUND, METHOD, RESULT, caption_describes_process, gallery_category, gallery_reviews


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
INDEX_VERSION = 1
SCHEMA = f"""
PRAGMA user_version = {INDEX_VERSION};
CREATE TABLE archive_items (
  id INTEGER PRIMARY KEY,
  key TEXT NOT NULL UNIQUE,
  paper_id TEXT NOT NULL,
  number INTEGER NOT NULL,
  year INTEGER NOT NULL,
  venue TEXT NOT NULL,
  title TEXT NOT NULL,
  summary TEXT NOT NULL,
  caption TEXT NOT NULL,
  category TEXT NOT NULL,
  page INTEGER NOT NULL,
  paper_url TEXT NOT NULL,
  pdf_url TEXT NOT NULL,
  image_path TEXT NOT NULL,
  note_path TEXT NOT NULL,
  summary_kind TEXT NOT NULL,
  source_version TEXT NOT NULL,
  page_width_share REAL,
  layout_pattern TEXT NOT NULL,
  layout_observation TEXT NOT NULL,
  layout_tip TEXT NOT NULL,
  rank INTEGER NOT NULL,
  gallery_category TEXT CHECK (gallery_category IN ('{BACKGROUND}', '{METHOD}')),
  gallery_summary TEXT
);
CREATE INDEX by_paper ON archive_items(paper_id, number);
CREATE INDEX by_category ON archive_items(gallery_category, rank) WHERE gallery_category IS NOT NULL;
CREATE INDEX by_conference ON archive_items(venue, year, number) WHERE gallery_category IS NOT NULL;
CREATE INDEX by_rank ON archive_items(rank) WHERE gallery_category IS NOT NULL;
CREATE VIEW items AS
SELECT id, key, paper_id, number, year, venue, title, coalesce(gallery_summary, summary) AS summary,
       caption, gallery_category AS category, page, paper_url, pdf_url, image_path, note_path, summary_kind,
       source_version, page_width_share, layout_pattern, layout_observation, layout_tip, rank
FROM archive_items WHERE gallery_category IS NOT NULL;
CREATE VIRTUAL TABLE search USING fts5(title, caption, summary, content='items', content_rowid='id', tokenize='trigram');
"""


def annotation(markdown):
    before_image = markdown.partition("\n![图")[0]
    paragraphs = before_image.strip().split("\n\n")
    for index, paragraph in enumerate(paragraphs):
        if paragraph.startswith("**类别**"):
            return "\n\n".join(paragraphs[index + 1:]).strip()
    return paragraphs[-1].strip()


def read_archive(preview):
    catalog = DATA / "catalog"
    if not preview:
        with gzip.open(catalog / "figures.index.jsonl.gz", "rt", encoding="utf-8") as stream:
            for line in stream:
                item = json.loads(line)
                if item["state"] == "annotated" and not item.get("verification_errors"):
                    yield item
        return

    database = catalog / "preview.sqlite3"
    with sqlite3.connect(f"{database.as_uri()}?mode=ro&immutable=1", uri=True) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute("""
            SELECT p.paper_id, p.title, p.year, p.venue, p.paper_url, p.pdf_url,
                   f.figure_number, f.page, f.category, f.caption, f.image_path, f.note_path
            FROM figures f JOIN papers p USING (paper_id)
            WHERE f.state='annotated'
        """)
        for row in rows:
            item = dict(row)
            item["note"] = (DATA / item["note_path"]).read_text(encoding="utf-8")
            yield item


def read_additions():
    database = DATA / "catalog" / "additions.sqlite3"
    if database.is_file():
        with closing(sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True)) as connection:
            for (payload,) in connection.execute("SELECT payload FROM additions ORDER BY paper_id, number"):
                yield json.loads(payload)


def reviewed_archive(preview):
    items = chain(read_archive(preview), read_additions())
    database = DATA / "catalog" / "figure-audit.sqlite3"
    if preview or not database.is_file():
        yield from items
        return
    with closing(sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True, timeout=30)) as connection:
        connection.execute("BEGIN")
        repairs = {key: json.loads(payload) for key, payload in connection.execute("SELECT key, payload FROM repairs")}
        excluded = set()
        for paper_id, number, action in connection.execute("""
            SELECT sources.paper_id, decision.key, json_extract(decision.value, '$.action')
            FROM sources, json_each(NULLIF(sources.detail, ''), '$.manual_figure_review') AS decision
            ORDER BY sources.run_id
        """):
            key = f"{paper_id}:{number}"
            if action == "exclude":
                excluded.add(key)
            else:
                excluded.discard(key)
    for item in items:
        key = figure_key(item)
        replacement = repairs.pop(key, item)
        if key not in excluded:
            yield replacement
    yield from (item for key, item in repairs.items() if key not in excluded)


def visual_exclusion(score, image_path, category, caption):
    if not score:
        return False
    relative, size, modified, margin, kind = score
    if relative != image_path:
        return False
    chart = kind == "chart" and (margin <= -3.5 or (margin <= -0.5 and not caption_describes_process(caption)))
    strongly_outside_gallery = chart or (kind == "other" and margin <= -2.2)
    disputed_result = category == RESULT and margin <= 0
    if not (strongly_outside_gallery or disputed_result):
        return False
    try:
        stamp = (DATA / image_path).stat()
    except OSError:
        return False
    return (stamp.st_size, stamp.st_mtime_ns) == (size, modified)


def search_row(item, layouts, image_screen):
    number = item["figure_number"]
    key = figure_key(item)
    layout = layouts.get(key, {})
    category = layout.get("category") or item["category"] or "其他"
    caption = layout.get("caption", item["caption"])
    image_path = layout.get("image_path", item["image_path"])
    admitted = gallery_category(caption, category, layout)
    if admitted and not layout and visual_exclusion(image_screen.get(key), image_path, category, caption):
        admitted = None
    tie = int.from_bytes(hashlib.blake2b(key.encode(), digest_size=2).digest(), "big")
    rank = 1000 + tie % 1000
    if layout.get("pattern"):
        rank = tie % 25
    elif layout.get("category"):
        rank = 25 + tie % 350
    if number == 1 and item["title"].casefold().startswith("self-rag:"):
        rank = -100
    summary = layout.get("summary") or annotation(item["note"])
    summary_kind = "explanation" if layout.get("summary") else item.get("summary_kind", "explanation")
    if not layout.get("summary") and summary_kind == "explanation":
        summary = without_conflicting_label(summary, category)
    gallery_summary = without_conflicting_label(summary, admitted) if admitted and admitted != category else None
    return (key, item["paper_id"], number, item["year"], item["venue"], item["title"],
            summary, caption, category,
            item["page"], item["paper_url"], item["pdf_url"], image_path,
            layout.get("note_path", item["note_path"]),
            summary_kind,
            item.get("source_version", "published"), layout.get("page_width_share", item.get("page_width_share")), layout.get("pattern", ""),
            layout.get("observation", ""), layout.get("tip", ""), rank, admitted, gallery_summary)


def build(preview):
    index_path = DATA / ("gallery.preview.sqlite3" if preview else "gallery.sqlite3")
    build_lock = index_path.with_name(f".{index_path.stem}-build.lock")
    # Hold the writer lock before reading repairs so an older snapshot cannot publish last.
    with closing(sqlite3.connect(build_lock, timeout=180)) as lock:
        lock.execute("BEGIN IMMEDIATE")
        counts = rebuild(index_path, preview)
        print(json.dumps({"index": index_path.name, **counts, "bytes": index_path.stat().st_size}), flush=True)


def rebuild(index_path, preview):
    layouts = gallery_reviews(ROOT)
    screen_path = DATA / "catalog" / "gallery-image-screen.json.gz"
    image_screen = {}
    if screen_path.is_file():
        with gzip.open(screen_path, "rt", encoding="utf-8") as screen:
            image_screen = json.load(screen)["figures"]
    with TemporaryDirectory(prefix=".gallery-build-", dir=DATA) as staging:
        temporary = Path(staging) / index_path.name
        with closing(sqlite3.connect(temporary)) as connection:
            connection.executescript(SCHEMA)
            connection.executemany("""
                INSERT INTO archive_items(key, paper_id, number, year, venue, title, summary, caption,
                    category, page, paper_url, pdf_url, image_path, note_path, summary_kind, source_version,
                    page_width_share, layout_pattern, layout_observation, layout_tip, rank, gallery_category, gallery_summary)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (search_row(item, layouts, image_screen) for item in reviewed_archive(preview)))
            connection.execute("INSERT INTO search(search) VALUES ('rebuild')")
            archived = connection.execute("SELECT count(*) FROM archive_items").fetchone()[0]
            if archived == 0:
                raise ValueError("Cannot build the gallery from an empty archive")
            figures, papers = connection.execute("SELECT count(*), count(DISTINCT paper_id) FROM items").fetchone()
            connection.commit()
        deadline = time.monotonic() + 30
        while True:
            try:
                temporary.replace(index_path)
                break
            except PermissionError:
                if time.monotonic() >= deadline:
                    raise
                time.sleep(0.3)
    return {"figures": figures, "papers": papers, "archived_figures": archived}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true")
    build(parser.parse_args().preview)
