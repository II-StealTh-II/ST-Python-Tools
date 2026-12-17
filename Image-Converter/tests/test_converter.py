r"""변환 로직 테스트.

실행: $env:PYTHONPATH='src'; .\.venv\Scripts\python.exe -m unittest discover tests
"""

import base64
import os
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

import pillow_heif
import pypdfium2 as pdfium
from PIL import Image, ImageCms

from image_converter.model import converter, formats
from image_converter.model.converter import Cancelled, Options
from image_converter.model.output import Location, OutputSettings


# 암호가 걸린 빈 PDF (암호: x)
LOCKED_PDF = base64.b64decode(
    "JVBERi0xLjcKJcK1wrYKJSBXcml0dGVuIGJ5IE11UERGIDEuMjguNgoKMSAwIG9iago8PC9UeXBlL0NhdGFsb2cvUGFnZXMgMiAw"
    "IFIvSW5mbzw8L1Byb2R1Y2VyPDJDNUJFMDNEOUEzOUJENTE4ODI2QjUzRjAzRTQ3RDEwRjBCMzFBQkU3NUNBNEREODg0NTQ0NUYy"
    "ODY3REZDNDc+Pj4+PgplbmRvYmoKCjIgMCBvYmoKPDwvVHlwZS9QYWdlcy9Db3VudCAxL0tpZHNbNCAwIFJdPj4KZW5kb2JqCgoz"
    "IDAgb2JqCjw8Pj4KZW5kb2JqCgo0IDAgb2JqCjw8L1R5cGUvUGFnZS9NZWRpYUJveFswIDAgMTAgMTBdL1JvdGF0ZSAwL1Jlc291"
    "cmNlcyAzIDAgUi9QYXJlbnQgMiAwIFI+PgplbmRvYmoKCnhyZWYKMCA1CjAwMDAwMDAwMDAgNjU1MzUgZiAKMDAwMDAwMDA0MiAw"
    "MDAwMCBuIAowMDAwMDAwMTcyIDAwMDAwIG4gCjAwMDAwMDAyMjQgMDAwMDAgbiAKMDAwMDAwMDI0NSAwMDAwMCBuIAoKdHJhaWxl"
    "cgo8PC9TaXplIDUvUm9vdCAxIDAgUi9JRFs8QzM4REMyOEVDMkEyQzNCNDA1QzM5NUMzQjAwMkMzQTc+PDUzM0ExQzNFN0FGRDAy"
    "OTE5Q0RBQkIyMzJCMzRCNjdCPl0vRW5jcnlwdDw8L0ZpbHRlci9TdGFuZGFyZC9SIDYvViA1L0xlbmd0aCAyNTYvUCAtNC9FbmNy"
    "eXB0TWV0YWRhdGEgdHJ1ZS9TdG1GL1N0ZENGL1N0ckYvU3RkQ0YvQ0Y8PC9TdGRDRjw8L0F1dGhFdmVudC9Eb2NPcGVuL0NGTS9B"
    "RVNWMy9MZW5ndGggMzI+Pj4+L088RkNERkY1NDM1OTdFN0YwRjFENzA3RDlEMTVFNDkyQzFCOTYxQjhFNkI1MkEwM0U4M0Q0QTQx"
    "MDEyRjA3MEY4NDI5NkM1NUUyOEJBRUU2RTgzMDVCRkMyMkM1NkI1RDc0Pi9VPEY5MUIxMjRGNzNBQzdFNzU2NTMwMkM1NUY2M0JB"
    "MzEyQ0VDMkY0MjYyRTM5NUY3MzYxREY4NDA0REM1MzJBRTk1NkU4NTA3MzJDRDgyQzk1NjMyMDFGNTI4QzRFOTAxQz4vT0U8REZE"
    "QjU2QjZCQUJDRDQzODk1QzE2OUFBQzBDNERBMjc2NkU4MUNDOUUyMzhCQ0I0NTkxNjNFRTMxNUVFQTM4ND4vVUU8MUY3MThERTIw"
    "NThEMkNEMkM2QUMwM0MxQjBCNDc3ODM4MTQzMTVERUYzRDczQzQzRkZFOUM0RUFDMkE4MjRERD4vUGVybXM8NURCRDhDRjRCRjU5"
    "NTU5QjA4RDZDOTY3QUQ2RDU2OTA+Pj4+PgpzdGFydHhyZWYKMzM0CiUlRU9GCg=="
)

