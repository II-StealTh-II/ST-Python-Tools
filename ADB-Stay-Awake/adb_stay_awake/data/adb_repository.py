"""adb 명령 호출을 담당합니다."""

import shutil
import subprocess

SETTING_KEY = "stay_on_while_plugged_in"
ADB_TIMEOUT_SECONDS = 10


class AdbError(Exception):
    pass


class AdbRepository:
    def is_available(self) -> bool:
        return shutil.which("adb") is not None

    def list_devices(self) -> list[str]:
        lines = self._run(None, "devices").splitlines()[1:]
        return [line.split()[0] for line in lines if line.strip().endswith("device")]

    def get_stay_on(self, serial: str) -> str:
        return self._run(serial, "shell", "settings", "get", "global", SETTING_KEY)

    def set_stay_on(self, serial: str, value: str) -> None:
        self._run(serial, "shell", "settings", "put", "global", SETTING_KEY, value)

    def _run(self, serial: str | None, *args: str) -> str:
        command = ["adb", *(["-s", serial] if serial else []), *args]
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=ADB_TIMEOUT_SECONDS,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
        except subprocess.TimeoutExpired as error:
            raise AdbError("adb 응답 시간이 초과되었습니다.") from error
        if result.returncode != 0:
            raise AdbError((result.stderr or result.stdout).strip())
        return result.stdout.strip()
