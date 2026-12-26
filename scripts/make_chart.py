"""Draw profile/benchmark.png from fastmob_benchmarks' published results.

Usage: python make_chart.py published/<host>/   (needs playwright + chromium)

Presorted input, pandas backend, 1 thread. Pairs are the ones the benchmark repository counts as the same task
(equivalence levels A, B, C). Each row uses one input size: the one the most libraries completed, then the largest.
"""
import collections
import csv
import math
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

host = Path(sys.argv[1])
LIBS = {"skmob": ("scikit-mobility", "#4f6d99"), "movingpandas": ("movingpandas", "#d9483b"),
        "pymove": ("PyMove", "#2a9d6f"), "ptrail": ("PTRAIL", "#8e5bc0"), "humobi": ("HuMobi", "#e8833a"),
        "transbigdata": ("TransBigData", "#2bb3c9"), "tracktable": ("Tracktable", "#9a7b5f"),
        "trackintel": ("trackintel", "#d65c9e")}

levels = {(r["suite"], r["operation"], r["library"]): r["level"]
          for r in csv.DictReader(open(host / "equivalence_levels.csv"))}
# (suite, operation) -> size -> library -> (library seconds, fastmob seconds, level, is default mode)
data = collections.defaultdict(lambda: collections.defaultdict(dict))
for r in csv.DictReader(open(host / "comparisons.csv")):
    level = levels.get((r["suite"], r["operation"], r["library"]))
    if (level not in ("A", "B", "C") or (r["fastmob_backend"], r["threads"], r["order"]) != ("pandas", "1", "presorted")
            or (r["fastmob_status"], r["library_status"]) != ("ok", "ok")
            or not r["library_seconds"] or not r["fastmob_seconds"]):
        continue
    cell = data[r["suite"], r["operation"]][int(r["size"])]
    default = r["comparison_mode"] == "default"
    if r["library"] not in cell or default:
        cell[r["library"]] = (float(r["library_seconds"]), float(r["fastmob_seconds"]), level, default)

rows = []
for (suite, op), sizes in data.items():
    size = max(sizes, key=lambda s: (len(sizes[s]), s))
    rows.append((suite, op, size, sizes[size]))
rows.sort(key=lambda r: (r[0], -len(r[3]), r[1]))
assert rows, "no comparisons selected"
used = [k for k in LIBS if any(k in r[3] for r in rows)]
unknown = {k for r in rows for k in r[3]} - set(LIBS)
assert not unknown, unknown

times = [t for r in rows for v in r[3].values() for t in v[:2]]
lo, hi = math.floor(math.log10(min(times))), math.ceil(math.log10(max(times)))
X0, W, H = 390, 670, 30


def x(s):
    return X0 + W * (math.log10(s) - lo) / (hi - lo)


def size_label(n):
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}k"


def dot(cx, cy, color, level):
    if level == "C":
        return f'<circle cx="{cx}" cy="{cy}" r="6" fill="none" stroke="{color}" stroke-width="3"/>'
    return f'<circle cx="{cx}" cy="{cy}" r="7.5" fill="{color}"/>'


def fast_mark(cx, cy):
    return f'<rect x="{cx - 9}" y="{cy - 9}" width="18" height="18" rx="6" fill="#ffcc00" stroke="#101115" stroke-width="2"/>'


