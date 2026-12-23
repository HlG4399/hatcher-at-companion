# SPDX-License-Identifier: AGPL-3.0-only
"""从读者指定的本地PDF读取标题和引文. 所有排版操作仅作用于内存副本."""

import re
import unicodedata

import pymupdf as pdf


def english_contents(document):
    # 指定底本没有书签. 只读取印刷目录所在的三个物理页.
    raw = " ".join(document[n].get_text() for n in (2, 3, 4))
    raw = raw.replace("¨u", "ü").replace("´e", "é").replace("∆", "Δ-")
    raw = raw.replace("H–", "H-")
    raw = re.sub(r"(?<=[a-z])-(?=[A-Z])(?!Open\b)", "–", raw)
    return " ".join(unicodedata.normalize("NFKC", raw).split())


def section_labels(level, heading, english):
    """将中文书签的编号与标题分开, 按页眉和目录的两种间距排版."""
    prefix, _, chinese = heading.partition(" ")
    if not re.fullmatch(r"[A-D]|\d+(?:\.(?:\d+|[A-Z]))*", prefix):
        prefix, chinese = "", heading
    en_head, zh_head, zh_bookmark = english, chinese, chinese
    if prefix:
        label = prefix
        if level == 1:
            label = f"第{prefix}章" if prefix.isdigit() else f"附录{prefix}"
            en_head = ("Chapter " if prefix.isdigit() else "Appendix ") + prefix + "   " + english
        else:
            en_head = prefix + "    " + english
        zh_head = label + "    " + chinese
        zh_bookmark = label + "   " + chinese
    return {
        "en": english, "zh": chinese, "left": en_head, "right": zh_head,
        "group": zh_bookmark, "title": zh_bookmark + "   /   " + english,
    }


def make_contents(sources, anchors, extra):
    text = english_contents(sources[0])
    toc = sources[1].get_toc()
    if len(toc) != len(anchors["sections"]) + 3:
        raise ValueError("本地译本目录与排版定位表不匹配.")
    labels = {}
    slots = {}
    for index, (start, count, slot, target) in enumerate(anchors["sections"], 3):
        level, heading, _ = toc[index]
        local = section_labels(level, heading, text[start:start + count])
        labels[index] = local
        slots[slot] = [level, local["title"], target, 72.0, 0.0]
    for slot, (level, title, target, x, y) in extra:
        if isinstance(title, int):
            title = labels[title]["group"]
        if slot in slots:
            raise ValueError("书签位置重复.")
        slots[slot] = [level, title, target, x, y]
    bookmarks = [slots[n] for n in range(len(slots))]
    return labels, bookmarks


def fill_headers(ui, labels):
    # 页眉和导读文字使用导航层已经内嵌的字体. 不读取或安装系统字体.
    fonts = {
        tag: pdf.Font(fontbuffer=ui.extract_font(xref)[-1])
        for xref, extension, _, _, tag, *_ in ui[1].get_fonts()
        if extension == "ttf"
    }
    for page in ui:
        for ref in page.get_contents():
            stream = ui.xref_stream(ref)
            if not stream.startswith(b"%AT-title "):
                continue
            marker, body = stream.split(b"\n", 1)
            _, role, index, tag = marker.decode("ascii").split()
            title = labels[int(index)][role]
            codes = [fonts[tag].has_glyph(ord(c)) for c in title]
            if 0 in codes or body.count(b"[]TJ") != 1:
                raise ValueError("标题字符或导航模板不匹配.")
            data = "".join(f"{cid:04x}" for cid in codes).encode("ascii")
            ui.update_stream(ref, body.replace(b"[]TJ", b"[<" + data + b">]TJ"))


def fill_passages(solutions, chinese, passages):
    """对照本沿用指定译本中的术语表述. 独立分册保留自拟文字."""
    # 指定译本和题解使用Adobe-GB1字形编号. 此处仅替换等宽汉字,
    # 保留原排版的字距、公式和换行. 定位数据只适用于校验通过的分册.
    cmap = pdf.mupdf.pdf_load_system_cmap("UniGB-UTF16-H")
    for item in passages:
        page = solutions[item["page"] - 1]
        forms = page.get_xobjects()
        outer = next(ref for ref, name, parent, _ in forms if not parent and name == "fzFrm0")
        ref = next(ref for ref, name, parent, _ in forms if parent == outer and name == "fullpage")
        stream = bytearray(solutions.xref_stream(ref))
        original = "".join(chinese[item["source"] - 1].get_text().split())
        for start, count, positions in item["ranges"]:
            part = original[start:start + count]
            if len(part) != len(positions) or not re.fullmatch(r"[\u3400-\u9fff]+", part):
                raise ValueError("译本用语与定位表不匹配.")
            for offset, char in zip(positions, part, strict=True):
                cid = pdf.mupdf.pdf_lookup_cmap(cmap, ord(char))
                if not 0 < cid < 65536 or not re.fullmatch(rb"[0-9a-f]{4}", stream[offset:offset + 4]):
                    raise ValueError("题解的字形位置不匹配.")
                stream[offset:offset + 4] = f"{cid:04x}".encode("ascii")
        solutions.update_stream(ref, bytes(stream))
