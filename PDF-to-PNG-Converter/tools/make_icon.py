r"""앱 아이콘(src/pdf_to_png/assets/app.ico)을 그려서 만든다.

실행: .\.venv\Scripts\python.exe tools\make_icon.py
"""

import struct
import sys
from pathlib import Path

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter, QPainterPath, QPen

SIZES = (16, 24, 32, 48, 64, 128, 256)
OUT = Path(__file__).resolve().parent.parent / "src" / "pdf_to_png" / "assets" / "app.ico"


def draw(size: int) -> QImage:
    image = QImage(size, size, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    p = QPainter(image)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.scale(size / 256, size / 256)

    # 뒤쪽: PDF 문서 (빨간 종이, 접힌 모서리)
    doc = QPainterPath()
    doc.moveTo(28, 20)
    doc.lineTo(128, 20)
    doc.lineTo(164, 56)
    doc.lineTo(164, 196)
    doc.arcTo(QRectF(148, 180, 16, 16), 0, -90)
    doc.lineTo(36, 196)
    doc.arcTo(QRectF(28, 180, 16, 16), 270, -90)
    doc.closeSubpath()
    p.fillPath(doc, QColor("#E5484D"))
    fold = QPainterPath()
    fold.moveTo(128, 20)
    fold.lineTo(128, 56)
    fold.lineTo(164, 56)
    fold.closeSubpath()
    p.fillPath(fold, QColor("#F59A9D"))
    p.setPen(QColor("white"))
    font = QFont("Segoe UI", 1, QFont.Weight.Black)
    font.setPixelSize(46)
    p.setFont(font)
    p.drawText(QRectF(28, 70, 136, 60), Qt.AlignmentFlag.AlignCenter, "PDF")

    # 앞쪽: PNG 이미지 카드 (파란 액자 + 산과 해)
    p.setPen(QPen(QColor("white"), 10))
    p.setBrush(QColor("#2F80ED"))
    p.drawRoundedRect(QRectF(100, 112, 136, 124), 18, 18)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor("#FFD54F"))
    p.drawEllipse(QPointF(196, 148), 14, 14)
    mountain = QPainterPath()
    mountain.moveTo(116, 220)
    mountain.lineTo(156, 160)
    mountain.lineTo(184, 200)
    mountain.lineTo(200, 182)
    mountain.lineTo(222, 220)
    mountain.closeSubpath()
    p.fillPath(mountain, QColor("white"))
    p.end()
    return image


def png_bytes(image: QImage) -> bytes:
    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "PNG")
    return bytes(data)


def write_ico(images: list[bytes], path: Path) -> None:
    """PNG 압축 항목으로 다중 크기 ICO를 만든다 (Windows Vista 이상 지원)."""
    header = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    entries, blobs = b"", b""
    for size, blob in zip(SIZES, images):
        dim = 0 if size >= 256 else size  # 256은 0으로 표기
        entries += struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(blob), offset)
        offset += len(blob)
        blobs += blob
    path.write_bytes(header + entries + blobs)


def main() -> int:
    QGuiApplication(sys.argv)
    write_ico([png_bytes(draw(s)) for s in SIZES], OUT)
    print(OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