out, grid, y, suite = [], [], 150, None
for s, op, size, libs in rows:
    if s != suite:
        suite = s
        y += 46
        out.append(f'<text x="30" y="{y - 12}" class="suite">{s.capitalize()}</text>'
                   f'<rect x="30" y="{y - 4}" width="44" height="4" rx="2" fill="#ffcc00"/>')
        for e in range(lo, hi + 1):
            v = 10.0 ** e
            label = f"{v:g} s" if v >= 1 else f"{v * 1000:g} ms"
            out.append(f'<text x="{x(v)}" y="{y - 12}" text-anchor="middle" class="axis">{label}</text>')
        y += 8
        start = y
        grid.append([start, start])
    cy = y + H / 2
    fast = [v[1] for v in libs.values()]
    fast = sum(fast) / len(fast)
    points = [x(fast)] + [x(v[0]) for v in libs.values()]
    out.append(f'<line x1="30" y1="{y + H}" x2="1070" y2="{y + H}" stroke="#ececef"/>'
               f'<text x="30" y="{cy + 5}" class="op">{op.replace("_", " ").capitalize()}</text>'
               f'<text x="{X0 - 30}" y="{cy + 5}" text-anchor="end" class="size">{size_label(size)}</text>'
               f'<line x1="{min(points)}" y1="{cy}" x2="{max(points)}" y2="{cy}" stroke="#d5d6dc" stroke-width="3" stroke-linecap="round"/>')
    out += [dot(x(libs[k][0]), cy, LIBS[k][1], libs[k][2]) for k in used if k in libs]
    out.append(fast_mark(x(fast), cy))
    y += H
    grid[-1][1] = y

back = "".join(f'<line x1="{x(10.0 ** e)}" y1="{a}" x2="{x(10.0 ** e)}" y2="{b}" stroke="#e8e8ec"/>'
               for a, b in grid for e in range(lo, hi + 1))
legend, lx, ly = [], 30, y + 40
for name, color in [("Fastkit-Mobility", None)] + [LIBS[k] for k in used]:
    width = 40 + len(name) * 9.2
    if lx + width > 1070:
        lx, ly = 30, ly + 30
    legend.append((fast_mark(lx + 9, ly - 5) if color is None else dot(lx + 9, ly - 5, color, "A"))
                  + f'<text x="{lx + 26}" y="{ly}" class="leg">{name}</text>')
    lx += width + 16
ly += 32
legend.append(dot(39, ly - 5, "#6b6e7a", "C") + f'<text x="56" y="{ly}" class="leg">Open circle: similar output, not identical</text>')
height = ly + 28
libraries = len(used)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="{height}" viewBox="0 0 1100 {height}">
<rect width="1100" height="{height}" rx="18" fill="#fff"/>
<text x="30" y="56" class="title">Fastkit-Mobility and {libraries} other mobility libraries</text>
<rect x="30" y="72" width="74" height="5" rx="2.5" fill="#ffcc00"/>
<text x="30" y="108" class="sub">Mean runtime on a log scale, further left is faster. fastmob 0.3.4 (pandas), 1 thread, presorted input, Xeon Silver 4316.</text>
<text x="30" y="134" class="sub">The grey figure beside each operation is its input size in rows.</text>
{back}{"".join(out)}{"".join(legend)}
</svg>'''
page_html = f'''<style>
@import url("https://fonts.googleapis.com/css2?family=Lato:wght@400;700;900&display=block");
body{{margin:0}} svg{{display:block;font-family:Lato,sans-serif;fill:#101115}}
.title{{font-size:32px;font-weight:900}} .sub{{font-size:17px;fill:#6b6e7a}} .axis{{font-size:14px;font-weight:700;fill:#a0a2ac}}
.suite{{font-size:22px;font-weight:900}} .op{{font-size:15px;font-weight:700}} .size{{font-size:13px;fill:#a0a2ac}}
.leg{{font-size:15px;font-weight:700;fill:#3c3f49}}</style>{svg}'''

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None)
    page = browser.new_page(viewport={"width": 1100, "height": height}, device_scale_factor=2)
    page.set_content(page_html, wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    assert page.evaluate("document.fonts.check('900 20px Lato')"), "Lato did not load"
    page.locator("svg").screenshot(path=Path(__file__).parents[1] / "profile/benchmark.png", omit_background=True)
    browser.close()
print(len(rows), "operations;", used)
print("fastmob not fastest:", [(r[1], k) for r in rows for k, v in r[3].items() if v[0] <= v[1]])
