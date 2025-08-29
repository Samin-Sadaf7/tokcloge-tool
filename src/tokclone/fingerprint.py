from __future__ import annotations
from typing import Iterable, List, Tuple, Dict, DefaultDict
from collections import defaultdict
import hashlib

def rolling_hash(tokens: List[str], start: int, k: int) -> int:
    # Simple stable hash for a k-gram (join with space)
    s = " ".join(tokens[start:start+k]).encode("utf-8")
    return int(hashlib.sha1(s).hexdigest(), 16)  # large integer

def kgrams(tokens: List[str], k: int) -> List[int]:
    if len(tokens) < k:
        return []
    return [rolling_hash(tokens, i, k) for i in range(len(tokens)-k+1)]

def winnow(hashes: List[int], window: int) -> List[Tuple[int, int]]:
    """Return list of (hash, position) fingerprints using winnowing.
    Picks the rightmost minimal hash in each window.
    """
    if window <= 0 or not hashes:
        return []
    selected: List[Tuple[int, int]] = []
    min_val = None
    min_pos = -1
    for i in range(len(hashes) - window + 1):
        # find min in window
        win = hashes[i:i+window]
        local_min = min(win)
        # rightmost position of local_min within this window
        # position in the full sequence:
        local_pos = i + (len(win) - 1 - win[::-1].index(local_min))
        if min_val != local_min or min_pos != local_pos:
            selected.append((local_min, local_pos))
            min_val, min_pos = local_min, local_pos
    return selected
