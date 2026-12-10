"""PNG → 다중 해상도 ICO 변환 로직 (Qt와 무관)."""

from pathlib import Path

from PIL import Image

# Windows 탐색기·작업 표시줄·바로가기가 쓰는 크기들 (큰 것부터)
ICON_SIZES = (256, 128, 96, 64, 48, 40, 32, 24, 20, 16)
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


def convert(source: Path, output_root: Path | None) -> Path:
    """각 크기를 LANCZOS로 따로 축소해 하나의 ICO로 저장한다. 같은 이름은 덮어쓴다."""
    target = output_path(source, output_root)
    with Image.open(source) as opened:
        base = _square(opened.convert("RGBA"))
    images = [base.resize((s, s), Image.Resampling.LANCZOS) for s in ICON_SIZES]
    images[0].save(
        target,
        format="ICO",
        sizes=[(s, s) for s in ICON_SIZES],
        append_images=images[1:],
    )
    return target
