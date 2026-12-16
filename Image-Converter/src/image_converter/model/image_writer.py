"""PNG·JPG·WebP·AVIF·HEIC·GIF·APNG·BMP 저장."""

from pathlib import Path

from PIL import Image

from image_converter.model import formats
from image_converter.model.formats import OutputFormat
from image_converter.model.image_reader import Animation, flatten

GIF_ALPHA_THRESHOLD = 128


def _for_gif(frame: Image.Image) -> Image.Image:
    """GIF는 반투명을 저장하지 못하므로 투명/불투명 둘 중 하나로 나눈다."""
    if frame.mode != "RGBA":
        return frame
    alpha = frame.getchannel("A").point(lambda value: 255 if value >= GIF_ALPHA_THRESHOLD else 0)
    if alpha.getextrema()[0] == 255:
        return frame.convert("RGB")
    result = frame.copy()
    result.putalpha(alpha)
    return result


def save_still(image: Image.Image, target: Path, fmt: OutputFormat, quality: int, dpi: int | None) -> None:
    """한 장을 저장한다. dpi는 PDF를 그린 해상도를 기록할 때만 넘긴다."""
    options: dict = {"dpi": (dpi, dpi)} if dpi and fmt in (formats.PNG, formats.JPG, formats.BMP) else {}
    if fmt.quality:
        options["quality"] = quality
    if fmt is formats.GIF:
        image = _for_gif(image)
    elif not fmt.alpha:
        image = flatten(image)
    image.save(target, **options)


def save_animation(animation: Animation, target: Path, fmt: OutputFormat, quality: int) -> None:
    frames = animation.frames
    options: dict = {"duration": animation.durations, "loop": animation.plays}
    if fmt.quality:
        options["quality"] = quality
    if fmt is formats.AVIF:
        del options["loop"]  # Pillow의 AVIF 저장에는 반복 횟수 옵션이 없다
    elif fmt is formats.GIF:
        frames = [_for_gif(frame) for frame in frames]
        options["disposal"] = 2  # 투명한 곳에 앞 프레임이 남지 않게 한다
        if animation.plays == 1:
            del options["loop"]
        elif animation.plays:
            options["loop"] = animation.plays - 1
    frames[0].save(target, save_all=True, append_images=frames[1:], **options)
