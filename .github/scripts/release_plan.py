"""릴리스 대상·태그·제목·노트를 정하고, 버전이 맞는지 검사한다.

- 태그 푸시(<도구 id>/v<버전>): 그 도구 하나
- 수동 실행: 체크한 도구들 (1개면 단독 릴리스, 2개 이상이면 묶음 릴리스)

각 도구의 APP_VERSION과 CHANGELOG의 `## [<버전>]` 섹션이 없거나 다르면 실패한다.
결과는 GITHUB_OUTPUT(matrix, tag, title)과 release-notes.md로 남긴다.
"""

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS: dict[str, dict] = json.loads((ROOT / ".github" / "release-tools.json").read_text("utf-8"))
BUNDLE_NAME = "ST-Python-Tools"


def fail(message: str) -> None:
    print(f"::error::{message}")
    sys.exit(1)


def selection() -> tuple[list[str], str]:
    if os.environ["EVENT_NAME"] == "push":
        tool_id, _, version = os.environ["REF_NAME"].partition("/v")
        if tool_id not in TOOLS or not version:
            fail(f"태그 형식이 잘못되었습니다: {os.environ['REF_NAME']} (예: png-to-ico-converter/v1.0.0)")
        return [tool_id], version
    inputs = json.loads(os.environ["INPUTS_JSON"])
    selected = [tool_id for tool_id in TOOLS if inputs.get(tool_id) in (True, "true")]
    if not selected:
        fail("릴리스할 도구를 하나 이상 고르세요")
    version = str(inputs.get("version", "")).strip().removeprefix("v")
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        fail(f"버전 형식이 잘못되었습니다: '{version}' (예: 1.0.0)")
    return selected, version


def changelog_section(tool: dict, version: str) -> str:
    text = (ROOT / tool["dir"] / "CHANGELOG.md").read_text("utf-8")
    match = re.search(rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)", text, re.M | re.S)
    if not match:
        fail(f"{tool['dir']}/CHANGELOG.md에 '## [{version}]' 섹션이 없습니다")
    return match.group(1).strip()


def check_version(tool: dict, version: str) -> None:
    source = (ROOT / tool["dir"] / tool["version_file"]).read_text("utf-8")
    match = re.search(r'^APP_VERSION\s*=\s*"([^"]+)"', source, re.M)
    found = match.group(1) if match else "(없음)"
    if found != version:
        fail(f"{tool['name']}: APP_VERSION({found})이 릴리스 버전({version})과 다릅니다")


def main() -> None:
    selected, version = selection()
    notes = []
    for tool_id in selected:
        tool = TOOLS[tool_id]
        check_version(tool, version)
        section = changelog_section(tool, version)
        notes.append(section if len(selected) == 1 else f"## {tool['name']} v{version}\n{section}")

    if len(selected) == 1:
        tag, title = f"{selected[0]}/v{version}", f"{TOOLS[selected[0]]['name']} v{version}"
    else:
        tag, title = f"v{version}", f"{BUNDLE_NAME} v{version}"

    (ROOT / "release-notes.md").write_text("\n\n".join(notes) + "\n", "utf-8")
    matrix = [{"id": tool_id, **TOOLS[tool_id]} for tool_id in selected]
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        out.write(f"matrix={json.dumps(matrix, ensure_ascii=False)}\n")
        out.write(f"tag={tag}\ntitle={title}\n")
    print(f"{title} ({tag}): {', '.join(selected)}")


if __name__ == "__main__":
    main()
