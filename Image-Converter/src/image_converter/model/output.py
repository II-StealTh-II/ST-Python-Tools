"""결과를 저장할 폴더와 파일 이름 규칙."""

import re
from dataclasses import dataclass
from datetime import date
from enum import Enum
from pathlib import Path

SUBFOLDER_NAME = "converted"
NAME, FORMAT, DATE, NUMBER = "{이름}", "{포맷}", "{날짜}", "{번호}"
TOKENS = (NAME, FORMAT, DATE, NUMBER)
DEFAULT_PATTERN = NAME
_TOKEN_REGEX = re.compile("|".join(re.escape(token) for token in TOKENS))
_FORBIDDEN = '\\/:*?"<>|'  # Windows 파일 이름에 쓸 수 없는 문자


class Location(Enum):
    SAME = "원본과 같은 폴더"
    SUBFOLDER = f"하위 폴더 ({SUBFOLDER_NAME})"
    CUSTOM = "폴더 지정"


@dataclass(frozen=True)
class OutputSettings:
    location: Location = Location.SAME
    custom_folder: Path | None = None
    pattern: str = DEFAULT_PATTERN

    def problem(self) -> str:
        """이 설정으로 저장할 수 없는 이유. 문제가 없으면 빈 문자열."""
        if not self.pattern.strip():
            return "파일 이름 규칙을 입력하세요"
        if any(char in _FORBIDDEN or ord(char) < 32 for char in self.pattern):
            return f"파일 이름에 쓸 수 없는 문자가 있습니다 ({' '.join(_FORBIDDEN)})"
        if self.location is Location.CUSTOM and self.custom_folder is None:
            return "저장할 폴더를 지정하세요"
        return ""

    def folder_for(self, source: Path) -> Path:
        if self.location is Location.CUSTOM and self.custom_folder:
            return self.custom_folder
        return source.parent / SUBFOLDER_NAME if self.location is Location.SUBFOLDER else source.parent

    def base_name(self, source: Path, format_name: str, number: str) -> str:
        """규칙을 적용한 확장자 없는 이름. 원본 이름에 든 '{포맷}' 같은 글자는 다시 바꾸지 않는다."""
        values = {
            NAME: source.stem,
            FORMAT: format_name.lower(),
            DATE: f"{date.today():%Y%m%d}",
            NUMBER: number,
        }
        return _TOKEN_REGEX.sub(lambda match: values[match[0]], self.pattern).strip()
