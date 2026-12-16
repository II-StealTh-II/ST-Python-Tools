"""입력·출력 포맷 정의."""

from dataclasses import dataclass
from pathlib import Path

PDF_SUFFIX = ".pdf"
IMAGE_SUFFIXES = (
    ".png", ".apng", ".jpg", ".jpeg", ".jfif", ".webp", ".avif", ".heic", ".heif", ".gif", ".bmp", ".ico",
)
INPUT_SUFFIXES = (*IMAGE_SUFFIXES, PDF_SUFFIX)


@dataclass(frozen=True)
class OutputFormat:
    name: str
    suffix: str
    sources: tuple[str, ...]  # 같은 포맷으로 보는 입력 확장자. 이 파일들은 이 포맷으로 변환하지 않는다
    alpha: bool = True  # 투명을 저장할 수 있는가
    animated: bool = False  # 움직이는 이미지를 저장할 수 있는가
    quality: bool = False  # 품질 설정을 쓰는가


_PNG_SUFFIXES = (".png", ".apng")

PNG = OutputFormat("PNG", ".png", _PNG_SUFFIXES)
JPG = OutputFormat("JPG", ".jpg", (".jpg", ".jpeg", ".jfif"), alpha=False, quality=True)
WEBP = OutputFormat("WebP", ".webp", (".webp",), animated=True, quality=True)
AVIF = OutputFormat("AVIF", ".avif", (".avif",), animated=True, quality=True)
HEIC = OutputFormat("HEIC", ".heic", (".heic", ".heif"), quality=True)
GIF = OutputFormat("GIF", ".gif", (".gif",), animated=True)
# .apng는 Windows에 연결된 앱이 없을 수 있어, 어디서나 열리는 .png로 저장한다
APNG = OutputFormat("APNG", ".png", _PNG_SUFFIXES, animated=True)
BMP = OutputFormat("BMP", ".bmp", (".bmp",), alpha=False)
ICO = OutputFormat("ICO", ".ico", (".ico",))
PDF = OutputFormat("PDF", PDF_SUFFIX, (PDF_SUFFIX,))

OUTPUT_FORMATS = (PNG, JPG, WEBP, AVIF, HEIC, GIF, APNG, BMP, ICO, PDF)


def is_same_format(source: Path, fmt: OutputFormat) -> bool:
    return source.suffix.lower() in fmt.sources
