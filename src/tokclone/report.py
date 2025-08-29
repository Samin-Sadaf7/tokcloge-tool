from __future__ import annotations
from dataclasses import asdict
from typing import Dict, List, Any
import json
from pathlib import Path

HTML_TEMPLATE = """<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>tokclone report</title>
<style>
body { font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; margin: 2rem; }
h1,h2 { margin: 0.2rem 0; }
table { border-collapse: collapse; width: 100%; margin-top: 1rem; }
th, td { border: 1px solid #ddd; padding: 6px 8px; text-align: left; font-size: 14px; }
tr:nth-child(even) { background: #fafafa; }
.badge { display:inline-block; padding:2px 8px; border-radius: 999px; background:#eee; font-size:12px; }
.mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
.summary { display:flex; gap:1rem; margin:1rem 0; }
.card { border:1px solid #ddd; padding:1rem; border-radius:12px; }
.progress { background:#eee; height:10px; border-radius:999px; overflow:hidden; }
.progress>div { height:100%; background:#6aa84f; width:0; }
.small { color:#666; font-size:12px; }
.path { font-size:12px; color:#333; }
</style>
</head>
<body>
<h1>tokclone — Clone Report</h1>
<div class="summary">
  <div class="card">
    <div>Total duplication</div>
    <div class="badge">{project_duplication_pct:.2f}%</div>
    <div class="small">across {file_count} files</div>
  </div>
  <div class="card" style="flex:1">
    <div>Per-file duplication</div>
    <div class="progress"><div style="width:{project_duplication_pct:.2f}%"></div></div>
    <div class="small">Green bar shows overall duplicate ratio</div>
  </div>
</div>

<h2>Clone pairs ({pair_count})</h2>
<table>
  <thead><tr><th>#</th><th>File A (lines)</th><th>File B (lines)</th><th>Length (tokens)</th></tr></thead>
  <tbody>
  {rows}
  </tbody>
</table>

<h2>Files ({file_count})</h2>
<table>
  <thead><tr><th>File</th><th>Duplication %</th></tr></thead>
  <tbody>
  {file_rows}
  </tbody>
</table>

</body>
</html>
"""

def write_json(data: Dict[str, Any], path: str):
    Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")

def render_html(result: Dict[str, Any], path: str):
    rows = []
    for i, p in enumerate(result["pairs"], 1):
        a = p["a"]
        b = p["b"]
        rows.append(f"<tr><td>{i}</td><td><div class='path'>{a['file']}</div><div class='small'>L{a['start_line']}–L{a['end_line']}</div></td><td><div class='path'>{b['file']}</div><div class='small'>L{b['start_line']}–L{b['end_line']}</div></td><td>{p['length_tokens']}</td></tr>")
    file_rows = []
    for f, pct in sorted(result["file_duplication"].items(), key=lambda x: -x[1]):
        file_rows.append(f"<tr><td class='path'>{f}</td><td>{pct:.2f}%</td></tr>")
    html = HTML_TEMPLATE.format(
        pair_count=len(result["pairs"]),
        project_duplication_pct=result["project_duplication_pct"],
        file_count=len(result["files"]),
        rows="\n".join(rows),
        file_rows="\n".join(file_rows)
    )
    Path(path).write_text(html, encoding="utf-8")
