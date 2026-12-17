"""PNG·JPG·WebP·AVIF·HEIC 저장."""

import os
from pathlib import Path

import numpy as np
from imagecodecs._avif import avif_encode  # 패키지 전체를 불러오면 쓰지 않는 코덱까지 exe에 담긴다
from PIL import Image

from image_converter.model import formats
from image_converter.model.formats import OutputFormat
from image_converter.model.image_reader import flatten


def save_lossless(image: Image.Image, target: Path, fmt: OutputFormat) -> None:
    """손실 포맷을 픽셀 값이 하나도 바뀌지 않게 저장한다."""
    if fmt is formats.WEBP:
        image.save(target, lossless=True, exact=True)  # exact: 완전히 투명한 곳의 색도 유지
    elif fmt is formats.HEIC:
        # 색 정보를 줄이지 않고(4:4:4), YUV로 바꾸지 않은 RGB 그대로(matrix 0) 저장한다
        image.save(target, quality=-1, chroma=444, matrix_coefficients=0)
    elif fmt is formats.AVIF:
        # Pillow의 AVIF는 항상 YUV로 바꿔 품질 100에서도 오차가 남는다. level을 정하지 않으면 무손실이다
        target.write_bytes(avif_encode(np.asarray(image), numthreads=os.cpu_count()))
    else:
        raise ValueError(f"{fmt.name}는 무손실 저장을 지원하지 않습니다")


def save_image(image: Image.Image, target: Path, fmt: OutputFormat, quality: int, dpi: int | None) -> None:
    """dpi는 PDF를 그린 해상도를 기록할 때만 넘긴다."""
    options: dict = {"dpi": (dpi, dpi)} if dpi and fmt in (formats.PNG, formats.JPG) else {}
    if fmt.quality:
        options["quality"] = quality
    if not fmt.alpha:
        image = flatten(image)
    image.save(target, **options)