# 빨간색으로 채워진 양식 칸이 페이지 전체를 덮는 PDF
FORM_PDF = b"""%PDF-1.7
1 0 obj <</Type/Catalog/Pages 2 0 R/AcroForm<</Fields[4 0 R]>>>> endobj
2 0 obj <</Type/Pages/Kids[3 0 R]/Count 1>> endobj
3 0 obj <</Type/Page/Parent 2 0 R/MediaBox[0 0 100 100]/Annots[4 0 R]>> endobj
4 0 obj <</Type/Annot/Subtype/Widget/FT/Tx/T(a)/V(x)/F 4/Rect[0 0 100 100]/P 3 0 R/AP<</N 5 0 R>>>> endobj
5 0 obj <</Type/XObject/Subtype/Form/BBox[0 0 100 100]/Length 27>> stream
1 0 0 rg 0 0 100 100 re f  
endstream endobj
trailer <</Root 1 0 R>>
%%EOF"""


def no_step() -> None:
    """진행 알림이 필요 없는 테스트용."""


class ConverterTest(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)

    def convert(self, source: Path, fmt: formats.OutputFormat, **kwargs) -> converter.Result:
        kwargs.setdefault("output", OutputSettings(Location.CUSTOM, custom_folder=self.dir))
        return converter.convert(source, Options(fmt, **kwargs), no_step)

    def image(self, name: str, color=(200, 30, 30), size=(64, 40), **kwargs) -> Path:
        path = self.dir / name
        Image.new("RGBA" if len(color) == 4 else "RGB", size, color).save(path, **kwargs)
        return path

    def pdf(self, name: str, pages: int) -> Path:
        """페이지마다 너비가 다른(200, 201, …) PDF를 만든다."""
        path = self.dir / name
        with closing(pdfium.PdfDocument.new()) as doc:
            for number in range(pages):
                doc.new_page(200 + number, 300).close()
            doc.save(path)
        return path

    def page_sizes(self, path: Path) -> list[tuple[float, float]]:
        with closing(pdfium.PdfDocument(path)) as doc:
            return [doc.get_page_size(index) for index in range(len(doc))]

    def render(self, path: Path) -> Image.Image:
        with closing(pdfium.PdfDocument(path)) as doc, closing(doc[0]) as page:
            return page.render().to_pil().convert("RGB").copy()

    def embedded_image(self, path: Path) -> Image.Image:
        with closing(pdfium.PdfDocument(path)) as doc, closing(doc[0]) as page:
            return next(page.get_objects()).get_bitmap().to_pil().convert("RGB").copy()

    def test_every_input_to_every_output(self) -> None:
        sources = [self.image(f"a{s}") for s in (".png", ".jpg", ".webp", ".avif", ".ico")]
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
                        rendered = self.render(result.path)
                        pixel = rendered.getpixel((rendered.width // 2, rendered.height // 2))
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

    def test_animation_keeps_first_frame(self) -> None:
        source = self.dir / "m.webp"
        frames = [Image.new("RGB", (32, 32), color) for color in ("red", "blue")]
        frames[0].save(source, save_all=True, append_images=frames[1:])
        result = self.convert(source, formats.PNG)
        self.assertIn("첫 프레임", result.note)
        with Image.open(result.path) as opened:
            self.assertEqual(getattr(opened, "n_frames", 1), 1)
            self.assertGreater(opened.convert("RGB").getpixel((5, 5))[0], 200)

    def test_transparency_becomes_white(self) -> None:
        source = self.image("t.png", color=(0, 0, 0, 0))
        with Image.open(self.convert(source, formats.JPG).path) as opened:
            self.assertEqual(opened.getpixel((5, 5)), (255, 255, 255))

    def test_lossless_is_exact(self) -> None:
        for mode, channels in (("RGB", 3), ("RGBA", 4)):
            noise = Image.frombytes(mode, (61, 41), os.urandom(61 * 41 * channels))  # 홀수 크기의 가장 까다로운 그림
            source = self.dir / f"{mode}.png"
            noise.save(source)
            for fmt in (formats.WEBP, formats.AVIF, formats.HEIC):
                with self.subTest(mode=mode, output=fmt.name):
                    with Image.open(self.convert(source, fmt, lossless=True).path) as opened:
                        self.assertEqual(opened.convert(mode).tobytes(), noise.tobytes())

    def test_lossless_pdf(self) -> None:
        noise = Image.frombytes("RGB", (60, 40), os.urandom(60 * 40 * 3))
        source = self.dir / "n.webp"
        noise.save(source, lossless=True)
        for lossless in (True, False):
            embedded = self.embedded_image(self.convert(source, formats.PDF, lossless=lossless).path)
            self.assertEqual(embedded.tobytes() == noise.tobytes(), lossless)

    def test_pdf_keeps_transparency_and_original_jpg(self) -> None:
        half_blue = self.convert(self.image("t.png", color=(0, 0, 255, 128)), formats.PDF).path
        red, green, blue = self.render(half_blue).getpixel((20, 10))
        self.assertAlmostEqual(red, 127, delta=2)
        self.assertGreater(blue, 250)
        jpg = self.image("j.jpg")
        self.assertIn(jpg.read_bytes(), self.convert(jpg, formats.PDF).path.read_bytes())

    def test_exif_orientation(self) -> None:
        exif = Image.Exif()
        exif[0x0112] = 6
        source = self.image("r.jpg", exif=exif)
        with Image.open(self.convert(source, formats.PNG).path) as opened:
            self.assertEqual(opened.size, (40, 64))
        width, height = self.page_sizes(self.convert(source, formats.PDF).path)[0]
        self.assertLess(width, height)

    def test_color_key_transparency_survives_profile(self) -> None:
        profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
        source = self.dir / "key.png"
        Image.new("RGB", (8, 8), (10, 20, 30)).save(source, transparency=(10, 20, 30), icc_profile=profile)
        with Image.open(self.convert(source, formats.WEBP, lossless=True).path) as opened:
            self.assertEqual(opened.convert("RGBA").getpixel((4, 4))[3], 0)

    def test_pdf_applies_jpg_color_profile(self) -> None:
        srgb = bytearray(ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes())
        swapped = bytes(srgb).replace(b"rXYZ", b"tmp_").replace(b"bXYZ", b"rXYZ").replace(b"tmp_", b"bXYZ")
        for name, profile in (("same", bytes(srgb)), ("swapped", swapped)):  # swapped: 빨강과 파랑이 뒤바뀐 프로필
            source = self.dir / f"{name}.jpg"
            Image.new("RGB", (64, 64), (200, 60, 60)).save(source, quality=95, icc_profile=profile)
            result = self.convert(source, formats.PDF).path
            red, _, blue = self.render(result).getpixel((20, 20))
            self.assertEqual(red > blue, name == "same")
            self.assertEqual(source.read_bytes() in result.read_bytes(), name == "same")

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
        with Image.open(self.convert(source, formats.WEBP).path) as opened:
            self.assertAlmostEqual(opened.convert("L").getpixel((0, 0)), 128, delta=2)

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
        self.assertEqual(self.page_sizes(result.path), [(300, 75), (200, 300), (201, 300), (75, 300)])

    def test_merge_failure_and_cancel_leave_nothing(self) -> None:
        good, bad = self.image("a.png"), self.dir / "bad.png"
        bad.write_bytes(b"not an image")

        def cancel() -> None:
            raise Cancelled

        with self.assertRaisesRegex(ValueError, "bad.png"):
            converter.merge_to_pdf([good, bad], Options(formats.PDF), no_step)
        with self.assertRaises(Cancelled):
            converter.merge_to_pdf([good], Options(formats.PDF), cancel)
        self.assertEqual(list(self.dir.rglob("*.pdf")), [])

    def test_output_locations(self) -> None:
        source = self.image("a.png")
        custom = self.dir / "new" / "deep"
        for settings, folder in (
            (OutputSettings(), self.dir / "converted"),
            (OutputSettings(subfolder="변환 결과"), self.dir / "변환 결과"),
            (OutputSettings(Location.CUSTOM, custom_folder=custom), custom),
        ):
            with self.subTest(folder):
                self.assertEqual(self.convert(source, formats.JPG, output=settings).path, folder / "a.jpg")

    def test_name_pattern(self) -> None:
        options = Options(formats.JPG, OutputSettings(pattern="{번호}_{이름}"))
        image = self.image("{번호}.png")  # 원본 이름에 든 토큰은 그대로 둔다
        self.assertEqual(converter.convert(image, options, no_step, "07").path.name, "07_{번호}.jpg")
        pages = converter.convert(self.pdf("d.pdf", 2), options, no_step, "08").path
        self.assertEqual(pages.name, "08_d_jpg")
        self.assertEqual(sorted(p.name for p in pages.iterdir()), ["08_d_1.jpg", "08_d_2.jpg"])

    def test_output_problems(self) -> None:
        self.assertEqual(OutputSettings().problem(), "")
        for settings in (
            OutputSettings(pattern=" "), OutputSettings(pattern="a/b"), OutputSettings(Location.CUSTOM),
            OutputSettings(subfolder=""), OutputSettings(subfolder=".."), OutputSettings(subfolder="a\\b"),
        ):
            self.assertTrue(settings.problem())

    def test_merge_keeps_form_values(self) -> None:
        form = self.dir / "form.pdf"
        form.write_bytes(FORM_PDF)
        merged = converter.merge_to_pdf([form, self.image("a.png")], Options(formats.PDF), no_step).path
        self.assertEqual(self.render(merged).getpixel((50, 50)), (255, 0, 0))

    def test_locked_pdf(self) -> None:
        locked = self.dir / "l.pdf"
        locked.write_bytes(LOCKED_PDF)
        with self.assertRaisesRegex(ValueError, "암호"):
            converter.step_count(locked, formats.PNG)

    def test_broken_pdf(self) -> None:
        broken = self.dir / "b.pdf"
        broken.write_bytes(b"not a pdf")
        with self.assertRaisesRegex(ValueError, "읽을 수 없습니다"):
            converter.step_count(broken, formats.PNG)


if __name__ == "__main__":
    unittest.main()
