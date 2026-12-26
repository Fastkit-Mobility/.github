"""Draw profile/benchmark.png from fastmob_benchmarks' published comparisons.csv.

Usage: python make_chart.py path/to/comparisons.csv   (needs playwright + chromium)
"""
import csv
import math
import os
import sys
from pathlib import Path
from statistics import geometric_mean

from playwright.sync_api import sync_playwright

best = {}
for r in csv.DictReader(open(sys.argv[1])):
    if (r["library"], r["fastmob_backend"], r["threads"], r["order"], r["comparison_mode"]) != (
        "skmob", "pandas", "1", "indexed", "default") or r["correctness"] != "pass" or not r["speedup"]:
        continue
    if r["operation"] not in best or int(r["size"]) > int(best[r["operation"]]["size"]):
        best[r["operation"]] = r
rows = sorted(best.values(), key=lambda r: -float(r["speedup"]))
speedups = [float(r["speedup"]) for r in rows]


def fmt(s):
    return f"{s:.0f} s" if s >= 100 else f"{s:.1f} s" if s >= 1 else f"{s * 1000:.0f} ms" if s >= 0.01 else f"{s * 1000:.1f} ms"


times = [float(r[k]) for r in rows for k in ("fastmob_seconds", "library_seconds")]
lo, hi = math.floor(math.log10(min(times))), math.ceil(math.log10(max(times)))
X0, W, TOP, H = 330, 560, 190, 74


def x(s):
    return X0 + W * (math.log10(s) - lo) / (hi - lo)


end = TOP + H * len(rows)
out = []
for e in range(lo, hi + 1):
    v = 10.0 ** e
    label = f"{v:g} s" if v >= 1 else f"{v * 1000:g} ms"
    out.append(f'<line x1="{x(v)}" y1="{TOP}" x2="{x(v)}" y2="{end}" stroke="#eeeef0"/>'
               f'<text x="{x(v)}" y="{TOP - 10}" text-anchor="middle" class="axis">{label}</text>')
for i, r in enumerate(rows):
    y = TOP + H * i
    name = r["operation"].replace("_", " ").capitalize()
    lib, fast = float(r["library_seconds"]), float(r["fastmob_seconds"])
    if i:
        out.append(f'<line x1="30" y1="{y}" x2="1070" y2="{y}" stroke="#dcdce0"/>')
    out.append(f'<text x="30" y="{y + 43}" class="op">{name}</text>'
               f'<rect x="{X0}" y="{y + 10}" width="{x(lib) - X0}" height="24" rx="12" fill="#4f6d99"/>'
               f'<text x="{x(lib) + 10}" y="{y + 28}" class="val" fill="#32486b">{fmt(lib)}</text>'
               f'<rect x="{X0}" y="{y + 40}" width="{x(fast) - X0}" height="24" rx="12" fill="#ffcc00" stroke="#101115" stroke-width="2"/>'
               f'<text x="{x(fast) + 10}" y="{y + 58}" class="val">{fmt(fast)}</text>'
               f'<rect x="958" y="{y + 18}" width="112" height="38" rx="19" fill="#101115"/>'
               f'<text x="1014" y="{y + 45}" text-anchor="middle" class="badge">{float(r["speedup"]):,.0f}×</text>')

ly = end + 36
height = ly + 30
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="{height}" viewBox="0 0 1100 {height}">
<rect width="1100" height="{height}" rx="18" fill="#fff"/>
<text x="30" y="58" class="title">{geometric_mean(speedups):.0f}× faster than scikit-mobility</text>
<rect x="30" y="74" width="74" height="5" rx="2.5" fill="#ffcc00"/>
<text x="30" y="112" class="sub">Geometric mean of {len(rows)} operations. fastmob 0.3.4 (pandas), 1 thread, unsorted input, Xeon Silver 4316.</text>
<text x="30" y="138" class="sub">Mean runtime, log scale: a shorter bar is faster.</text>
{"".join(out)}
<rect x="30" y="{ly - 14}" width="34" height="18" rx="9" fill="#4f6d99"/><text x="74" y="{ly}" class="leg">scikit-mobility 1.3.1</text>
<rect x="260" y="{ly - 14}" width="34" height="18" rx="9" fill="#ffcc00" stroke="#101115" stroke-width="2"/><text x="304" y="{ly}" class="leg">Fastkit-Mobility</text>
</svg>'''
page_html = f'''<style>
@import url("https://fonts.googleapis.com/css2?family=Lato:wght@400;700;900&display=block");
body{{margin:0}} svg{{display:block;font-family:Lato,sans-serif;fill:#101115}}
.title{{font-size:36px;font-weight:900}} .sub{{font-size:19px;fill:#6b6e7a}} .axis{{font-size:15px;font-weight:700;fill:#a0a2ac}}
.op{{font-size:20px;font-weight:900}} .val{{font-size:17px;font-weight:900}} .badge{{font-size:21px;font-weight:900;fill:#ffcc00}}
.leg{{font-size:16px;font-weight:700;fill:#3c3f49}}</style>{svg}'''

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None)
    page = browser.new_page(viewport={"width": 1100, "height": height}, device_scale_factor=2)
    page.set_content(page_html, wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    assert page.evaluate("document.fonts.check('900 20px Lato')"), "Lato did not load"
    page.locator("svg").screenshot(path=Path(__file__).parents[1] / "profile/benchmark.png", omit_background=True)
    browser.close()
print(len(rows), geometric_mean(speedups), min(speedups), max(speedups))
