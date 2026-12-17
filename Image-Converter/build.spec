# PyInstaller 설정 (build.ps1이 사용). 결과: dist\Image Converter.exe
# PySide6 QML 훅이 모든 QML 모듈과 그 DLL(WebEngine, 3D, 멀티미디어 등)을 담기 때문에,
# 이 앱이 쓰지 않는 Qt 구성 요소는 아래 목록으로 걸러 exe 크기를 줄인다.

NAME = "Image Converter"
PKG = "image_converter"

UNUSED_QT = (
    "WebEngine", "WebView", "WebChannel", "WebSockets", "Quick3D", "Qt3D", "VirtualKeyboard",
    "Multimedia", "SpatialAudio", "TextToSpeech", "avcodec", "avformat", "avutil",
    "swresample", "swscale", "opengl32sw", "Designer", "Charts", "DataVisualization",
    "Graphs", "Location", "Positioning", "Sensors", "Scxml", "StateMachine", "RemoteObjects",
    "Bluetooth", "Nfc", "SerialPort", "Qt6Pdf", "QtPdf", "Lottie", "Help", "ShaderTools",
    "Qt6Test", "QtTest", "Scene2D", "Scene3D", "Qt63D", "Qt6Widgets", "StyleKit",
    "Controls2Imagine", "Controls2Material", "Controls2Universal",
    "Controls/Imagine", "Controls/Material", "Controls/Universal",
    "Controls\\Imagine", "Controls\\Material", "Controls\\Universal",
    "libcrypto-3", "libssl-3", "qopensslbackend",
)


def used(entry) -> bool:
    return not any(word in entry[0] for word in UNUSED_QT)


a = Analysis(
    [f"src/{PKG}/__main__.py"],
    pathex=["src"],
    datas=[(f"src/{PKG}/assets", f"{PKG}/assets"), (f"src/{PKG}/view/*.qml", f"{PKG}/view")],
    # Cython 모듈 안에서 불러와 PyInstaller가 찾지 못하는 모듈
    hiddenimports=["imagecodecs._shared", "imagecodecs._shared_cython"],
    excludes=[
        "tkinter", "ssl", "_ssl", "_hashlib", "numpy.random",
    ],
)
a.binaries = [b for b in a.binaries if used(b)]
a.datas = [d for d in a.datas if used(d)]
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    name=NAME,
    icon=f"src/{PKG}/assets/app.ico",
    console=False,
)
