"""입력·출력 포맷 정의."""

from dataclasses import dataclass

PDF_SUFFIX = ".pdf"
IMAGE_SUFFIXES = (
    ".png", ".apng", ".jpg", ".jpeg", ".jfif", ".webp", ".avif", ".heic", ".heif", ".gif", ".bmp", ".ico",
)
INPUT_SUFFIXES = (*IMAGE_SUFFIXES, PDF_SUFFIX)


@dataclass(frozen=True)
class OutputFormat:
    name: str
    suffix: str
    alpha: bool = True  # 투명을 저장할 수 있는가
    animated: bool = False  # 움직이는 이미지를 저장할 수 있는가
    quality: bool = False  # 품질 설정을 쓰는가


PNG = OutputFormat("PNG", ".png")
JPG = OutputFormat("JPG", ".jpg", alpha=False, quality=True)
WEBP = OutputFormat("WebP", ".webp", animated=True, quality=True)
AVIF = OutputFormat("AVIF", ".avif", animated=True, quality=True)
GIF = OutputFormat("GIF", ".gif", animated=True)
# .apng는 Windows에 연결된 앱이 없을 수 있어, 어디서나 열리는 .png로 저장한다
APNG = OutputFormat("APNG", ".png", animated=True)
BMP = OutputFormat("BMP", ".bmp", alpha=False)
ICO = OutputFormat("ICO", ".ico")
PDF = OutputFormat("PDF", PDF_SUFFIX)

OUTPUT_FORMATS = (PNG, JPG, WEBP, AVIF, GIF, APNG, BMP, ICO, PDF)
