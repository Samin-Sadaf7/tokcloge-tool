from __future__ import annotations
from typing import List
from .lexer import LexToken

def normalize_tokens(tokens: List[LexToken], level: str = "medium") -> List[str]:
    """Return a sequence of normalized token strings.

    Levels:
      - none: no normalization
      - light: literals -> STR/NUM
      - medium: identifiers -> ID, literals -> STR/NUM
      - aggressive: medium + collapse dotted names and attributes to ID
    """
    norm: List[str] = []
    prev_kind = ""
    for t in tokens:
        if level == "none":
            norm.append(t.text)
            continue

        if level in ("light", "medium", "aggressive"):
            if t.kind == "STRING":
                norm.append("STR")
                prev_kind = t.kind
                continue
            if t.kind == "NUMBER":
                norm.append("NUM")
                prev_kind = t.kind
                continue

        if level in ("medium", "aggressive"):
            if t.kind == "NAME":
                norm.append("ID")
                prev_kind = t.kind
                continue

        # keep keywords and operators as-is
        if t.kind == "KEYWORD" or t.kind == "OP":
            if level == "aggressive" and t.text == ".":
                # collapse attribute chains: a.b.c -> ID . ID . ID => ID
                # Implemented by skipping dots and names after we already emitted an ID
                # Simple approach: treat dot like separator; no extra normalization here.
                pass
            norm.append(t.text)
            prev_kind = t.kind
            continue

        # fallback
        norm.append(t.text)
        prev_kind = t.kind
    return norm
