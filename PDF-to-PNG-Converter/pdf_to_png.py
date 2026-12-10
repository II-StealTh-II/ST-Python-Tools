"""PDF 파일을 페이지마다 PNG 이미지로 변환한다.

- 프로그램 아이콘에 PDF 파일(여러 개 가능)을 끌어다 놓거나,
- 더블클릭해서 파일 선택 창에서 고르면
각 PDF 옆에 '<파일명>_png' 폴더를 만들고 페이지별 PNG를 저장한다.
"""

import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

import pymupdf

APP_NAME = "PDF를 PNG로"
DPI = 200


def convert(pdf_path: Path) -> int:
    out_dir = pdf_path.with_name(f"{pdf_path.stem}_png")
    out_dir.mkdir(exist_ok=True)
    with pymupdf.open(pdf_path) as doc:
        digits = len(str(doc.page_count))
        for page in doc:
            name = f"{pdf_path.stem}_{page.number + 1:0{digits}d}.png"
            page.get_pixmap(dpi=DPI).save(out_dir / name)
        return doc.page_count


def main() -> int:
    root = tk.Tk()
    root.withdraw()

    paths = [Path(arg) for arg in sys.argv[1:]]
    if not paths:
        picked = filedialog.askopenfilenames(
            title="변환할 PDF 파일 선택", filetypes=[("PDF 파일", "*.pdf")]
        )
        paths = [Path(p) for p in picked]
        if not paths:
            return 0  # 사용자가 선택을 취소함

    done: list[str] = []
    errors: list[str] = []
    for path in paths:
        if path.suffix.lower() != ".pdf" or not path.is_file():
            errors.append(f"{path.name}: PDF 파일이 아닙니다")
            continue
        try:
            done.append(f"{path.name}: {convert(path)}페이지")
        except Exception as e:
            errors.append(f"{path.name}: {e}")

    lines = []
    if done:
        lines += ["변환 완료", *done]
    if errors:
        lines += ["", "실패", *errors] if done else ["실패", *errors]
    message = "\n".join(lines)

    if errors:
        messagebox.showerror(APP_NAME, message)
    else:
        messagebox.showinfo(APP_NAME, message)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
