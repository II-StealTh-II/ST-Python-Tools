"""pymupdf로 PDF 페이지를 PNG로 저장하는 변환 로직 (Qt 의존 없음)."""

from collections.abc import Callable
from pathlib import Path

import pymupdf

DEFAULT_DPI = 200
DPI_CHOICES = (100, 150, 200, 300, 400)


def page_count(pdf_path: Path) -> int:
    with pymupdf.open(pdf_path) as doc:
        return doc.page_count


def output_dir_for(pdf_path: Path, output_root: Path | None) -> Path:
    """출력 폴더: 지정 폴더가 없으면 PDF 옆에 '<파일명>_png'."""
    return (output_root or pdf_path.parent) / f"{pdf_path.stem}_png"


def convert(
    pdf_path: Path,
    dpi: int,
    output_root: Path | None,
    on_page: Callable[[], bool],
) -> Path:
    """페이지마다 PNG를 저장하고 출력 폴더를 돌려준다.

    on_page는 페이지 하나를 저장할 때마다 호출되며, False를 돌려주면 변환을 멈춘다.
    """
    out_dir = output_dir_for(pdf_path, output_root)
    out_dir.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(pdf_path) as doc:
        digits = len(str(doc.page_count))
        for page in doc:
            name = f"{pdf_path.stem}_{page.number + 1:0{digits}d}.png"
            page.get_pixmap(dpi=dpi).save(out_dir / name)
            if not on_page():
                break
    return out_dir
