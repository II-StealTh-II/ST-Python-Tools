"""이미지 파일을 읽어 sRGB의 RGB/RGBA 이미지로 맞춘다."""

import io
from dataclasses import dataclass
from pathlib import Path

import pillow_heif
from PIL import Image, ImageCms, ImageOps, ImageSequence, UnidentifiedImageError

pillow_heif.register_heif_opener()

READ_FORMATS = ("PNG", "JPEG", "WEBP", "AVIF", "HEIF", "GIF", "BMP", "ICO")
ANIMATED_FORMATS = ("PNG", "WEBP", "AVIF", "GIF")
DEFAULT_FRAME_MS = 100
_SRGB = ImageCms.createProfile("sRGB")


@dataclass
class Animation:
    frames: list[Image.Image]
    durations: list[int]  # 프레임마다 보여 줄 시간(ms)
    plays: int  # 재생 횟수, 0이면 무한 반복


def open_image(path: Path) -> Image.Image:
    try:
        return Image.open(path, formats=READ_FORMATS)
    except UnidentifiedImageError as e:
        raise ValueError("이미지를 읽을 수 없습니다 (손상되었거나 지원하지 않는 형식)") from e


def is_animated(image: Image.Image) -> bool:
    return image.format in ANIMATED_FORMATS and getattr(image, "n_frames", 1) > 1


def _without_info(image: Image.Image) -> Image.Image:
    """원본의 반복 횟수·색 프로필·촬영 정보를 비운다. 남아 있으면 Pillow가 저장할 때 다시 쓴다."""
    image.info = {}
    return image


def normalize(image: Image.Image) -> Image.Image:
    """촬영 방향을 적용하고 색을 sRGB로 바꾼 RGB(투명이 있으면 RGBA) 이미지를 돌려준다."""
    icc = image.info.get("icc_profile")
    result = ImageOps.exif_transpose(image)
    if result.mode.startswith("I"):  # 16비트 흑백: 그대로 convert하면 밝은 값이 모두 잘린다
        result = result.convert("I").point(lambda value: value * (1 / 256)).convert("L")
    if result.mode in ("P", "PA", "LA", "1"):
        result = result.convert("RGBA" if result.has_transparency_data else "RGB")
    if icc:
        try:
            result = ImageCms.profileToProfile(
                result,
                ImageCms.ImageCmsProfile(io.BytesIO(icc)),
                _SRGB,
                outputMode="RGBA" if result.mode == "RGBA" else "RGB",
            )
        except (ImageCms.PyCMSError, OSError):
            # 프로필이 깨졌거나 이미지 모드와 맞지 않으면 무시하고 일반 변환을 쓴다
            pass
    return _without_info(result.convert("RGBA" if result.has_transparency_data else "RGB"))


def flatten(image: Image.Image) -> Image.Image:
    """투명한 부분을 흰색으로 채운다."""
    if image.mode != "RGBA":
        return image
    canvas = Image.new("RGB", image.size, "white")
    canvas.paste(image, mask=image.getchannel("A"))
    return canvas


def _plays(image: Image.Image) -> int:
    """GIF의 loop는 '추가 반복' 횟수(없으면 한 번 재생), 나머지 포맷은 전체 재생 횟수다."""
    loop = image.info.get("loop")
    if image.format == "GIF":
        return 1 if loop is None else (loop + 1 if loop else 0)
    return loop or 0


def read_animation(image: Image.Image) -> Animation:
    plays = _plays(image)
    # APNG의 '기본 이미지'는 애니메이션에 들어가지 않는 대체 그림이다
    skip = 1 if image.info.get("default_image") else 0
    frames, durations = [], []
    for index, frame in enumerate(ImageSequence.Iterator(image)):
        if index < skip:
            continue
        rgba = frame.convert("RGBA")  # WebP·AVIF의 duration은 프레임을 디코딩해야 채워진다
        durations.append(round(frame.info.get("duration") or DEFAULT_FRAME_MS))
        frames.append(_without_info(rgba))
    return Animation(frames, durations, plays)
