"""설정 저장·불러오기 테스트."""

import tempfile
import unittest
from pathlib import Path

from image_converter.model import settings_store
from image_converter.model.output import Location, OutputSettings
from image_converter.model.settings_store import AppSettings


class SettingsStoreTest(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "new" / "settings.json"

    def test_round_trip(self) -> None:
        output = OutputSettings(Location.CUSTOM, Path("D:/사진 모음"), "{날짜}_{이름}")
        for settings in (AppSettings(), AppSettings(output, (-1200, 30))):
            settings_store.save(settings, self.path)
            self.assertEqual(settings_store.load(self.path), settings)

    def test_missing_file_is_default(self) -> None:
        self.assertEqual(settings_store.load(self.path), AppSettings())

    def test_broken_file(self) -> None:
        self.path.parent.mkdir()
        for text in ("{", "[]", "{}", '{"pattern": "a", "location": "X", "custom_folder": null, "window_position": null}'):
            self.path.write_text(text, "utf-8")
            with self.subTest(text), self.assertRaises(ValueError):
                settings_store.load(self.path)


if __name__ == "__main__":
    unittest.main()
