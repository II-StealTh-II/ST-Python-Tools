r"""앱 아이콘(src/image_converter/assets/app.ico)을 그려서 만든다.

실행: .\.venv\Scripts\python.exe tools\make_icon.py
"""

import struct
import sys
from pathlib import Path

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter, QPainterPath, QPen

SIZES = (16, 24, 32, 48, 64, 128, 256)
OUT = Path(__file__).resolve().parent.parent / "src" / "image_converter" / "assets" / "app.ico"


def draw(size: int) -> QImage:
    image = QImage(size, size, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    p = QPainter(image)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.scale(size / 256, size / 256)

    # 뒤쪽: 이미지 카드 (파란 액자 + 산과 해)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor("#2F80ED"))
    p.drawRoundedRect(QRectF(16, 20, 160, 140), 20, 20)
    p.setBrush(QColor("#FFD54F"))
    p.drawEllipse(QPointF(136, 62), 16, 16)
    mountain = QPainterPath()
    mountain.moveTo(34, 142)
    mountain.lineTo(80, 74)
    mountain.lineTo(112, 118)
    mountain.lineTo(130, 98)
    mountain.lineTo(158, 142)
    mountain.closeSubpath()
    p.fillPath(mountain, QColor("white"))

    # 앞쪽: 변환 화살표 배지 (초록 둥근 사각형)
    p.setPen(QPen(QColor("white"), 10))
    p.setBrush(QColor("#27AE60"))
    p.drawRoundedRect(QRectF(96, 116, 144, 124), 22, 22)
    p.setPen(QPen(QColor("white"), 15, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawPolyline([QPointF(124, 158), QPointF(208, 158), QPointF(186, 136)])
    p.drawPolyline([QPointF(212, 198), QPointF(128, 198), QPointF(150, 220)])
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
    OUT.parent.mkdir(parents=True, exist_ok=True)
    write_ico([png_bytes(draw(s)) for s in SIZES], OUT)
    print(OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
