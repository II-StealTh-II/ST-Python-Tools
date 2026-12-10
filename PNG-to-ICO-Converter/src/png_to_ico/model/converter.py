"""PNG → 다중 해상도 ICO 변환 로직 (Qt와 무관)."""

import io
import struct
from collections.abc import Iterable
from pathlib import Path

from PIL import Image

# 고를 수 있는 크기. Windows 탐색기·작업 표시줄·바로가기가 쓰는 크기와 고해상도용 512
AVAILABLE_SIZES = (16, 20, 24, 32, 40, 48, 64, 96, 128, 256, 512)
DEFAULT_SIZES = (16, 20, 24, 32, 40, 48, 64, 96, 128, 256)
INPUT_SUFFIXES = (".png",)


def output_path(source: Path, output_root: Path | None) -> Path:
    """결과 ICO 경로: 기본은 원본과 같은 폴더의 <파일명>.ico."""
    return (output_root or source.parent) / f"{source.stem}.ico"


def _square(image: Image.Image) -> Image.Image:
    """정사각형이 아니면 늘리지 않고 투명 여백을 넣어 가운데에 둔다."""
    width, height = image.size
    if width == height:
        return image
    side = max(width, height)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(image, ((side - width) // 2, (side - height) // 2))
    return canvas


def _png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def _write_ico(entries: list[tuple[int, bytes]], target: Path) -> None:
    """PNG 압축 항목으로 ICO를 쓴다 (Windows Vista 이상).

    Pillow는 256px보다 큰 크기를 저장하지 않으므로 직접 쓴다.
    크기 칸은 1바이트라 256 이상은 0으로 적고, 실제 크기는 PNG 안에 들어 있다.
    """
    header = struct.pack("<HHH", 0, 1, len(entries))
    offset = 6 + 16 * len(entries)
    directory, blobs = b"", b""
    for size, blob in entries:
        dim = 0 if size >= 256 else size
        directory += struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(blob), offset)
        offset += len(blob)
        blobs += blob
    target.write_bytes(header + directory + blobs)


def convert(source: Path, output_root: Path | None, sizes: Iterable[int]) -> Path:
    """고른 크기마다 LANCZOS로 따로 축소해 하나의 ICO로 저장한다. 같은 이름은 덮어쓴다."""
    target = output_path(source, output_root)
    with Image.open(source) as opened:
        base = _square(opened.convert("RGBA"))
    entries = [
        (s, _png_bytes(base.resize((s, s), Image.Resampling.LANCZOS)))
        for s in sorted(set(sizes), reverse=True)
    ]
    _write_ico(entries, target)
    return target
