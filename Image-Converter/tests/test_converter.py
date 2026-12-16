r"""변환 로직 테스트.

실행: $env:PYTHONPATH='src'; .\.venv\Scripts\python.exe -m unittest discover tests
"""

import tempfile
import unittest
from pathlib import Path

import pillow_heif
import pymupdf
from PIL import Image, ImageCms, ImageDraw, ImageSequence

from image_converter.model import converter, formats
from image_converter.model.converter import Cancelled, Options


def no_step() -> None:
    """진행 알림이 필요 없는 테스트용."""


class ConverterTest(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)

    def convert(self, source: Path, fmt: formats.OutputFormat, **kwargs) -> converter.Result:
        return converter.convert(source, Options(fmt, **kwargs), no_step)

    def image(self, name: str, color=(200, 30, 30), size=(64, 40), **kwargs) -> Path:
        path = self.dir / name
        Image.new("RGBA" if len(color) == 4 else "RGB", size, color).save(path, **kwargs)
        return path

    def pdf(self, name: str, pages: int, **kwargs) -> Path:
        path = self.dir / name
        with pymupdf.open() as doc:
            for number in range(pages):
                doc.new_page(width=200, height=300).insert_text((20, 50), f"p{number + 1}")
            doc.save(path, **kwargs)
        return path

    def animation(self, name: str, **kwargs) -> Path:
        path = self.dir / name
        frames = []
        for index, color in enumerate(("red", "lime", "blue")):
            frame = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            # 직사각형이면 WebP 프레임이 모두 불투명 조각이 되어 Pillow가 투명 없는 파일로 읽으므로 원을 쓴다
            ImageDraw.Draw(frame).ellipse((index * 10, 10, index * 10 + 10, 20), fill=color)
            frames.append(frame)
        frames[0].save(path, save_all=True, append_images=frames[1:], duration=[100, 200, 300], **kwargs)
        return path

    def test_every_input_to_every_output(self) -> None:
        sources = [self.image(f"a{s}") for s in (".png", ".jpg", ".webp", ".avif", ".gif", ".bmp", ".ico")]
        heic = self.dir / "a.heic"
        pillow_heif.from_pillow(Image.new("RGB", (64, 40), (200, 30, 30))).save(heic)
        for source in [*sources, heic]:
            for fmt in formats.OUTPUT_FORMATS:
                if formats.is_same_format(source, fmt):
                    continue
                with self.subTest(source=source.suffix, output=fmt.name):
                    result = self.convert(source, fmt)
                    self.assertEqual(result.path.suffix, fmt.suffix)
                    if fmt is formats.PDF:
                        with pymupdf.open(result.path) as doc:
                            pixmap = doc[0].get_pixmap()
                            pixel = pixmap.pixel(pixmap.width // 2, pixmap.height // 2)
                    else:
                        with Image.open(result.path) as opened:
                            converted = opened.convert("RGB")
                            pixel = converted.getpixel((converted.width // 2, converted.height // 2))
                    for actual, expected in zip(pixel, (200, 30, 30)):
                        self.assertAlmostEqual(actual, expected, delta=12)

    def test_never_overwrites(self) -> None:
        source, existing = self.image("a.png"), self.image("a.jpg")
        before = existing.read_bytes()
        names = [self.convert(source, formats.JPG).path.name for _ in range(2)]
        self.assertEqual(names, ["a (2).jpg", "a (3).jpg"])
        self.assertEqual(existing.read_bytes(), before)

    def test_same_format_is_saved_as_new_file(self) -> None:
        for source, fmt in ((self.image("a.png"), formats.PNG), (self.pdf("d.pdf", 2), formats.PDF)):
            with self.subTest(fmt.name):
                before = source.read_bytes()
                self.assertEqual(self.convert(source, fmt).path.name, f"{source.stem} (2){source.suffix}")
                self.assertEqual(source.read_bytes(), before)

    def test_heic_keeps_transparency_and_odd_size(self) -> None:
        source = self.image("t.png", color=(0, 0, 255, 0), size=(33, 21))
        with Image.open(self.convert(source, formats.HEIC).path) as opened:
            self.assertEqual((opened.format, opened.size), ("HEIF", (33, 21)))
            self.assertLess(opened.convert("RGBA").getpixel((5, 5))[3], 10)

    def test_animation_is_kept(self) -> None:
        for name in ("m.gif", "m.png", "m.webp", "m.avif"):
            source = self.animation(name, **({"disposal": 2} if name == "m.gif" else {}))
            for fmt in (formats.GIF, formats.APNG, formats.WEBP, formats.AVIF):
                if formats.is_same_format(source, fmt):
                    continue
                with self.subTest(source=name, output=fmt.name):
                    with Image.open(self.convert(source, fmt).path) as opened:
                        durations, last = [], None
                        for frame in ImageSequence.Iterator(opened):
                            last = frame.convert("RGBA")
                            durations.append(round(frame.info["duration"]))
                        self.assertEqual(durations, [100, 200, 300])
                        self.assertLess(last.getpixel((5, 16))[3], 30)  # 앞 프레임이 남지 않음
                        self.assertGreater(last.getpixel((25, 16))[2], 200)

    def test_loop_count(self) -> None:
        once = self.animation("once.gif", disposal=2)
        three = self.animation("three.gif", disposal=2, loop=2)  # GIF의 loop=2는 모두 3번 재생
        forever = self.animation("forever.gif", disposal=2, loop=0)
        for source, plays in ((once, 1), (three, 3), (forever, 0)):
            with Image.open(self.convert(source, formats.APNG).path) as opened:
                self.assertEqual(opened.info["loop"], plays)
        three_webp = self.convert(three, formats.WEBP).path
        with Image.open(self.convert(three_webp, formats.GIF).path) as opened:
            self.assertEqual(opened.info["loop"], 2)
        once_webp = self.convert(once, formats.WEBP).path
        with Image.open(self.convert(once_webp, formats.GIF).path) as opened:
            self.assertNotIn("loop", opened.info)

    def test_animation_to_still(self) -> None:
        result = self.convert(self.animation("m.gif", disposal=2), formats.PNG)
        self.assertIn("첫 프레임", result.note)
        with Image.open(result.path) as opened:
            self.assertEqual(getattr(opened, "n_frames", 1), 1)

    def test_transparency_becomes_white(self) -> None:
        source = self.image("t.png", color=(0, 0, 0, 0))
        with Image.open(self.convert(source, formats.JPG).path) as opened:
            self.assertEqual(opened.getpixel((5, 5)), (255, 255, 255))

    def test_exif_orientation(self) -> None:
        exif = Image.Exif()
        exif[0x0112] = 6
        source = self.image("r.jpg", exif=exif)
        with Image.open(self.convert(source, formats.PNG).path) as opened:
            self.assertEqual(opened.size, (40, 64))
        with pymupdf.open(self.convert(source, formats.PDF).path) as doc:
            self.assertLess(doc[0].rect.width, doc[0].rect.height)

    def test_metadata_is_removed(self) -> None:
        exif = Image.Exif()
        exif[0x010F] = "SecretCamera"
        profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
        source = self.image("m.jpg", exif=exif, icc_profile=profile)
        for fmt in formats.OUTPUT_FORMATS:
            if formats.is_same_format(source, fmt) or fmt is formats.PDF:
                continue
            with self.subTest(fmt.name):
                path = self.convert(source, fmt).path
                self.assertNotIn(b"SecretCamera", path.read_bytes())
                with Image.open(path) as opened:
                    self.assertFalse(opened.info.get("icc_profile"))

    def test_16bit_gray(self) -> None:
        source = self.dir / "g.png"
        Image.new("I;16", (8, 8), 32768).save(source)
        with Image.open(self.convert(source, formats.BMP).path) as opened:
            self.assertEqual(opened.convert("L").getpixel((0, 0)), 128)

    def test_ico_sizes(self) -> None:
        result = self.convert(self.image("i.png"), formats.ICO, ico_sizes=(16, 256, 512))
        self.assertEqual(result.path.read_bytes()[4], 3)  # ICO 머리글의 이미지 개수

    def test_pdf_to_images(self) -> None:
        source = self.pdf("d.pdf", 10)
        self.assertEqual(converter.step_count(source, formats.PNG), 10)
        result = self.convert(source, formats.PNG, dpi=100)
        files = sorted(p.name for p in result.path.iterdir())
        self.assertEqual((result.path.name, len(files), files[0]), ("d_png", 10, "d_01.png"))

    def test_merge_in_order(self) -> None:
        sources = [self.image("z.png", size=(400, 100)), self.pdf("d.pdf", 2), self.image("a.jpg", size=(100, 400))]
        result = converter.merge_to_pdf(sources, Options(formats.PDF), no_step)
        self.assertEqual(result.path.name, "z_합본.pdf")
        with pymupdf.open(result.path) as doc:
            self.assertEqual(doc.page_count, 4)
            self.assertGreater(doc[0].rect.width, doc[0].rect.height)
            self.assertIn("p1", doc[1].get_text())
            self.assertGreater(doc[3].rect.height, doc[3].rect.width)

    def test_merge_failure_and_cancel_leave_nothing(self) -> None:
        good, bad = self.image("a.png"), self.dir / "bad.png"
        bad.write_bytes(b"not an image")

        def cancel() -> None:
            raise Cancelled

        with self.assertRaisesRegex(ValueError, "bad.png"):
            converter.merge_to_pdf([good, bad], Options(formats.PDF), no_step)
        with self.assertRaises(Cancelled):
            converter.merge_to_pdf([good], Options(formats.PDF), cancel)
        self.assertEqual(list(self.dir.glob("*.pdf")), [])

    def test_locked_pdf(self) -> None:
        locked = self.pdf("l.pdf", 1, encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="x", owner_pw="y")
        with self.assertRaisesRegex(ValueError, "암호"):
            converter.step_count(locked, formats.PNG)


if __name__ == "__main__":
    unittest.main()
