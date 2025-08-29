from tokclone.detector import scan_paths, ScanConfig

def test_scan_smoke(tmp_path):
    a = tmp_path / "a.py"
    b = tmp_path / "b.py"
    a.write_text("""def add(x, y):
    return x + y

def foo():
    return add(1, 2)
""", encoding="utf-8")
    b.write_text("""def sum_values(a, b):
    return a + b

def bar():
    return sum_values(1, 2)
""", encoding="utf-8")

    cfg = ScanConfig(k=3, window=4, min_tokens=5, normalize="medium")
    res = scan_paths([str(tmp_path)], cfg)
    assert isinstance(res.project_duplication_pct, float)
