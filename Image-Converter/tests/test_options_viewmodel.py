"""고를 수 있는 포맷 제한 테스트."""

import unittest
from pathlib import Path

from image_converter.model import formats
from image_converter.viewmodel.options_viewmodel import OptionsViewModel


class BlockedFormatsTest(unittest.TestCase):
    def check(self, names: list[str], blocked: list[formats.OutputFormat], merge_required: bool = False) -> None:
        vm = OptionsViewModel()
        vm.set_sources([Path(name) for name in names])
        with self.subTest(names):
            self.assertEqual([formats.OUTPUT_FORMATS[i] for i in vm.blockedFormats], blocked)
            self.assertEqual(vm.mergeRequired, merge_required)

    def test_blocked_formats(self) -> None:
        self.check([], [])
        self.check(["a.JPG"], [formats.JPG])
        self.check(["a.jpg", "b.jpeg"], [formats.JPG])
        self.check(["a.png"], [formats.PNG, formats.APNG])
        self.check(["a.png", "b.jpg"], [])
        self.check(["a.pdf"], [formats.PDF], merge_required=True)
        self.check(["a.pdf", "b.pdf"], [], merge_required=True)
        self.check(["a.pdf", "b.png"], [])


if __name__ == "__main__":
    unittest.main()
