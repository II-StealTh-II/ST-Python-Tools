"""PNG·JPG·WebP·AVIF·HEIC 저장."""

from pathlib import Path

from PIL import Image

from image_converter.model import formats
from image_converter.model.formats import OutputFormat
from image_converter.model.image_reader import flatten


def save_image(image: Image.Image, target: Path, fmt: OutputFormat, quality: int, dpi: int | None) -> None:
    """dpi는 PDF를 그린 해상도를 기록할 때만 넘긴다."""
    options: dict = {"dpi": (dpi, dpi)} if dpi and fmt in (formats.PNG, formats.JPG) else {}
    if fmt.quality:
        options["quality"] = quality
    if not fmt.alpha:
        image = flatten(image)
    image.save(target, **options)
