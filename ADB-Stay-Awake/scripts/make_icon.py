"""앱 아이콘(app.ico)을 그려서 저장합니다. 아이콘 디자인을 바꿀 때 다시 실행하세요."""

import sys
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QGuiApplication, QImage, QLinearGradient, QPainter, QPen, QRadialGradient

OUTPUT = Path(__file__).resolve().parent.parent / "adb_stay_awake" / "resources" / "app.ico"
SIZE = 256


def draw_icon() -> QImage:
    image = QImage(SIZE, SIZE, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    # 배경: Android 초록 계열 둥근 사각형
    background = QLinearGradient(0, 0, 0, SIZE)
    background.setColorAt(0, QColor("#3DDC84"))
    background.setColorAt(1, QColor("#1E9E5A"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(background))
    painter.drawRoundedRect(QRectF(8, 8, 240, 240), 52, 52)

    # 화면 빛 번짐
    glow = QRadialGradient(QPointF(128, 112), 100)
    glow.setColorAt(0, QColor(255, 244, 170, 200))
    glow.setColorAt(1, QColor(255, 244, 170, 0))
    painter.setBrush(QBrush(glow))
    painter.drawEllipse(QPointF(128, 112), 100, 100)

    # 휴대폰 본체
    painter.setBrush(QColor("#1F2933"))
    painter.drawRoundedRect(QRectF(78, 30, 100, 168), 18, 18)

    # 켜진 화면
    screen = QLinearGradient(0, 44, 0, 170)
    screen.setColorAt(0, QColor("#FFF7C2"))
    screen.setColorAt(1, QColor("#FFD84D"))
    painter.setBrush(QBrush(screen))
    painter.drawRoundedRect(QRectF(88, 44, 80, 132), 8, 8)

    # 화면 속 해(켜짐 표시)
    painter.setBrush(QColor("#F59E0B"))
    painter.drawEllipse(QPointF(128, 110), 18, 18)
    painter.setPen(QPen(QColor("#F59E0B"), 6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    for dx, dy in ((0, -32), (0, 32), (-32, 0), (32, 0), (-23, -23), (23, -23), (-23, 23), (23, 23)):
        painter.drawLine(QPointF(128 + dx * 0.8, 110 + dy * 0.8), QPointF(128 + dx, 110 + dy))

    # USB 케이블
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#1F2933"))
    painter.drawRoundedRect(QRectF(112, 198, 32, 16), 4, 4)
    painter.drawRect(QRectF(122, 214, 12, 28))

    painter.end()
    return image


def main() -> int:
    QGuiApplication(sys.argv)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    if not draw_icon().save(str(OUTPUT), "ico"):
        print(f"아이콘 저장 실패: {OUTPUT}")
        return 1
    print(f"아이콘 저장: {OUTPUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
