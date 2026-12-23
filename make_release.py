# SPDX-License-Identifier: AGPL-3.0-only
"""从固定清单打包本地项目. 不收集输入目录或生成目录中的PDF."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from merge import ROOT, check_assets, fail

FILES = (
    ".gitattributes",
    ".gitignore",
    "LICENSE",
    "LICENSE-CONTENT",
    "README.md",
    "INDEX.md",
    "NOTICE.md",
    "assets.sha256",
    "merge.py",
    "local_material.py",
    "test_project.py",
    "make_release.py",
    "requirements.txt",
    "input/.gitkeep",
    "layout/README.md",
    "layout/anchors.json",
    "layout/bookmarks.json",
    "layout/cards.json",
    "layout/exercises.json",
    "layout/links.json",
    "layout/pages.json",
    "layout/navigation.pdf",
    "supplements/notes.pdf",
    "supplements/proofs.pdf",
    "supplements/solutions.pdf",
)
NAME = "hatcher-at-companion"


def make_release(destination: Path):
    check_assets()
    if destination.exists() or destination.is_symlink():
        fail("压缩包已存在. 请先移走旧压缩包.")
    for name in FILES:
        path = ROOT / name
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(ROOT):
            fail(f"发布清单中的文件缺失或路径异常. 请检查 {name}.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(destination, "x", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for name in FILES:
            archive.write(ROOT / name, f"{NAME}/{name}")
    with ZipFile(destination) as archive:
        if archive.testzip() is not None or len(archive.namelist()) != len(FILES):
            fail("压缩包校验失败.")
    print(f"已打包{len(FILES)}个文件. 保存位置为 {destination}.")


if __name__ == "__main__":
    make_release(ROOT / "build" / f"{NAME}.zip")
