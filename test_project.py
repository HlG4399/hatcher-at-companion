# SPDX-License-Identifier: AGPL-3.0-only
"""离线自检. 不读取英文原著或中文译本."""

import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import pymupdf as pdf

from make_release import FILES, NAME, make_release
from merge import ROOT, PAGES, BOOKMARKS, LINKS, check_assets, read_layout


class ProjectTest(unittest.TestCase):
    def test_release_licenses(self):
        licenses = {
            "LICENSE": ("AGPL-3.0-only", "END OF TERMS AND CONDITIONS"),
            "LICENSE-CONTENT": ("CC-BY-SA-4.0", "Section 8 -- Interpretation."),
        }
        with tempfile.TemporaryDirectory(dir=ROOT) as temp:
            path = Path(temp) / "release.zip"
            make_release(path)
            with ZipFile(path) as archive:
                self.assertCountEqual(archive.namelist(), [f"{NAME}/{name}" for name in FILES])
                for name, (identifier, marker) in licenses.items():
                    text = archive.read(f"{NAME}/{name}")
                    self.assertEqual(text, (ROOT / name).read_bytes())
                    self.assertIn(marker, text.decode("utf-8"))
                    for document in ("README.md", "NOTICE.md"):
                        content = archive.read(f"{NAME}/{document}").decode("utf-8")
                        self.assertIn(identifier, content)
                        self.assertIn(f"]({name})", content)

    def test_static_files(self):
        check_assets()
        expected = {
            "supplements/notes.pdf": (23, 138),
            "supplements/proofs.pdf": (18, 79),
            "supplements/solutions.pdf": (100, 515),
            "layout/navigation.pdf": (609, 0),
        }
        for folder in ("supplements", "layout"):
            names = {p.relative_to(ROOT).as_posix() for p in (ROOT / folder).rglob("*.pdf")}
            self.assertEqual(names, {name for name in expected if name.startswith(folder + "/")})
        for name, shape in expected.items():
            with self.subTest(name=name), pdf.open(ROOT / name) as doc:
                self.assertEqual((len(doc), len(doc.get_toc())), shape)
                self.assertEqual(doc.embfile_count(), 0)
                if name.startswith("supplements/"):
                    self.assertIn("CC BY-SA 4.0", doc[0].get_text())
                    self.assertIn("Claude", doc[0].get_text())
                    self.assertIn("Codex", doc[0].get_text())
                    self.assertEqual({l["uri"] for l in doc[0].get_links() if l["kind"] == pdf.LINK_URI},
                                     {"https://github.com/HlG4399/hatcher-at-companion",
                                      "https://creativecommons.org/licenses/by-sa/4.0/"})
                    starts = {l["page"] + 1 for l in doc[0].get_links() if l["kind"] == pdf.LINK_GOTO}
                    level = 2 if name.endswith("solutions.pdf") else 1
                    self.assertEqual(starts, {n for depth, _, n in doc.get_toc() if depth == level and n > 1})
                for page in doc:
                    if page.number or name.startswith("layout/"):
                        self.assertFalse(page.get_links())
                    self.assertFalse(page.get_images())
                    self.assertFalse(list(page.annots()))
                for ref in range(1, doc.xref_length()):
                    if doc.xref_get_key(ref, "Subtype")[1] == "/Form":
                        box = doc.xref_get_key(ref, "BBox")[1]
                        self.assertNotIn(box, ("[0 0 612 792]", "[0 0 595.28 841.89]"))

    def test_page_plan(self):
        pages = read_layout("pages")
        self.assertEqual(len(pages), PAGES)
        self.assertEqual([p["spread"] for p in pages if "spread" in p], list(range(1, 610)))
        physical = [p["solutions"] for p in pages if "solutions" in p]
        self.assertCountEqual(physical, range(2, 101))
        self.assertNotEqual(physical, sorted(physical))
        parts = [s for p in pages for s in p.get("parts", [])]
        self.assertEqual(parts[:2], [[0, 1], [1, 1]])
        self.assertEqual(len(parts[2:]), 3183)
        # 英文第2页为空白页.
        self.assertEqual({s[1] for s in parts if s[0] == 0}, set(range(1, 561)) - {2})
        self.assertEqual({s[1] for s in parts if s[0] == 1}, set(range(1, 587)))

    def test_supplement_positions(self):
        pages = read_layout("pages")
        cards = read_layout("cards")
        placed = [key for p in pages for key in p.get("cards", [])]
        self.assertEqual(Counter(c["id"][0] for c in cards), {"N": 131, "P": 72})
        self.assertCountEqual(placed, [c["id"] for c in cards])
        self.assertEqual(len(set(placed)), 203)
        for card in cards:
            self.assertIn(card["id"], pages[card["merged"] - 1]["cards"])
            self.assertTrue(pdf.Rect(0, 0, 1130, 820).contains(pdf.Rect(card["target"])))

    def test_exercise_round_trips(self):
        pages = read_layout("pages")
        links = read_layout("links")
        exercises = read_layout("exercises")
        self.assertEqual(len({(a["section"], a["number"]) for a in exercises}), 474)
        self.assertEqual(len({a["section"] for a in exercises}), 35)
        self.assertEqual(Counter(a["kind"] for a in exercises), {"解答": 472, "删除说明": 1, "转引": 1})
        for item in exercises:
            answer, question = item["merged"], item["question"]
            self.assertEqual(pages[answer - 1]["solutions"], item["page"])
            self.assertIn(answer, [r[4] for r in links[question - 1]])
            self.assertIn(question, [r[4] for r in links[answer - 1]])

    def test_navigation(self):
        toc = read_layout("bookmarks")
        sections = read_layout("anchors")["sections"]
        self.assertEqual(len(sections), 101)
        self.assertTrue(all(len(row) == 4 and all(type(v) is int for v in row) for row in sections))
        self.assertCountEqual([n for n, _ in toc] + [r[2] for r in sections], range(BOOKMARKS))
        self.assertTrue(all(1 <= row[3] <= PAGES for row in sections))
        links = read_layout("links")
        self.assertEqual(len(links), PAGES)
        self.assertEqual(sum(map(len, links)), LINKS)
        self.assertTrue(all(1 <= row[2] <= PAGES for _, row in toc))
        for page in links:
            for row in page:
                if len(row) == 5:
                    self.assertTrue(row[4].startswith("https://"))
                else:
                    self.assertEqual(len(row), 7)
                    self.assertTrue(1 <= row[4] <= PAGES)
                    self.assertTrue(0 <= row[5] <= 1130 and 0 <= row[6] <= 820)

    def test_local_material_slots(self):
        anchors = read_layout("anchors")
        with pdf.open(ROOT / "layout" / "navigation.pdf") as ui:
            for page in ui:
                count = page.read_contents().count(b"%AT-title ")
                expected = 26 if page.number == 1 else 2 if page.number >= 5 else 0
                self.assertEqual(count, expected)
        with pdf.open(ROOT / "supplements" / "solutions.pdf") as book:
            for row in anchors["passages"]:
                self.assertIn(row["source"], range(1, 587))
                page = book[row["page"] - 1]
                ref = next(x for x, tag, _, _ in page.get_xobjects() if tag == "fullpage")
                stream = book.xref_stream(ref)
                for start, length, offsets in row["ranges"]:
                    self.assertGreaterEqual(start, 0)
                    self.assertEqual(length, len(offsets))
                    for offset in offsets:
                        self.assertRegex(stream[offset:offset + 4], rb"^[0-9a-f]{4}$")

    def test_missing_and_wrong_editions(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as temp:
            folder = Path(temp)
            wrong = folder / "wrong.pdf"
            wrong.write_bytes(b"Not the expected edition")
            target = folder / "target.pdf"
            process = subprocess.run(
                [sys.executable, "-X", "utf8", str(ROOT / "merge.py"),
                 "--english", str(wrong), "--chinese", str(folder / "missing.pdf"),
                 "--output", str(target)],
                capture_output=True, encoding="utf-8",
            )
            self.assertNotEqual(process.returncode, 0)
            self.assertIn("英文原著版本不匹配", process.stderr)
            self.assertIn("缺少中文译本", process.stderr)
            self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
