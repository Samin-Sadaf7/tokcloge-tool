# tokclone

**tokclone** is a token-based clone detection tool for Python codebases. It implements the pipeline you described:

1. **Lexical Analysis** → Python code to tokens (keywords, operators, identifiers, literals). Discards whitespace and comments.
2. **Token Transformation** → Normalizes identifiers and literals into canonical placeholder tokens to catch Type-II/III clones.
3. **Finding Matches** → Uses k-gram hashing + Winnowing to generate fingerprints and detect exact/near-duplicate regions.
4. **Remapping** → Maps token spans back to file paths and line ranges.
5. **Result & Evaluation** → Outputs JSON and an optional HTML report with duplication metrics and clone classes.

> Supports Type-I and Type-II clones directly; handles a subset of Type-III (edits within regions) via token normalization and windowed matching.

## Install

```bash
pip install .
# or
pipx install .
```

## Quick Start

```bash
tokclone scan src/ --min-tokens 30 --k 5 --window 4 --normalize medium --out clones.json
tokclone report clones.json --html report.html
```

## CLI

### `scan`
Scans one or more roots for `*.py` files, computes token sequences, fingerprints, and clone pairs.

```
tokclone scan <paths...> [options]

Options:
  --min-tokens INT   Minimum token length of a clone region (default: 30)
  --k INT            k-gram size for shingling (default: 5)
  --window INT       Winnowing window size (default: 4)
  --normalize {none,light,medium,aggressive}
                     Strength of token normalization (default: medium)
  --ignore PATH      Glob pattern(s) to ignore (repeatable)
  --out PATH         JSON output path (default: clones.json)
```

### `report`
Reads JSON produced by `scan` and renders an HTML report (plus a CSV).

```
tokclone report clones.json --html report.html
```

## Normalization Levels

- `none`: keep all identifiers & literals.
- `light`: normalize string/number literals only.
- `medium` (default): normalize identifiers and literals.
- `aggressive`: also collapse attribute chains and dotted names.

## How it works (high level)

- **Lexer**: Uses Python's `tokenize` to convert source into `(tok_type, tok_string, (line, col))` triples; discards whitespace/comments/encoding/newlines.
- **Normalizer**: Maps identifiers → `ID`, integers/floats → `NUM`, strings → `STR`, etc., depending on level. Preserves keywords and operators.
- **Fingerprinting**: Build k-grams of transformed tokens; hash; apply **Winnowing** to select minimal fingerprints per window, producing robust anchors.
- **Matching**: Index fingerprints by hash; for each hash that appears in ≥2 files, grow matches from anchors to contiguous token regions; filter by length.
- **Remap**: Convert token span offsets back into `(file, start_line, end_line)`.
- **Metrics**: File-level duplication %, project-wide duplication %, clone classes (groups of ≥2 matched segments).
- **Output**: JSON with all matches + summary; HTML with tables and a simple duplication bar chart.

## Limitations

- Language: Python only (this MVP). Adding more languages requires pluggable lexers.
- Type-III/IV clones detection is partial. Structural/PDG approaches are outside scope.
- Multi-repository cross-project scan works but keep an eye on memory for very large codebases.

## Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## License

MIT
