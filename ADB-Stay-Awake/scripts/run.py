"""PyInstaller 빌드용 진입점(패키지를 절대 import로 실행)."""

import sys

from adb_stay_awake.__main__ import main

sys.exit(main())
