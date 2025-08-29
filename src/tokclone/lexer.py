from __future__ import annotations
import io
import tokenize
from dataclasses import dataclass
from typing import List, Tuple

# Token record after lexing (pre-normalization)
@dataclass
class LexToken:
    kind: str   # e.g., NAME, NUMBER, STRING, OP, KEYWORD
    text: str
    line: int
    col: int

PY_KEYWORDS = {
    # Subset; tokenize already marks NAME, we'll elevate to KEYWORD for these
    'False','None','True','and','as','assert','async','await','break','class','continue','def','del','elif','else','except',
    'finally','for','from','global','if','import','in','is','lambda','nonlocal','not','or','pass','raise','return','try','while','with','yield'
}

def lex_python(source: str) -> List[LexToken]:
    out: List[LexToken] = []
    reader = io.StringIO(source).readline
    for tok in tokenize.generate_tokens(reader):
        tok_type = tok.type
        tok_str = tok.string
        (line, col) = tok.start

        # Skip ignorable
        if tok_type in (tokenize.ENCODING, tokenize.NL, tokenize.NEWLINE, tokenize.ENDMARKER, tokenize.INDENT, tokenize.DEDENT):
            continue
        if tok_type == tokenize.COMMENT:
            continue

        if tok_type == tokenize.NAME:
            kind = 'KEYWORD' if tok_str in PY_KEYWORDS else 'NAME'
        elif tok_type == tokenize.OP:
            kind = 'OP'
        elif tok_type == tokenize.STRING:
            kind = 'STRING'
        elif tok_type == tokenize.NUMBER:
            kind = 'NUMBER'
        else:
            # Fallback to the tokenize type name
            kind = tokenize.tok_name.get(tok_type, str(tok_type))

        out.append(LexToken(kind=kind, text=tok_str, line=line, col=col))
    return out
