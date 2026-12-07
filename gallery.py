"""Read-only local paper figure gallery."""

import argparse
from contextlib import closing
from functools import lru_cache
import hashlib
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
import shutil
import sqlite3
import sys
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
from urllib.parse import parse_qs, urlsplit
import webbrowser

from PIL import Image
from build_index import INDEX_VERSION
from tools.figure_notes import normalize_note
from tools.figure_roles import GALLERY_CATEGORIES


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
WEB = ROOT / "web"
ASSETS = {"/": "index.html", "/style.css": "style.css", "/app.js": "app.js", "/favicon.ico": "favicon.ico"}
ORDERS = {"featured": "rank, id", "new": "year DESC, rank, id", "old": "year ASC, rank, id",
          "paper": "title COLLATE NOCASE, number"}
PAPER_ORDERS = {**ORDERS, "paper": "title COLLATE NOCASE, paper_id"}
CONFERENCES = ("AAAI", "ACL", "EMNLP", "ICLR", "ICML", "NeurIPS")


@lru_cache(maxsize=4)
def has_current_index(path, modified):
    try:
        with closing(open_database(path)) as connection:
            version = connection.execute("PRAGMA user_version").fetchone()[0]
            return version == INDEX_VERSION
    except sqlite3.Error:
        return False


def gallery_index():
    full = DATA / "gallery.sqlite3"
    if (DATA / "backup_complete.json").is_file() and full.is_file() and has_current_index(full, full.stat().st_mtime_ns):
        return full, True
    preview = DATA / "gallery.preview.sqlite3"
    if preview.is_file() and has_current_index(preview, preview.stat().st_mtime_ns):
        return preview, False
    return None, False


def open_database(path):
    connection = sqlite3.connect(f"{path.as_uri()}?mode=ro&immutable=1", uri=True)
    connection.row_factory = sqlite3.Row
    return connection


@lru_cache(maxsize=4)
def metadata(path, full, index_version=None):
    with closing(open_database(path)) as connection:
        counts = dict(connection.execute("SELECT count(*) AS figures, count(DISTINCT paper_id) AS papers FROM items").fetchone())
        categories = dict(connection.execute("SELECT category, count(*) FROM items GROUP BY category").fetchall())
        venues = [name for (name,) in connection.execute("SELECT DISTINCT venue FROM items ORDER BY venue")]
        years = [year for (year,) in connection.execute("SELECT DISTINCT year FROM items ORDER BY year DESC")]
        featured = connection.execute("SELECT * FROM items ORDER BY rank, id LIMIT 1").fetchone()
        featured_figures = connection.execute(
            "SELECT * FROM items WHERE paper_id=? ORDER BY number", (featured["paper_id"],)
        ).fetchall() if featured else []
        new_venue_counts = connection.execute("""
            SELECT venue, year, count(DISTINCT paper_id) FROM items
            WHERE venue IN ('AAAI', 'ICML') GROUP BY venue, year
        """).fetchall()
    proceedings = {}
    for venue in ("AAAI", "ICML"):
        catalog = DATA / "catalog" / f"proceedings-{venue.lower()}.jsonl"
        if catalog.is_file():
            by_year = {}
            with catalog.open(encoding="utf-8") as stream:
                for line in stream:
                    year = json.loads(line)["year"]
                    by_year[year] = by_year.get(year, 0) + 1
            proceedings[venue] = {"listed": by_year, "with_figures": {
                year: count for name, year, count in new_venue_counts if name == venue
            }}
    return {**counts, "ready": True, "full": full, "revision": str(index_version), "categories": categories, "venues": venues,
            "years": years, "featured": dict(featured) if featured else None,
            "featured_figures": [dict(row) for row in featured_figures], "proceedings": proceedings}


def integer(value, default, minimum, maximum):
    try:
        return min(max(int(value), minimum), maximum)
    except (ValueError, TypeError):
        return default


def option(query, name, default=""):
    return query.get(name, [default])[0]


