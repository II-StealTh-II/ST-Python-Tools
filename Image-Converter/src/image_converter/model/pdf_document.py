"""PDF 읽기(페이지를 이미지로 그리기)와 쓰기(이미지·PDF를 페이지로 담기)."""

import io
from pathlib import Path

import pymupdf
from PIL import Image

from image_converter.model.image_reader import normalize, open_image

A4_LONG_SIDE = 842  # pt
SCREEN_DPI = 96
LOSSY_FORMATS = ("JPEG", "MPO", "WEBP", "AVIF", "HEIF")
EMBED_JPEG_QUALITY = 95
EXIF_ORIENTATION = 0x0112


def open_pdf(path: Path) -> pymupdf.Document:
    doc = pymupdf.open(path)
    if doc.needs_pass:
        doc.close()
        raise ValueError("암호가 걸린 PDF는 변환할 수 없습니다")
    return doc


def page_count(path: Path) -> int:
    with open_pdf(path) as doc:
        return doc.page_count


def render_page(page: pymupdf.Page, dpi: int) -> Image.Image:
    pixmap = page.get_pixmap(dpi=dpi, colorspace=pymupdf.csRGB, alpha=False)
    return Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)


def _embeddable(path: Path, lossless: bool) -> tuple[bytes, tuple[int, int]]:
    """PDF에 넣을 이미지 데이터와 크기. 그대로 쓸 수 있는 JPG는 다시 압축하지 않는다."""
    with open_image(path) as opened:
        source_format = opened.format
        if (
            source_format == "JPEG"
            and opened.mode in ("RGB", "L")
            and opened.getexif().get(EXIF_ORIENTATION, 1) == 1
        ):
            return path.read_bytes(), opened.size
        image = normalize(opened)
    buffer = io.BytesIO()
    if not lossless and source_format in LOSSY_FORMATS and image.mode == "RGB":
        image.save(buffer, format="JPEG", quality=EMBED_JPEG_QUALITY)
    else:
        image.save(buffer, format="PNG")
    return buffer.getvalue(), image.size


class PdfBuilder:
    """이미지와 PDF를 차례로 담아 PDF 하나로 저장한다."""

    def __init__(self, lossless: bool) -> None:
        self._lossless = lossless
        self._doc = pymupdf.open()

    def __enter__(self) -> "PdfBuilder":
        return self

    def __exit__(self, *_: object) -> None:
        self._doc.close()

    def add_image(self, path: Path) -> None:
        """이미지 비율 그대로 한 페이지를 만든다. 긴 변은 A4를 넘지 않는다."""
        data, (width, height) = _embeddable(path, self._lossless)
        scale = min(72 / SCREEN_DPI, A4_LONG_SIDE / max(width, height))
        page = self._doc.new_page(width=width * scale, height=height * scale)
        page.insert_image(page.rect, stream=data)

    def add_pdf(self, path: Path) -> None:
        with open_pdf(path) as source:
            self._doc.insert_pdf(source)

    def save(self, target: Path) -> None:
        self._doc.save(target, garbage=3, deflate=True)
