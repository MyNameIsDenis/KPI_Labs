"""Рендер усіх Mermaid-моделей (*.mmd) у SVG поруч із джерелом.

Використання:
    python "#TOOLS/render.py"                 # усі lab*/**/*.mmd у корені репозиторію
    python "#TOOLS/render.py" <файл|папка>... # лише вказані

Потрібен Node.js: рендер виконує @mermaid-js/mermaid-cli (mmdc) через npx.
"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MMDC = ["npx", "-y", "@mermaid-js/mermaid-cli@11"]
CONFIG = pathlib.Path(__file__).resolve().parent / "mermaid-config.json"


def collect(args):
    if not args:
        return sorted(p for p in ROOT.glob("lab*/**/*.mmd"))
    out = []
    for a in args:
        p = pathlib.Path(a).resolve()
        out += sorted(p.rglob("*.mmd")) if p.is_dir() else [p]
    return out


def render(src: pathlib.Path):
    dst = src.with_suffix(".svg")
    cmd = MMDC + ["-i", str(src), "-o", str(dst), "-c", str(CONFIG), "-b", "white"]
    res = subprocess.run(cmd, capture_output=True, text=True, shell=(sys.platform == "win32"))
    if res.returncode != 0 or not dst.exists():
        sys.stderr.write(res.stdout + res.stderr)
        raise SystemExit(f"Помилка рендеру: {src}")
    print(f"OK  {dst.relative_to(ROOT) if ROOT in dst.parents else dst}")


if __name__ == "__main__":
    for f in collect(sys.argv[1:]):
        render(f)
