"""PDF 읽기(페이지를 이미지로 그리기)와 쓰기(이미지·PDF를 페이지로 담기)."""

import io
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pypdfium2 as pdfium
import pypdfium2.raw as pdfium_c
from PIL import Image

from image_converter.model.image_reader import is_srgb, normalize, open_image

POINTS_PER_INCH = 72
A4_LONG_SIDE = 842  # pt
SCREEN_DPI = 96
LOSSY_FORMATS = ("JPEG", "MPO", "WEBP", "AVIF", "HEIF")
EMBED_JPEG_QUALITY = 95
EXIF_ORIENTATION = 0x0112


def open_pdf(path: Path) -> pdfium.PdfDocument:
    try:
        return pdfium.PdfDocument(path)
    except pdfium.PdfiumError as e:
        if e.err_code == pdfium_c.FPDF_ERR_PASSWORD:
            raise ValueError("암호가 걸린 PDF는 변환할 수 없습니다") from e
        raise ValueError("PDF를 읽을 수 없습니다 (손상되었거나 지원하지 않는 형식)") from e


def page_count(path: Path) -> int:
    with closing(open_pdf(path)) as doc:
        return len(doc)


def render_pages(doc: pdfium.PdfDocument, dpi: int) -> Iterator[Image.Image]:
    doc.init_forms()  # 양식 칸에 입력된 값도 그린다
    for index in range(len(doc)):
        with closing(doc[index]) as page, closing(page.render(scale=dpi / POINTS_PER_INCH)) as bitmap:
            yield bitmap.to_pil().convert("RGB")


def _embeddable(path: Path, lossless: bool) -> tuple[bytes | Image.Image, tuple[int, int]]:
    """PDF에 넣을 JPG 데이터(또는 무손실로 담을 이미지)와 크기. 그대로 쓸 수 있는 JPG는 다시 압축하지 않는다."""
    with open_image(path) as opened:
        source_format = opened.format
        if (
            source_format == "JPEG"
            and opened.mode in ("RGB", "L")
            and opened.getexif().get(EXIF_ORIENTATION, 1) == 1
            and is_srgb(opened)  # PDF에 담으면 JPG 안의 색 프로필은 무시된다
        ):
            return path.read_bytes(), opened.size
        image = normalize(opened)
    if lossless or source_format not in LOSSY_FORMATS or image.mode != "RGB":
        return image, image.size
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=EMBED_JPEG_QUALITY)
    return buffer.getvalue(), image.size


def _flatten_forms(doc: pdfium.PdfDocument) -> None:
    """양식 정보는 다른 문서로 옮겨지지 않으므로, 입력된 값이 사라지지 않게 페이지 내용으로 고정한다."""
    doc.init_forms()
    for index in range(len(doc)):
        with closing(doc[index]) as page:
            try:
                page.flatten()
            except pdfium.PdfiumError as e:
                raise ValueError(f"{index + 1}페이지의 양식을 처리할 수 없습니다") from e


class PdfBuilder:
    """이미지와 PDF를 차례로 담아 PDF 하나로 저장한다."""

    def __init__(self, lossless: bool) -> None:
        self._lossless = lossless
        self._doc = pdfium.PdfDocument.new()

    def __enter__(self) -> "PdfBuilder":
        return self

    def __exit__(self, *_: object) -> None:
        self._doc.close()

    def add_image(self, path: Path) -> None:
        """이미지 비율 그대로 한 페이지를 만든다. 긴 변은 A4를 넘지 않는다."""
        data, size = _embeddable(path, self._lossless)
        scale = min(POINTS_PER_INCH / SCREEN_DPI, A4_LONG_SIDE / max(size))
        width, height = (side * scale for side in size)
        with closing(self._doc.new_page(width, height)) as page:
            image = pdfium.PdfImage.new(self._doc)
            if isinstance(data, bytes):
                image.load_jpeg(io.BytesIO(data), pages=[page], inline=True)
            else:
                with closing(pdfium.PdfBitmap.from_pil(data)) as bitmap:
                    image.set_bitmap(bitmap, pages=[page])
            image.set_matrix(pdfium.PdfMatrix().scale(width, height))
            page.insert_obj(image)
            page.gen_content()

    def add_pdf(self, path: Path) -> None:
        with closing(open_pdf(path)) as source:
            if source.get_formtype() != pdfium_c.FORMTYPE_NONE:
                _flatten_forms(source)
            self._doc.import_pages(source)

    def save(self, target: Path) -> None:
        self._doc.save(target)
