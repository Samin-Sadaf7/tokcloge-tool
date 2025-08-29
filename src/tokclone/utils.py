from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Tuple

PY_EXTS = {".py"}

def iter_py_files(paths: Iterable[str], ignore_globs: Iterable[str] = ()):  # type: ignore
    for p in paths:
        pth = Path(p)
        if pth.is_file() and pth.suffix in PY_EXTS:
            yield pth
        elif pth.is_dir():
            for f in pth.rglob("*.py"):
                if any(f.match(g) for g in ignore_globs):
                    continue
                yield f
