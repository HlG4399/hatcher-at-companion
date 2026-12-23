# SPDX-License-Identifier: AGPL-3.0-only
"""用本机的两份指定版本PDF生成中英对照本. 无下载或上传功能."""

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

import pymupdf as pdf

from local_material import fill_headers, fill_passages, make_contents

ROOT = Path(__file__).resolve().parent
ENGLISH = ROOT / "input" / "AT.pdf"
CHINESE = ROOT / "input" / "Hatcher_代数拓扑_中文译本.pdf"
OUTPUT = ROOT / "build" / "Hatcher_代数拓扑_中英对照_增注与习题解答.pdf"
EDITION = (
    ("英文原著", 560, "bebb3032bf9021b956da3bd070eb6c67dc662cf849be9cdf6679f677560e5618"),
    ("中文译本", 586, "5e36689721d897199af45fa1a1782b5bf332012920a3892c73751b080165f861"),
)
WIDTH, HEIGHT = 1130, 820
PAGES, BOOKMARKS, LINKS = 708, 476, 7143


def fail(message):
    raise SystemExit(f"错误. {message}")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_layout(name):
    return json.loads((ROOT / "layout" / f"{name}.json").read_text(encoding="utf-8"))


def check_assets():
    """校验公开的排版数据和增补分册. 不需要原书."""
    for line in (ROOT / "assets.sha256").read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        path = ROOT / name
        if not path.is_file() or digest(path) != expected:
            fail(f"项目文件缺失或内容有变. 请重新解压完整项目. 文件为 {name}.")
    print("增补分册和排版数据校验通过.", flush=True)


def check_sources(paths):
    problems = []
    for path, (title, count, expected) in zip(paths, EDITION, strict=True):
        if not path.is_file():
            problems.append(f"缺少{title}. 请提供 {path} 或在命令中指定路径.")
            continue
        actual = digest(path)
        if actual != expected:
            problems.append(
                f"{title}版本不匹配. 需要{count}页的指定文件.\n"
                f"    期望SHA-256  {expected}\n    实际SHA-256  {actual}"
            )
    if problems:
        fail("\n".join(problems))
    print("英文原著和中文译本校验通过.", flush=True)


def clipped_page(cache, source, index, area):
    """在独立的内存副本中清除片段外的文字, 保留源文件不变."""
    cache.insert_pdf(
        source, from_page=index, to_page=index,
        links=False, annots=False, widgets=False, final=0,
    )
    cache[-1].clip_to_rect(area)
    return len(cache) - 1


def prepare_clips(entries, sources):
    # 先完成裁切再引用这些页, 避免在复制PDF资源时改变源文档的对象表.
    cache = pdf.open()
    for entry in entries:
        for part in entry.get("parts", []):
            if len(part) == 2 or part[6]:
                continue
            side, number, top, bottom = part[:4]
            source = sources[side]
            area = pdf.Rect(40, top, source[number - 1].rect.width - 40, bottom)
            part.append(clipped_page(cache, source, number - 1, area))
    return cache


def unpack_layer(booklet, number, area):
    """从分册取出一个独立的矢量对象. 保留完整公式, 跳过分册的页眉和页脚."""
    page = booklet[number - 1]
    forms = page.get_xobjects()
    matches = []
    for ref, _, parent, bounds in forms:
        if parent:
            continue
        box = pdf.Rect(bounds) * page.transformation_matrix
        if max(abs(a - b) for a, b in zip(box, area)) < 0.01:
            matches.append(ref)
    if len(matches) != 1:
        fail(f"分册第{number}页的排版对象不匹配.")
    children = [ref for ref, name, owner, _ in forms if owner == matches[0] and name == "fullpage"]
    if len(children) != 1:
        fail(f"分册第{number}页缺少独立增补对象.")
    # 每个内层对象都使用对照本坐标, 其资源仅包含这条增补.
    layer = booklet.new_page(width=WIDTH, height=HEIGHT)
    booklet.xref_set_key(layer.xref, "Resources", f"<< /XObject << /Item {children[0]} 0 R >> >>")
    stream = booklet.get_new_xref()
    booklet.update_object(stream, "<<>>")
    booklet.update_stream(stream, b"q /Item Do Q")
    layer.set_contents(stream)
    return layer.number


def prepare_layers(notes, proofs, solutions):
    layers = {}
    for card in read_layout("cards"):
        key = card["id"]
        booklet = notes if key.startswith("N") else proofs
        layers[key] = (booklet, unpack_layer(booklet, card["page"], card["clip"]))
    # 各分册第1页用于独立阅读, 不进入本地对照本.
    for number in range(2, len(solutions) + 1):
        index = unpack_layer(solutions, number, (0, 0, WIDTH, HEIGHT))
        layers[number] = (solutions, index)
    return layers


def place_part(page, sources, cache, part):
    side, number = part[:2]
    source = sources[side]
    index = number - 1
    bounds = source[index].rect
    center = WIDTH * (0.25 if side == 0 else 0.75)
    if len(part) == 2:
        # 封面按原书的整页宽高比居中放置.
        w = min(WIDTH / 2 - 8, (HEIGHT - 21) * bounds.width / bounds.height)
        h = w * bounds.height / bounds.width
        target = pdf.Rect(center - w / 2, (HEIGHT - h) / 2, center + w / 2, (HEIGHT + h) / 2)
        page.show_pdf_page(target, source, index)
        return

    top, bottom, y, scale, keep = part[2:7]
    area = pdf.Rect(40, top, bounds.width - 40, bottom)
    half = (bounds.width / 2 - 40) * scale
    target = pdf.Rect(center - half, y, center + half, y + (bottom - top) * scale)
    # 部分数学符号和图形跨过裁切线. 这些片段只限显示范围, 不清除边界对象.
    if not keep:
        index = part[7]
        source = cache
    page.show_pdf_page(target, source, index, clip=area)


