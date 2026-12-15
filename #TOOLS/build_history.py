"""Готує знімки файлів для покрокових комітів (#HISTORY) і manifest.json для commit_labs.ps1.

Для кожної лаби 8 комітів: spec v1 → модель v1 → аудит → 3 виправлення через spec → ADR → DEFENSE.
Знімки будуються з фінальних файлів відкатом правок із history_defs.py; SVG рендеряться для кожного знімка.

Запуск (на ПК, де є Node.js):  python "#TOOLS/build_history.py"
"""
import hashlib
import json
import pathlib
import re
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from history_defs import LABS, ALL  # noqa: E402
import render  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
HIST = ROOT / "#HISTORY"
CACHE = ROOT / "#TOOLS" / ".render-cache"
ROOT_FILES = ["README.md", ".gitignore", "commit_labs.ps1", "GIT_PUSH_COMMANDS.txt",
              "#TOOLS/render.py", "#TOOLS/mermaid-config.json", "#TOOLS/build_history.py", "#TOOLS/history_defs.py"]


def read(p):
    return p.read_text(encoding="utf-8")


def apply_reverse(text, edit, where):
    """Відкочує одну правку: фінальний текст → текст попередньої версії."""
    if callable(edit[1]):
        final, old = edit[1](text)
        mode = None
    else:
        final, old = edit[1], edit[2]
        mode = edit[3] if len(edit) > 3 else None
    n = text.count(final)
    if mode == ALL:
        return text.replace(final, old)
    if n != 1:
        raise SystemExit(f"[{where}] фрагмент знайдено {n} раз(и), очікувалося 1:\n---\n{final}\n---")
    return text.replace(final, old)


def state(lab, k):
    """Тексти файлів після застосування перших k виправлень (k=3 — фінал, k=0 — v1)."""
    folder = ROOT / lab["folder"]
    files = {}
    for i in range(2, k - 1, -1):  # відкочуємо fix3, fix2, ... до fix(k+1)
        for edit in lab["fixes"][i]:
            rel = edit[0]
            if rel not in files:
                files[rel] = read(folder / rel)
            files[rel] = apply_reverse(files[rel], edit, f"{lab['folder']} fix{i + 1} {rel}")
    return files


def audit_open(text, lab):
    text = re.sub(r"✅ \{\{lab\d-fix\d\}\}", "⏳ відкрито", text)
    i = text.index("## Повторна перевірка")
    return text[:i] + "## Повторна перевірка\nБуде виконана після виправлень (по одному коміту на розбіжність).\n"


def render_cached(mmd_path):
    CACHE.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256(mmd_path.read_bytes()).hexdigest()[:16]
    cached = CACHE / f"{h}.svg"
    if not cached.exists():
        render.render(mmd_path)
        shutil.copy(mmd_path.with_suffix(".svg"), cached)
    else:
        shutil.copy(cached, mmd_path.with_suffix(".svg"))


def write_stage(idx, name, lab, files, texts):
    """files — список відносних шляхів у папці лаби; texts — перевизначені тексти."""
    d = HIST / f"{idx:02d}-{name}"
    folder = ROOT / lab["folder"]
    for rel in files:
        src = folder / rel
        dst = d / lab["folder"] / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if rel.endswith(".svg"):
            continue
        if rel in texts:
            dst.write_text(texts[rel], encoding="utf-8", newline="\n")
        else:
            shutil.copy(src, dst)
    for rel in files:
        if rel.endswith(".svg"):
            render_cached((d / lab["folder"] / rel).with_suffix(".mmd"))
    return d


def main():
    HIST.mkdir(exist_ok=True)
    for old in HIST.iterdir():
        shutil.rmtree(old) if old.is_dir() else old.unlink()
    manifest = []

    d = HIST / "00-root"
    for rel in ROOT_FILES:
        dst = d / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / rel, dst)
    manifest.append(dict(dir=d.name, branch="main", base="", key="root",
                         message="Опис репозиторію, .gitignore, інструменти рендеру та скрипт комітів"))

    idx = 1
    base = "main"
    for lab in LABS:
        folder = ROOT / lab["folder"]
        m, n = lab["msgs"], lab["num"]
        v1 = state(lab, 0)

        def add(key, files, texts):
            nonlocal idx
            st = write_stage(idx, f"lab{n}-{key}", lab, files, texts)
            manifest.append(dict(dir=st.name, branch=lab["branch"], base=base, key=f"lab{n}-{key}",
                                 message=m[key], lab=lab["folder"], title=lab["title"]))
            idx += 1

        add("spec", lab["spec_files"], v1)
        add("model", lab["model_files"], v1)
        add("audit", ["audit.md"], {"audit.md": audit_open(read(folder / "audit.md"), lab)})
        for k in (1, 2, 3):
            add(f"fix{k}", lab["fix_files"], state(lab, k))
        adr = [p.relative_to(folder).as_posix() for p in sorted((folder / "adr").glob("*.md"))]
        add("adr", adr, {})
        allfiles = [p.relative_to(folder).as_posix() for p in sorted(folder.rglob("*")) if p.is_file()]
        add("final", allfiles, {})
        base = lab["branch"]

    (HIST / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    print(f"Готово: {len(manifest)} комітів, знімки в {HIST}")


if __name__ == "__main__":
    main()
