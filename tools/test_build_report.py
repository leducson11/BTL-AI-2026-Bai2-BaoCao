"""Test cho tools/build_report.py. Chạy: python -m unittest tools.test_build_report"""

import base64
import importlib.util
import os
import tempfile
import unittest

from tools import build_report as br

HAS_DOCX = importlib.util.find_spec("docx") is not None
PNG_1X1 = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")

SON = """<!-- ghi chú nội bộ -->
# Tóm tắt
Một hai ba bốn năm.

## 1. Giới thiệu
Giới thiệu.

## 5. Kết quả

### 5.2. Bảng 2
B2.

## 6. Thảo luận

### RQ2 – câu 2
Trả lời 2.

### Hạn chế
HC.

## Tài liệu tham khảo
1. Sách A
"""

KIEN = """<!-- phần của người khác -->
## 4. Thiết lập thực nghiệm
Thiết lập [..].

## 5. Kết quả

### 5.1. Bảng 1
| A | B |
|---|---|
| 1 | 2 |

### 5.3. Hình 1
![Hình 1](../../figures/khong_co.png)

## 6. Thảo luận

### RQ1 – câu 1
Trả lời 1.

### RQ3 – câu 3
Trả lời 3.
"""


def headings(markdown):
    return [l for l in markdown.splitlines() if l.startswith("#")]


class MergeTests(unittest.TestCase):
    def setUp(self):
        self.md = br.merge([SON, KIEN])

    def test_order_follows_assignment_outline(self):
        self.assertEqual(headings(self.md), [
            "# Tóm tắt", "## 1. Giới thiệu", "## 4. Thiết lập thực nghiệm", "## 5. Kết quả",
            "### 5.1. Bảng 1", "### 5.2. Bảng 2", "### 5.3. Hình 1", "## 6. Thảo luận",
            "### RQ1 – câu 1", "### RQ2 – câu 2", "### RQ3 – câu 3", "### Hạn chế", "## Tài liệu tham khảo"])

    def test_comments_removed(self):
        self.assertNotIn("ghi chú nội bộ", self.md)
        self.assertNotIn("<!--", self.md)

    def test_placeholders_and_abstract(self):
        self.assertTrue(any("[..]" in p for p in br.placeholders(self.md)))
        self.assertEqual(br.abstract_syllables(self.md), 5)

    def test_image_path_rewritten_relative_to_repo(self):
        md_path = os.path.join(br.ROOT, "report", "parts", "kien.md")
        fixed = br.fix_image_paths("![H](../../figures/a.png)", md_path)
        self.assertEqual(fixed, "![H](figures/a.png)")


@unittest.skipUnless(HAS_DOCX, "cần python-docx: python -m pip install -r requirements.txt")
class DocxTests(unittest.TestCase):
    def test_tables_images_and_headings(self):
        from docx import Document

        with tempfile.TemporaryDirectory() as tmp:
            img = os.path.join(tmp, "h.png")
            with open(img, "wb") as fh:
                fh.write(PNG_1X1)
            md = br.merge([SON, KIEN]) + f"\n![ok]({img})\n"
            out = os.path.join(tmp, "out.docx")
            br.to_docx(md, out, ["Thành viên A"])
            doc = Document(out)
        self.assertEqual(len(doc.tables), 1)
        self.assertEqual(doc.tables[0].cell(1, 1).text, "2")
        self.assertEqual(len(doc.inline_shapes), 1)                       # ảnh có thật được chèn
        texts = [p.text for p in doc.paragraphs]
        self.assertIn("[Thiếu hình: figures/khong_co.png]", " ".join(texts).replace("../../", ""))
        self.assertIn("5.2. Bảng 2", texts)
        self.assertIn("Thành viên A", texts)


if __name__ == "__main__":
    unittest.main()
