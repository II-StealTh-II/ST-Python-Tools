"""결과를 저장할 폴더와 파일 이름 규칙."""

import re
from dataclasses import dataclass
from datetime import date
from enum import Enum
from pathlib import Path

DEFAULT_SUBFOLDER = "converted"
NAME, DATE, NUMBER = "{이름}", "{날짜}", "{번호}"
TOKENS = (NAME, DATE, NUMBER)
DEFAULT_PATTERN = NAME
_TOKEN_REGEX = re.compile("|".join(re.escape(token) for token in TOKENS))
_FORBIDDEN = '\\/:*?"<>|'  # Windows 파일 이름에 쓸 수 없는 문자


def _has_forbidden(text: str) -> bool:
    return any(char in _FORBIDDEN or ord(char) < 32 for char in text)


class Location(Enum):
    SUBFOLDER = "하위 폴더"
    CUSTOM = "폴더 지정"


@dataclass(frozen=True)
class OutputSettings:
    location: Location = Location.SUBFOLDER
    subfolder: str = DEFAULT_SUBFOLDER
    custom_folder: Path | None = None
    pattern: str = DEFAULT_PATTERN

    def problem(self) -> str:
        """이 설정으로 저장할 수 없는 이유. 문제가 없으면 빈 문자열."""
        if not self.pattern.strip():
            return "파일 이름 규칙을 입력하세요"
        if _has_forbidden(self.pattern):
            return f"파일 이름에 쓸 수 없는 문자가 있습니다 ({' '.join(_FORBIDDEN)})"
        if self.location is Location.SUBFOLDER:
            if not self.subfolder.strip(" ."):  # 비었거나 '.', '..'이면 원본 폴더나 그 위를 가리킨다
                return "하위 폴더 이름을 입력하세요"
            if _has_forbidden(self.subfolder):
                return f"폴더 이름에 쓸 수 없는 문자가 있습니다 ({' '.join(_FORBIDDEN)})"
        elif self.custom_folder is None:
            return "저장할 폴더를 지정하세요"
        return ""

    def folder_for(self, source: Path) -> Path:
        if self.location is Location.CUSTOM and self.custom_folder:
            return self.custom_folder
        return source.parent / self.subfolder.strip()

    def base_name(self, source: Path, number: str) -> str:
        """규칙을 적용한 확장자 없는 이름. 원본 이름에 든 '{번호}' 같은 글자는 다시 바꾸지 않는다."""
        values = {
            NAME: source.stem,
            DATE: f"{date.today():%Y%m%d}",
            NUMBER: number,
        }
        return _TOKEN_REGEX.sub(lambda match: values[match[0]], self.pattern).strip()
