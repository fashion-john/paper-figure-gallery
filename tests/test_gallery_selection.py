from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import build_index
import gallery
from tools.figure_notes import normalize_note
from tools.figure_roles import BACKGROUND, METHOD, gallery_category


def figure(paper, number, caption, category):
    return {
        "paper_id": paper, "figure_number": number, "caption": caption, "category": category,
        "year": 2026, "venue": "EMNLP", "title": paper, "page": 2,
        "paper_url": "https://example.com/paper", "pdf_url": "https://example.com/paper.pdf",
        "image_path": f"figures/{paper}/{number}.png", "note_path": f"figures/{paper}/{number}.md",
        "note": "**类别** 原始分类\n\n配图说明",
    }


class GallerySelection(unittest.TestCase):
    def test_figure_purpose_comes_before_number_or_legacy_label(self):
        self.assertIsNone(gallery_category("Figure 1: Perplexity difference. Bars indicate standard error.", BACKGROUND, {}))
        self.assertIsNone(gallery_category("Figure 2: Logarithm of sentence count (y-axis) by model.", BACKGROUND, {}))
        self.assertIsNone(gallery_category("Figure 2: A representative sample of prompt templates.", METHOD, {}))
        self.assertIsNone(gallery_category("Figure 1: Benchmark overview.", METHOD, {}))
        self.assertEqual(gallery_category("Figure 3: Overview of our retrieval pipeline.", "其他", {}), METHOD)
        self.assertEqual(gallery_category("Figure 7. Annotation workflow for question scoring.", "数据与评测流程", {}), METHOD)
        self.assertEqual(gallery_category("Figure 1: A motivating example of ambiguous references.", "其他", {}), BACKGROUND)

    def test_human_review_has_priority(self):
        self.assertEqual(gallery_category("Figure 1: Illustration of the x-axis.", "其他", {"category": BACKGROUND}), BACKGROUND)
        self.assertIsNone(gallery_category("Figure 1: Our pipeline.", METHOD, {"category": "实验结果"}))

    def test_build_curates_search_papers_details_and_old_favorites_together(self):
        raw = [
            figure("mixed", 1, "Figure 1: A motivating example of ambiguous references.", "其他"),
            figure("mixed", 2, "Figure 2: Statistical analysis of a withheld example.", "研究背景"),
            figure("mixed", 3, "Figure 3: Overview of our retrieval pipeline.", "其他"),
            figure("evaluation only", 1, "Figure 1: Experimental results on the test split.", "研究背景"),
        ]
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            database = folder / "gallery.sqlite3"
            with patch.object(build_index, "DATA", folder), patch.object(build_index, "reviewed_archive", return_value=raw):
                self.assertEqual(build_index.rebuild(database, False), {"figures": 2, "papers": 1, "archived_figures": 4})
            self.assertTrue(gallery.has_current_index(database, database.stat().st_mtime_ns))
            with closing(gallery.open_database(database)) as connection:
                result = gallery.papers(connection, {"number": ["later"]})
                self.assertEqual(result["total"], 1)
                self.assertEqual([item["number"] for item in result["items"][0]["figures"]], [1, 3])
                self.assertEqual(gallery.papers(connection, {"q": ["withheld example"]})["total"], 0)
                self.assertEqual(gallery.papers(connection, {"q": ["retrieval pipeline"]})["total"], 1)
                self.assertEqual(gallery.papers(connection, {"category": ["实验结果"]})["total"], 0)
                result = gallery.figures(connection, {"key": ["mixed:2", "mixed:3", "evaluation only:1"]})
                self.assertEqual([item["key"] for item in result["items"]], ["mixed:3"])
                self.assertIsNone(connection.execute("SELECT id FROM items WHERE key='mixed:2'").fetchone())

    def test_screening_uses_the_image_that_was_scored(self):
        with TemporaryDirectory() as directory, patch.object(build_index, "DATA", Path(directory)):
            image = Path(directory) / "figure.png"
            image.write_bytes(b"original")
            stamp = image.stat()
            score = [image.name, stamp.st_size, stamp.st_mtime_ns, -5, "chart"]
            self.assertTrue(build_index.visual_exclusion(score, image.name, METHOD, "Figure 2: Framework overview."))
            image.write_bytes(b"replacement")
            self.assertFalse(build_index.visual_exclusion(score, image.name, METHOD, "Figure 2: Framework overview."))

    def test_downloaded_note_uses_gallery_category(self):
        note = "# 配图\n\n**类别** 其他\n\n其他：原图说明"
        self.assertEqual(normalize_note(note, METHOD), "# 配图\n\n**类别** 方法框架\n\n原图说明")


if __name__ == "__main__":
    unittest.main()
