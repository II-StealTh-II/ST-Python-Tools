"""파일 하나를 고른 포맷으로 변환하거나, 여러 파일을 PDF 하나로 합친다 (Qt와 무관)."""

import shutil
from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from image_converter.model import formats, pdf_document
from image_converter.model.formats import OutputFormat
from image_converter.model.ico_writer import DEFAULT_SIZES, save_ico
from image_converter.model.image_reader import is_animated, normalize, open_image
from image_converter.model.image_writer import save_image, save_lossless
from image_converter.model.output import OutputSettings

DPI_CHOICES = (100, 150, 200, 300, 400)
DEFAULT_DPI = 200
DEFAULT_QUALITY = 85


class Cancelled(Exception):
    """사용자가 변환을 취소함. on_step이 던진다."""


@dataclass(frozen=True)
class Options:
    format: OutputFormat
    output: OutputSettings = OutputSettings()
    dpi: int = DEFAULT_DPI
    quality: int = DEFAULT_QUALITY
    lossless: bool = False  # 무손실을 지원하는 포맷에만 적용된다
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


def result_name(source: Path, options: Options, number: str, merge: bool = False) -> str:
    """만들어질 파일(PDF를 이미지로 바꿀 때는 폴더)의 이름."""
    base = options.output.base_name(source, number)
    if merge:
        return f"{base}_합본{formats.PDF_SUFFIX}"
    if is_pdf(source) and options.format is not formats.PDF:
        return f"{base}_{options.format.name.lower()}"
    return f"{base}{options.format.suffix}"


def _available(path: Path) -> Path:
    """원본이나 기존 파일을 덮어쓰지 않도록, 이름이 겹치면 ' (2)'처럼 번호를 붙인다."""
    candidate, number = path, 2
    while candidate.exists():
        candidate = path.with_name(f"{path.stem} ({number}){path.suffix}")
        number += 1
    return candidate


def _output_folder(source: Path, options: Options) -> Path:
    folder = options.output.folder_for(source)
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _save(image: Image.Image, target: Path, options: Options, dpi: int | None) -> None:
    if options.format is formats.ICO:
        save_ico(image, target, options.ico_sizes)
    elif options.lossless and options.format.lossless:
        save_lossless(image, target, options.format)
    else:
        save_image(image, target, options.format, options.quality, dpi)


def _convert_pdf(source: Path, options: Options, number: str, on_step: Callable[[], None]) -> Result:
    fmt = options.format
    with closing(pdf_document.open_pdf(source)) as doc:
        folder = _available(_output_folder(source, options) / result_name(source, options, number))
        folder.mkdir()
        base = options.output.base_name(source, number)
        digits = len(str(len(doc)))
        for number, image in enumerate(pdf_document.render_pages(doc, options.dpi), start=1):
            target = folder / f"{base}_{number:0{digits}d}{fmt.suffix}"
            _save(image, target, options, options.dpi)
            on_step()
        return Result(folder, f"{len(doc)}페이지")


def _convert_image(source: Path, options: Options, number: str) -> Result:
    fmt = options.format
    target = _available(_output_folder(source, options) / result_name(source, options, number))
    if fmt is formats.PDF:
        with pdf_document.PdfBuilder(options.lossless) as builder:
            builder.add_image(source)
            builder.save(target)
        return Result(target)
    with open_image(source) as opened:
        animated = is_animated(opened)
        image = normalize(opened)
    _save(image, target, options, dpi=None)
    return Result(target, "첫 프레임만 저장" if animated else "")


def convert(source: Path, options: Options, on_step: Callable[[], None], number: str = "1") -> Result:
    """number는 이름 규칙의 {번호}에 들어갈 값이다.

    on_step은 진행 단위 하나가 끝날 때마다 호출되며, Cancelled를 던지면 멈춘다.
    """
    if is_pdf(source):
        if options.format is formats.PDF:  # 다시 만들면 책갈피 등을 잃으므로 그대로 복사한다
            target = _available(_output_folder(source, options) / result_name(source, options, number))
            return Result(shutil.copy2(source, target), "그대로 복사")
        return _convert_pdf(source, options, number, on_step)
    return _convert_image(source, options, number)


def merge_to_pdf(sources: list[Path], options: Options, on_step: Callable[[], None]) -> Result:
    """목록 순서대로 PDF 하나에 담는다. 하나라도 읽지 못하면 아무것도 저장하지 않는다."""
    with pdf_document.PdfBuilder(options.lossless) as builder:
        for source in sources:
            try:
                if is_pdf(source):
                    builder.add_pdf(source)
                else:
                    builder.add_image(source)
            except Exception as e:
                raise ValueError(f"{source.name}: {e}") from e
            on_step()
        target = _available(_output_folder(sources[0], options) / result_name(sources[0], options, "1", merge=True))
        builder.save(target)
    return Result(target, f"파일 {len(sources)}개")