def figure_filters(query):
    clauses, values = [], []
    category = option(query, "category")
    if category and category not in GALLERY_CATEGORIES:
        return "0", []
    facets = {"category": GALLERY_CATEGORIES, "venue": CONFERENCES, "year": ("2024", "2025", "2026")}
    for name, valid in facets.items():
        value = option(query, name)
        if value in valid:
            clauses.append(f"items.{name} = ?")
            values.append(value)

    number = option(query, "number")
    if number in {"1", "2"}:
        clauses.append("number = ?")
        values.append(int(number))
    elif number == "main":
        clauses.append("number IN (1, 2)")
    elif number == "later":
        clauses.append("number > 2")
    if option(query, "layout") == "annotated":
        clauses.append("layout_pattern <> ''")

    keywords = option(query, "q")[:130].strip().split()
    indexed_tokens = ['"' + word.replace('"', '""') + '"' for word in keywords if len(word) >= 3]
    if indexed_tokens:
        clauses.append("id IN (SELECT rowid FROM search WHERE search MATCH ?)")
        values.append(" AND ".join(indexed_tokens))
    for word in keywords:
        if len(word) < 3:
            clauses.append("(instr(lower(title), ?) OR instr(lower(summary), ?) OR instr(lower(caption), ?))")
            values.extend([word.lower()] * 3)

    keys = query.get("key", [])[:150]
    if keys:
        slots = ",".join("?" for _ in keys)
        clauses.append(f"key IN ({slots})")
        values.extend(keys)

    return " AND ".join(clauses), values


def figures(connection, query):
    condition, values = figure_filters(query)
    where = f" WHERE {condition}" if condition else ""
    order = ORDERS.get(option(query, "sort"), ORDERS["featured"])
    limit = integer(option(query, "limit"), 24, 1, 150 if query.get("key") else 48)
    offset = integer(option(query, "offset"), 0, 0, 200000)
    total = connection.execute(f"SELECT count(*) FROM items{where}", values).fetchone()[0]
    rows = connection.execute(f"SELECT * FROM items{where} ORDER BY {order} LIMIT ? OFFSET ?", [*values, limit, offset])
    return {"total": total, "offset": offset, "limit": limit, "items": [dict(row) for row in rows]}


def papers(connection, query):
    condition, values = figure_filters(query)
    where = f" WHERE {condition}" if condition else ""
    order = PAPER_ORDERS.get(option(query, "sort"), PAPER_ORDERS["featured"])
    limit = integer(option(query, "limit"), 12, 1, 24)
    offset = integer(option(query, "offset"), 0, 0, 200000)
    total = connection.execute(f"SELECT count(DISTINCT paper_id) FROM items{where}", values).fetchone()[0]
    page = connection.execute(f"""
        SELECT paper_id, min(rank) AS rank, min(id) AS id, min(year) AS year, min(title) AS title
        FROM items{where}
        GROUP BY paper_id
        ORDER BY {order} LIMIT ? OFFSET ?
    """, [*values, limit, offset]).fetchall()
    groups = {row["paper_id"]: [] for row in page}
    if groups:
        slots = ",".join("?" for _ in groups)
        matches = condition or "1"
        rows = connection.execute(f"""
            SELECT key, paper_id, number, year, venue, title, category, summary, caption, image_path, layout_pattern,
                   ({matches}) AS matches
            FROM items WHERE paper_id IN ({slots}) ORDER BY paper_id, number
        """, [*values, *groups])
        for row in rows:
            groups[row["paper_id"]].append(dict(row))
    return {"total": total, "offset": offset, "limit": limit,
            "items": [{"paper_id": paper_id, "figures": group} for paper_id, group in groups.items()]}


def thumb(source, key):
    directory = DATA / "thumbs"
    directory.mkdir(exist_ok=True)
    stamp = f"{key}:{source.relative_to(DATA).as_posix()}:{source.stat().st_mtime_ns}"
    filename = hashlib.blake2b(stamp.encode(), digest_size=12).hexdigest() + ".webp"
    output = directory / filename
    if output.is_file():
        return output

    with NamedTemporaryFile(suffix=".webp", dir=directory, delete=False) as file:
        temporary = Path(file.name)
        try:
            with Image.open(source) as picture:
                picture.thumbnail((720, 560), Image.Resampling.LANCZOS)
                if picture.mode not in {"L", "RGB", "RGBA"}:
                    picture = picture.convert("RGBA" if "transparency" in picture.info else "RGB")
                picture.save(file, format="WEBP", quality=83, method=3)
        except OSError:
            file.close()
            temporary.unlink(missing_ok=True)
            return source
    try:
        temporary.replace(output)
    except PermissionError:
        temporary.unlink(missing_ok=True)
        return output if output.is_file() else source
    return output


def archive_path(filename):
    source = (DATA / filename).resolve()
    if source.is_relative_to(DATA / "figures") and source.suffix in {".png", ".md"}:
        return source
    return None


