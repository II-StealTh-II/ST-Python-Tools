"""파일 이름 규칙, 저장 위치, 창 위치를 JSON 파일로 저장하고 불러온다."""

import json
import os
from dataclasses import dataclass
from pathlib import Path

from image_converter.model.output import DEFAULT_SUBFOLDER, Location, OutputSettings

SETTINGS_FILE = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Image-Converter" / "settings.json"


@dataclass(frozen=True)
class AppSettings:
    output: OutputSettings = OutputSettings()
    window_position: tuple[int, int] | None = None  # None이면 Windows가 정한다


def load(path: Path = SETTINGS_FILE) -> AppSettings:
    """파일이 없으면 기본값을 돌려준다. 내용이 잘못되었으면 ValueError를 던진다."""
    if not path.exists():
        return AppSettings()
    try:
        data = json.loads(path.read_text("utf-8"))
        folder = data["custom_folder"]
        position = data["window_position"]
        output = OutputSettings(
            # 이전 버전의 '원본과 같은 폴더'처럼 없어진 값은 기본값인 하위 폴더로 바꾼다
            location=Location.__members__.get(data["location"], Location.SUBFOLDER),
            subfolder=str(data.get("subfolder", DEFAULT_SUBFOLDER)),
            custom_folder=Path(folder) if folder else None,
            pattern=str(data["pattern"]),
        )
        return AppSettings(output, (int(position[0]), int(position[1])) if position else None)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as e:
        raise ValueError(f"설정을 읽지 못해 기본값을 사용합니다 ({path})") from e


def save(settings: AppSettings, path: Path = SETTINGS_FILE) -> None:
    output = settings.output
    data = {
        "pattern": output.pattern,
        "location": output.location.name,
        "subfolder": output.subfolder,
        "custom_folder": str(output.custom_folder) if output.custom_folder else None,
        "window_position": settings.window_position,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf-8")
