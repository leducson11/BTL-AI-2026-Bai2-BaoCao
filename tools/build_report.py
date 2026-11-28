"""Ghép phần viết (report/parts/*.md) thành báo cáo hoàn chỉnh theo dàn ý của đề và xuất .docx.

    python -m tools.build_report                     # → report/BaoCao.md + report/BaoCao.docx
    python -m tools.build_report --out report/BaoCao.docx --members report/thanh_vien.txt

Quy tắc ghép:
- Mục cấp cao (# hoặc ##) nhận diện theo tiêu đề: "Tóm tắt", "1." … "6.", "Tài liệu tham khảo".
- Mục con (###) của cùng một mục cấp cao ở nhiều file được gộp và sắp theo số: 5.1 < 5.2 < …, RQ1 < RQ2 < …,
  "Hạn chế" sau các RQ. Nhờ vậy mỗi người viết file riêng mà báo cáo vẫn đúng thứ tự đề.
- Comment HTML <!-- ... --> bị loại; đường dẫn ảnh được đổi về tương đối với gốc repo.
- Cảnh báo: chỗ trống chưa điền ("[..]" hoặc đoạn nằm trọn trong [...]), ảnh thiếu, Tóm tắt > 200 âm tiết.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from typing import Dict, List, Optional, Sequence, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = ["report/parts/son.md", "report/parts/kien.md"]
TOP_ORDER = ["TT", "1", "2", "3", "4", "5", "6", "TLTK"]
TITLE = "BÁO CÁO BÀI TẬP LỚN – TRÍ TUỆ NHÂN TẠO (INT3401) 2026–2027"
SUBTITLE = "Bài 2: Các bài toán thực tế có thể giải quyết bằng AI – Tic-Tac-Toe với Minimax, Alpha-Beta và MCTS-UCT"
ABSTRACT_LIMIT = 200

HEADING = re.compile(r"^(#{1,3})\s+(.*\S)\s*$")
IMAGE = re.compile(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$")
COMMENT = re.compile(r"<!--.*?-->", re.S)


# ----------------------------------------------------------------- tách & ghép
def top_key(title: str) -> str:
    t = title.strip()
    if t.lower().startswith("tóm tắt"):
        return "TT"
    if t.lower().startswith("tài liệu tham khảo"):
        return "TLTK"
    m = re.match(r"^(\d+)\.", t)
    return m.group(1) if m else t


def sub_key(title: str, index: int) -> Tuple[int, ...]:
    m = re.match(r"^(\d+)\.(\d+)", title)
    if m:
        return (int(m.group(1)), int(m.group(2)))
    m = re.match(r"^RQ(\d+)", title, re.I)
    if m:
        return (int(m.group(1)),)
    if title.lower().startswith("hạn chế"):
        return (98,)
    return (99, index)


def fix_image_paths(text: str, md_path: str) -> str:
    base = os.path.dirname(os.path.abspath(md_path))

    def repl(m):
        path = m.group(2)
        if not os.path.isabs(path):
            path = os.path.relpath(os.path.normpath(os.path.join(base, path)), ROOT).replace(os.sep, "/")
        return f"![{m.group(1)}]({path})"

    return re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl, text)


def parse_sections(text: str) -> Dict[str, Dict[str, object]]:
    """{khoá cấp cao: {"title", "intro": [dòng], "subs": [(tiêu đề, [dòng])]}}"""
    sections: Dict[str, Dict[str, object]] = {}
    current = None
    current_sub = None
    for line in COMMENT.sub("", text).splitlines():
        m = HEADING.match(line)
        if m and len(m.group(1)) <= 2:
            key = top_key(m.group(2))
            current = sections.setdefault(key, {"title": m.group(2), "intro": [], "subs": []})
            current_sub = None
        elif m and current is not None:
            current_sub = (m.group(2), [])
            current["subs"].append(current_sub)
        elif current is not None:
            (current_sub[1] if current_sub else current["intro"]).append(line)
    return sections


def merge(texts: Sequence[str]) -> str:
    """Ghép nhiều file phần viết thành một Markdown theo TOP_ORDER."""
    parsed = [parse_sections(t) for t in texts]
    out: List[str] = []
    keys = TOP_ORDER + [k for p in parsed for k in p if k not in TOP_ORDER]
    for key in dict.fromkeys(keys):
        parts = [p[key] for p in parsed if key in p]
        if not parts:
            continue
        level = "#" if key == "TT" else "##"
        out.append(f"{level} {parts[0]['title']}")
        for part in parts:
            intro = "\n".join(part["intro"]).strip()
            if intro:
                out.append(intro)
        subs = [s for part in parts for s in part["subs"]]
        indexed = sorted(enumerate(subs), key=lambda item: sub_key(item[1][0], item[0]))
        for _, (title, lines) in indexed:
            out.append(f"### {title}")
            body = "\n".join(lines).strip()
            if body:
                out.append(body)
    return "\n\n".join(out) + "\n"


# ----------------------------------------------------------------- kiểm tra
def placeholders(markdown: str) -> List[str]:
    found = []
    for line in markdown.splitlines():
        s = line.strip()
        if "[..]" in s or (s.startswith("[") and s.endswith("]") and "](" not in s):
            found.append(s[:80])
    return found


def abstract_syllables(markdown: str) -> int:
    sections = parse_sections(markdown)
    body = "\n".join(sections.get("TT", {}).get("intro", []))
    return len(body.split())


def missing_images(markdown: str) -> List[str]:
    return [m.group(2) for line in markdown.splitlines() if (m := IMAGE.match(line.strip()))
            and not os.path.exists(os.path.join(ROOT, m.group(2)))]


# ----------------------------------------------------------------- xuất .docx
INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)")


def add_inline(paragraph, text: str) -> None:
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**"):
            paragraph.add_run(part[2:-2]).bold = True
        elif part.startswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
        elif part.startswith("*"):
            paragraph.add_run(part[1:-1]).italic = True
        else:
            paragraph.add_run(part)


def add_table(doc, rows: List[List[str]]) -> None:
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    for i, cells in enumerate(rows):
        for j, cell_text in enumerate(cells):
            cell = table.cell(i, j)
            cell.text = ""
            add_inline(cell.paragraphs[0], cell_text)
            if i == 0:
                for run in cell.paragraphs[0].runs:
                    run.bold = True


def split_row(line: str) -> List[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def to_docx(markdown: str, out_path: str, members: Sequence[str]) -> None:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(13)

    for text, size in ((TITLE, 16), (SUBTITLE, 14)):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(size)
    p = doc.add_paragraph("Thành viên nhóm:")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for name in members:
        doc.add_paragraph(name).alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

    lines = markdown.splitlines()
    i = 0
    paragraph_buf: List[str] = []

    def flush():
        if paragraph_buf:
            add_inline(doc.add_paragraph(), " ".join(s.strip() for s in paragraph_buf))
            paragraph_buf.clear()

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        heading = HEADING.match(s)
        image = IMAGE.match(s)
        if not s:
            flush()
        elif heading:
            flush()
            # "#"/"##" (Tóm tắt, mục 1–6, TLTK) → Heading 1; "###" (5.1…, RQ…) → Heading 2
            doc.add_heading(heading.group(2), level=1 if len(heading.group(1)) <= 2 else 2)
        elif image:
            flush()
            path = os.path.join(ROOT, image.group(2))
            if os.path.exists(path):
                doc.add_picture(path, width=Cm(15))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                doc.add_paragraph(f"[Thiếu hình: {image.group(2)}]")
        elif s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = split_row(lines[i])
                if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            if rows:
                add_table(doc, rows)
            continue
        elif re.match(r"^[-*]\s+", s):
            flush()
            add_inline(doc.add_paragraph(style="List Bullet"), re.sub(r"^[-*]\s+", "", s))
        elif re.match(r"^\d+\.\s+", s):
            flush()
            add_inline(doc.add_paragraph(style="List Number"), re.sub(r"^\d+\.\s+", "", s))
        else:
            paragraph_buf.append(s)
        i += 1
    flush()
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    doc.save(out_path)


# ----------------------------------------------------------------- CLI
def read_members(path: Optional[str]) -> List[str]:
    if path and os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            return [l.strip() for l in handle if l.strip()]
    return ["[Họ tên – MSSV]"]


def main(argv: Optional[Sequence[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):  # pragma: no cover
        pass
    parser = argparse.ArgumentParser(description="Ghép phần viết thành báo cáo .md + .docx")
    parser.add_argument("--parts", nargs="+", default=PARTS)
    parser.add_argument("--out", default="report/BaoCao.docx")
    parser.add_argument("--members", default="report/thanh_vien.txt",
                        help="mỗi dòng một thành viên (Họ tên – MSSV)")
    args = parser.parse_args(argv)

    texts = []
    for path in args.parts:
        with open(path, encoding="utf-8") as handle:
            texts.append(fix_image_paths(handle.read(), path))
    markdown = merge(texts)
    md_out = os.path.splitext(args.out)[0] + ".md"
    with open(md_out, "w", encoding="utf-8") as handle:
        handle.write(markdown)
    to_docx(markdown, args.out, read_members(args.members))

    print(f"Đã ghi {md_out} và {args.out}")
    words = abstract_syllables(markdown)
    print(f"Tóm tắt: {words} âm tiết" + ("  ← VƯỢT 200" if words > ABSTRACT_LIMIT else ""))
    holes = placeholders(markdown)
    if holes:
        print(f"Còn {len(holes)} chỗ trống chưa điền, ví dụ:", *holes[:5], sep="\n  ")
    for path in missing_images(markdown):
        print(f"Thiếu hình: {path}")
    if not os.path.exists(args.members):
        print(f"Chưa có {args.members} – trang bìa đang để [Họ tên – MSSV].")
    return 0


if __name__ == "__main__":
    sys.exit(main())
