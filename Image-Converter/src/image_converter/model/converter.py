"""파일 하나를 고른 포맷으로 변환하거나, 여러 파일을 PDF 하나로 합친다 (Qt와 무관)."""

import shutil
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from image_converter.model import formats, pdf_document
from image_converter.model.formats import OutputFormat
from image_converter.model.ico_writer import DEFAULT_SIZES, save_ico
from image_converter.model.image_reader import is_animated, normalize, open_image, read_animation
from image_converter.model.image_writer import save_animation, save_still

DPI_CHOICES = (100, 150, 200, 300, 400)
DEFAULT_DPI = 200
DEFAULT_QUALITY = 85


class Cancelled(Exception):
    """사용자가 변환을 취소함. on_step이 던진다."""


@dataclass(frozen=True)
class Options:
    format: OutputFormat
    output_root: Path | None = None  # None이면 원본과 같은 폴더
    dpi: int = DEFAULT_DPI
    quality: int = DEFAULT_QUALITY
    ico_sizes: tuple[int, ...] = DEFAULT_SIZES


@dataclass(frozen=True)
class Result:
    path: Path  # 만들어진 파일, 또는 페이지 이미지를 담은 폴더
    note: str = ""

    @property
    def folder(self) -> Path:
        return self.path if self.path.is_dir() else self.path.parent


def is_pdf(path: Path) -> bool:
    return path.suffix.lower() == formats.PDF_SUFFIX


def step_count(path: Path, fmt: OutputFormat) -> int:
    """진행률 단위: PDF를 이미지로 바꿀 때는 페이지 수, 나머지는 1."""
    return pdf_document.page_count(path) if is_pdf(path) and fmt is not formats.PDF else 1


def _available(path: Path) -> Path:
    """원본이나 기존 파일을 덮어쓰지 않도록, 이름이 겹치면 ' (2)'처럼 번호를 붙인다."""
    candidate, number = path, 2
    while candidate.exists():
        candidate = path.with_name(f"{path.stem} ({number}){path.suffix}")
        number += 1
    return candidate


def _output_folder(source: Path, options: Options) -> Path:
    folder = options.output_root or source.parent
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _convert_pdf(source: Path, options: Options, on_step: Callable[[], None]) -> Result:
    fmt = options.format
    with pdf_document.open_pdf(source) as doc:
        folder = _available(_output_folder(source, options) / f"{source.stem}_{fmt.name.lower()}")
        folder.mkdir()
        digits = len(str(doc.page_count))
        for page in doc:
            image = pdf_document.render_page(page, options.dpi)
            target = folder / f"{source.stem}_{page.number + 1:0{digits}d}{fmt.suffix}"
            if fmt is formats.ICO:
                save_ico(image, target, options.ico_sizes)
            else:
                save_still(image, target, fmt, options.quality, options.dpi)
            on_step()
        return Result(folder, f"{doc.page_count}페이지")


def _convert_image(source: Path, options: Options) -> Result:
    fmt = options.format
    target = _available(_output_folder(source, options) / f"{source.stem}{fmt.suffix}")
    if fmt is formats.PDF:
        with pdf_document.PdfBuilder() as builder:
            builder.add_image(source)
            builder.save(target)
        return Result(target)
    with open_image(source) as opened:
        animated = is_animated(opened)
        if animated and fmt.animated:
            animation = read_animation(opened)
            save_animation(animation, target, fmt, options.quality)
            return Result(target, f"{len(animation.frames)}프레임")
        image = normalize(opened)
    if fmt is formats.ICO:
        save_ico(image, target, options.ico_sizes)
    else:
        save_still(image, target, fmt, options.quality, dpi=None)
    return Result(target, "첫 프레임만 저장" if animated else "")


def convert(source: Path, options: Options, on_step: Callable[[], None]) -> Result:
    """on_step은 진행 단위 하나가 끝날 때마다 호출되며, Cancelled를 던지면 멈춘다."""
    if is_pdf(source):
        if options.format is formats.PDF:  # 다시 만들면 책갈피 등을 잃으므로 그대로 복사한다
            target = _available(_output_folder(source, options) / source.name)
            return Result(shutil.copy2(source, target), "그대로 복사")
        return _convert_pdf(source, options, on_step)
    return _convert_image(source, options)


def merge_to_pdf(sources: list[Path], options: Options, on_step: Callable[[], None]) -> Result:
    """목록 순서대로 PDF 하나에 담는다. 하나라도 읽지 못하면 아무것도 저장하지 않는다."""
    with pdf_document.PdfBuilder() as builder:
        for source in sources:
            try:
                if is_pdf(source):
                    builder.add_pdf(source)
                else:
                    builder.add_image(source)
            except Exception as e:
                raise ValueError(f"{source.name}: {e}") from e
            on_step()
        target = _available(_output_folder(sources[0], options) / f"{sources[0].stem}_합본.pdf")
        builder.save(target)
    return Result(target, f"파일 {len(sources)}개")