def add_navigation(doc, contents):
    for index, links in enumerate(read_layout("links")):
        page = doc[index]
        for row in links:
            link = {"from": pdf.Rect(row[:4])}
            if len(row) == 5:
                link.update(kind=pdf.LINK_URI, uri=row[4])
            else:
                link.update(kind=pdf.LINK_GOTO, page=row[4] - 1, to=pdf.Point(*row[5:]), zoom=0)
            page.insert_link(link)
    bookmarks = []
    for level, label, number, x, y in contents:
        action = dict(kind=pdf.LINK_GOTO, page=number - 1, to=pdf.Point(x, y), zoom=0)
        bookmarks.append([level, label, number, action])
    doc.set_toc(bookmarks, collapse=1)
    doc.set_metadata({
        "title": "Hatcher 代数拓扑 · 中英对照 · 增注与习题解答",
        "subject": "Allen Hatcher 原著, Mitaka 中文翻译. Claude增补, OpenAI Codex参与校订和整理.",
        "creator": "Hatcher AT Companion",
        "producer": "PyMuPDF 1.28.2 / MuPDF (AGPL-3.0)",
        "keywords": "原书与译本按各自权利条件使用. 仅项目原创增补采用 CC BY-SA 4.0. "
                    "https://github.com/HlG4399/hatcher-at-companion",
    })
    catalog = doc.pdf_catalog()
    doc.xref_set_key(catalog, "PageLayout", "/OneColumn")
    doc.xref_set_key(catalog, "OpenAction", f"[{doc.page_xref(0)} 0 R /Fit]")
    doc.xref_set_key(catalog, "ViewerPreferences", "<</DisplayDocTitle true>>")


def compose(paths, destination):
    sources = [pdf.open(path) for path in paths]
    ui = pdf.open(ROOT / "layout" / "navigation.pdf")
    notes = pdf.open(ROOT / "supplements" / "notes.pdf")
    proofs = pdf.open(ROOT / "supplements" / "proofs.pdf")
    solutions = pdf.open(ROOT / "supplements" / "solutions.pdf")
    entries = read_layout("pages")
    print("正在整理原书片段和增补内容.", flush=True)
    anchors = read_layout("anchors")
    labels, contents = make_contents(sources, anchors, read_layout("bookmarks"))
    fill_headers(ui, labels)
    fill_passages(solutions, sources[1], anchors["passages"])
    cache = prepare_clips(entries, sources)
    layers = prepare_layers(notes, proofs, solutions)
    result = pdf.open()
    for number, entry in enumerate(entries, 1):
        page = result.new_page(width=WIDTH, height=HEIGHT)
        if "solutions" in entry:
            page.show_pdf_page(page.rect, *layers[entry["solutions"]])
        else:
            for part in entry["parts"]:
                place_part(page, sources, cache, part)
            page.show_pdf_page(page.rect, ui, entry["spread"] - 1)
            for key in entry["cards"]:
                page.show_pdf_page(page.rect, *layers[key])
        if number % 100 == 0 or number == PAGES:
            print(f"已排版 {number}/{PAGES} 页.", flush=True)
    print("正在写入书签和链接.", flush=True)
    add_navigation(result, contents)
    result.save(destination, garbage=3, deflate=True, deflate_fonts=True,
                use_objstms=1, compression_effort=3)
    for doc in [result, cache, ui, notes, proofs, solutions, *sources]:
        doc.close()


def verify_output(path):
    with pdf.open(path) as doc:
        counts = (len(doc), len(doc.get_toc()), sum(len(p.get_links()) for p in doc))
        if counts != (PAGES, BOOKMARKS, LINKS):
            fail(f"输出检查未通过. 实际页数, 书签数, 链接数为 {counts}.")
    print(f"检查通过. 共{PAGES}页, {BOOKMARKS}个书签, {LINKS}个链接.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--english", type=Path, default=ENGLISH, help="英文原著PDF路径.")
    parser.add_argument("--chinese", type=Path, default=CHINESE, help="中文译本PDF路径.")
    parser.add_argument("-o", "--output", type=Path, default=OUTPUT, help="输出PDF路径. 不覆盖已有文件.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="检查项目和两份原书, 不生成对照本.")
    mode.add_argument("--check-assets", action="store_true", help="仅检查项目数据, 无需原书.")
    args = parser.parse_args()
    if sys.version_info < (3, 11) or pdf.__version__ != "1.28.2":
        fail("请使用Python 3.11或更高版本, 并运行 python -m pip install -r requirements.txt.")
    check_assets()
    if args.check_assets:
        return
    paths = (args.english.expanduser(), args.chinese.expanduser())
    check_sources(paths)
    if args.check:
        return
    output = args.output.expanduser()
    if output.suffix.lower() != ".pdf":
        fail("输出文件名须以.pdf结尾.")
    if output.exists() or output.is_symlink():
        fail("输出路径已有文件. 请用 --output 指定新文件名.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".hatcher-", dir=output.parent) as temp:
        candidate = Path(temp) / "preview.pdf"
        compose(paths, candidate)
        verify_output(candidate)
        with candidate.open("rb") as source, output.open("xb") as target:
            shutil.copyfileobj(source, target)
    print(f"已生成 {output.resolve()}")


if __name__ == "__main__":
    main()
