from __future__ import annotations
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Tuple, Iterable, DefaultDict
from collections import defaultdict

from .lexer import lex_python, LexToken
from .normalizer import normalize_tokens
from .fingerprint import kgrams, winnow
from .utils import iter_py_files

@dataclass
class CloneSpan:
    file: str
    start_tok: int
    end_tok: int
    start_line: int
    end_line: int

@dataclass
class ClonePair:
    a: CloneSpan
    b: CloneSpan
    length_tokens: int

@dataclass
class FileTokens:
    file: str
    tokens: List[LexToken]
    normalized: List[str]

@dataclass
class ScanConfig:
    k: int = 5
    window: int = 4
    min_tokens: int = 30
    normalize: str = "medium"
    ignore: List[str] = None

@dataclass
class ScanResult:
    files: List[str]
    pairs: List[ClonePair]
    project_duplication_pct: float
    file_duplication: Dict[str, float]

def tokenize_files(paths: Iterable[str], normalize: str, ignore: Iterable[str]) -> List[FileTokens]:
    out: List[FileTokens] = []
    for f in iter_py_files(paths, ignore_globs=ignore or ()):
        try:
            text = Path(f).read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        toks = lex_python(text)
        norm = normalize_tokens(toks, level=normalize)
        out.append(FileTokens(file=str(f), tokens=toks, normalized=norm))
    return out

def span_lines(tokens: List[LexToken], start_tok: int, end_tok: int) -> Tuple[int, int]:
    s_line = tokens[start_tok].line if start_tok < len(tokens) else tokens[-1].line
    e_line = tokens[end_tok-1].line if (end_tok-1) < len(tokens) else tokens[-1].line
    return s_line, e_line

def find_pairs(files: List[FileTokens], k: int, window: int, min_tokens: int) -> List[ClonePair]:
    # Build fingerprints index: hash -> list of (file_idx, pos)
    index: DefaultDict[int, List[Tuple[int, int]]] = defaultdict(list)
    kgram_lists: List[List[int]] = []
    for i, ft in enumerate(files):
        kg = kgrams(ft.normalized, k)
        kgram_lists.append(kg)
        fps = winnow(kg, window)
        for h, pos in fps:
            index[h].append((i, pos))

    # Grow matches from shared fingerprints
    pairs: List[ClonePair] = []
    seen: set = set()
    for h, locs in index.items():
        if len(locs) < 2:
            continue
        # compare all pairs with same fingerprint
        for i in range(len(locs)):
            for j in range(i+1, len(locs)):
                fi, pi = locs[i]
                fj, pj = locs[j]
                if fi == fj:
                    continue
                key = (min(fi,fj), max(fi,fj), pi, pj)
                if key in seen:
                    continue
                seen.add(key)
                a = files[fi]
                b = files[fj]
                # Extend match left and right in normalized token space
                # Start at token pos pi .. pi+k, pj .. pj+k
                li = pi
                lj = pj
                ri = pi + k
                rj = pj + k
                # extend left
                while li > 0 and lj > 0 and a.normalized[li-1] == b.normalized[lj-1]:
                    li -= 1
                    lj -= 1
                # extend right
                while ri < len(a.normalized) and rj < len(b.normalized) and a.normalized[ri] == b.normalized[rj]:
                    ri += 1
                    rj += 1
                length = ri - li
                if length >= min_tokens:
                    s_line_a, e_line_a = span_lines(a.tokens, li, ri)
                    s_line_b, e_line_b = span_lines(b.tokens, lj, rj)
                    pairs.append(ClonePair(
                        a=CloneSpan(file=a.file, start_tok=li, end_tok=ri, start_line=s_line_a, end_line=e_line_a),
                        b=CloneSpan(file=b.file, start_tok=lj, end_tok=rj, start_line=s_line_b, end_line=e_line_b),
                        length_tokens=length
                    ))
    return pairs

def compute_duplication(files: List[FileTokens], pairs: List[ClonePair]) -> Tuple[float, Dict[str, float]]:
    # mark duplicated token indices per file
    dup_tokens: Dict[str, set] = {f.file: set() for f in files}
    for p in pairs:
        for idx in range(p.a.start_tok, p.a.end_tok):
            dup_tokens[p.a.file].add(idx)
        for idx in range(p.b.start_tok, p.b.end_tok):
            dup_tokens[p.b.file].add(idx)
    per_file = {}
    all_dup = 0
    all_total = 0
    file_map = {f.file: f for f in files}
    for f in files:
        total = len(f.normalized)
        dup = len(dup_tokens[f.file])
        per_file[f.file] = (dup / total * 100.0) if total else 0.0
        all_dup += dup
        all_total += total
    project_pct = (all_dup / all_total * 100.0) if all_total else 0.0
    return project_pct, per_file

def scan_paths(paths: Iterable[str], config: ScanConfig) -> ScanResult:
    files = tokenize_files(paths, normalize=config.normalize, ignore=config.ignore or ())
    pairs = find_pairs(files, k=config.k, window=config.window, min_tokens=config.min_tokens)
    project_pct, per_file = compute_duplication(files, pairs)
    return ScanResult(
        files=[f.file for f in files],
        pairs=pairs,
        project_duplication_pct=project_pct,
        file_duplication=per_file
    )
