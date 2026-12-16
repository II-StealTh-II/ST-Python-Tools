"""입력·출력 포맷 정의."""

from dataclasses import dataclass
from pathlib import Path

PDF_SUFFIX = ".pdf"
IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".jfif", ".webp", ".avif", ".heic", ".heif", ".ico")
INPUT_SUFFIXES = (*IMAGE_SUFFIXES, PDF_SUFFIX)


@dataclass(frozen=True)
class OutputFormat:
    name: str
    suffix: str
    sources: tuple[str, ...]  # 같은 포맷으로 보는 입력 확장자
    alpha: bool = True  # 투명을 저장할 수 있는가
    quality: bool = False  # 품질 설정을 쓰는가


PNG = OutputFormat("PNG", ".png", (".png",))
JPG = OutputFormat("JPG", ".jpg", (".jpg", ".jpeg", ".jfif"), alpha=False, quality=True)
WEBP = OutputFormat("WebP", ".webp", (".webp",), quality=True)
AVIF = OutputFormat("AVIF", ".avif", (".avif",), quality=True)
HEIC = OutputFormat("HEIC", ".heic", (".heic", ".heif"), quality=True)
ICO = OutputFormat("ICO", ".ico", (".ico",))
PDF = OutputFormat("PDF", PDF_SUFFIX, (PDF_SUFFIX,))

OUTPUT_FORMATS = (PNG, JPG, WEBP, AVIF, HEIC, ICO, PDF)


def is_same_format(source: Path, fmt: OutputFormat) -> bool:
    return source.suffix.lower() in fmt.sources