def figure_detail(row):
    item = dict(row)
    source = archive_path(item["image_path"])
    if source:
        try:
            with Image.open(source) as image:
                item["width"], item["height"] = image.size
        except OSError:
            pass
    return item


class GalleryHandler(BaseHTTPRequestHandler):
    def respond(self, status, content_type, length, cache="no-store"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' blob:; object-src 'none'; frame-ancestors 'none'; base-uri 'self'")
        self.end_headers()

    def json(self, item, status=HTTPStatus.OK):
        body = json.dumps(item, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.respond(status, "application/json; charset=utf-8", len(body))
        self.wfile.write(body)

    def file(self, path, cache="no-cache"):
        if not path.is_file():
            self.json({"error": "文件暂不可用"}, HTTPStatus.NOT_FOUND)
            return
        kind = "image/webp" if path.suffix == ".webp" else mimetypes.guess_type(path.name)[0]
        kind = kind or "application/octet-stream"
        if kind.startswith("text/") or path.suffix == ".js":
            kind += "; charset=utf-8"
        with path.open("rb") as source:
            self.respond(HTTPStatus.OK, kind, path.stat().st_size, cache)
            shutil.copyfileobj(source, self.wfile, length=128 * 1024)

    def do_GET(self):
        host = self.headers.get("Host", "").split(":", 1)[0]
        if host not in {"127.0.0.1", "localhost"}:
            self.json({"error": "请通过本机画廊地址访问"}, HTTPStatus.FORBIDDEN)
            return

        url = urlsplit(self.path)
        query = parse_qs(url.query)
        try:
            if url.path in ASSETS:
                self.file(WEB / ASSETS[url.path])
                return
            database, full = gallery_index()
            if url.path == "/api/meta":
                self.json(metadata(database, full, database.stat().st_mtime_ns) if database else {"ready": False})
                return
            if not database or url.path not in {"/api/papers", "/api/figures", "/api/detail", "/api/image", "/api/note"}:
                self.json({"error": "找不到这个页面或图"}, HTTPStatus.NOT_FOUND)
                return
            with closing(open_database(database)) as connection:
                self.query_database(connection, url.path, query)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            return
        except (OSError, sqlite3.Error) as error:
            print(f"{url.path}: {error}", file=sys.stderr, flush=True)
            self.json({"error": "暂时无法读取本地图集"}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def query_database(self, connection, path, query):
        if path == "/api/papers":
            self.json(papers(connection, query))
            return
        if path == "/api/figures":
            self.json(figures(connection, query))
            return
        item = connection.execute("SELECT * FROM items WHERE key=?", (query.get("key", [""])[0],)).fetchone()
        if item is None:
            self.json({"error": "找不到这张图"}, HTTPStatus.NOT_FOUND)
            return

        if path == "/api/detail":
            siblings = connection.execute("SELECT * FROM items WHERE paper_id=? ORDER BY number", (item["paper_id"],))
            images = [figure_detail(row) for row in siblings]
            self.json({"figure": next(figure for figure in images if figure["key"] == item["key"]), "siblings": images})
            return

        filename = item["image_path" if path == "/api/image" else "note_path"]
        source = archive_path(filename)
        if source is None:
            self.json({"error": "找不到文件"}, HTTPStatus.NOT_FOUND)
            return
        if path == "/api/image" and query.get("size") == ["small"] and source.is_file():
            source = thumb(source, item["key"])
        if path == "/api/note" and source.is_file():
            markdown = normalize_note(source.read_text(encoding="utf-8"), item["category"])
            body = markdown.encode("utf-8")
            self.respond(HTTPStatus.OK, "text/markdown; charset=utf-8", len(body))
            self.wfile.write(body)
            return
        self.file(source, "private, max-age=86400")

    def log_message(self, format, *args):
        if len(args) >= 2 and str(args[1]).startswith(("4", "5")):
            super().log_message(format, *args)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open", action="store_true", help="Open the gallery in the default browser")
    args = parser.parse_args()
    address = f"http://127.0.0.1:{args.port}/"
    if args.open:
        try:
            with urlopen(address + "api/meta", timeout=1) as response:
                already_running = json.load(response).get("ready") is not None
        except (OSError, ValueError, AttributeError):
            already_running = False
        if already_running:
            webbrowser.open(address)
            return
    with ThreadingHTTPServer(("127.0.0.1", args.port), GalleryHandler) as server:
        address = f"http://127.0.0.1:{server.server_port}/"
        print(f"Local gallery: {address}", flush=True)
        if args.open:
            webbrowser.open(address)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
