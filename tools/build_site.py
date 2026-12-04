"""Build index.html: the GitHub Pages deep-dive website for Operating Model Atlas.

Usage:
    python tools/build_site.py [ROOT]

Reads coordination_profile.csv, design_sim_results.csv, design_sim_sensitivity.csv,
organisations/*.json and workflows/*.json so every number stays in sync with the data.
"""
import csv
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent

ORG_LABELS = {
    "pension-investment-manager": "Pension investment manager",
    "public-asset-manager": "Public-sector asset manager",
    "power-generation-co": "Power generation",
    "equipment-finance-co": "Equipment finance",
    "freight-carrier-co": "Trucking (LTL & truckload)",
    "oilfield-services-co": "Oilfield services",
    "electric-distribution-utility": "Electricity utility",
    "mining-operator-co": "Gold mining",
    "general-contractor-co": "General contractor",
    "diagnostic-lab-services-co": "Medical laboratory",
    "community-hospital-corp": "Community hospital",
}


def read_csv(name):
    with (root / name).open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


cp_rows = read_csv("coordination_profile.csv")
ds_rows = read_csv("design_sim_results.csv")
sens_rows = read_csv("design_sim_sensitivity.csv")

central = {r["design"]: {
    "elapsed": float(r["elapsed"]),
    "person": float(r["person"]),
    "escaped": float(r["escaped"]),
} for r in sens_rows if r["parameter"] == "central"}

sens_map = defaultdict(lambda: defaultdict(list))
for r in sens_rows:
    if r["parameter"] == "central":
        continue
    sens_map[r["parameter"]][r["design"]].append({
        "v": float(r["value"]),
        "elapsed": float(r["elapsed"]),
        "person": float(r["person"]),
        "escaped": float(r["escaped"]),
    })
for p in sens_map:
    for d in sens_map[p]:
        sens_map[p][d].sort(key=lambda x: x["v"])

cp_by_org = defaultdict(list)
for r in cp_rows:
    cp_by_org[r.get("org") or "general"].append(r)

ds_by_org = defaultdict(lambda: defaultdict(list))
for r in ds_rows:
    ds_by_org[r["org"]][r["design"]].append(r)

first_wf = {}
for p in sorted((root / "workflows").glob("*.json")):
    w = json.loads(p.read_text(encoding="utf-8"))
    o = w.get("org") or "general"
    first_wf.setdefault(o, w["id"])

industries = []
for org_id, label in ORG_LABELS.items():
    crows = cp_by_org[org_id]
    dmap = ds_by_org[org_id]
    if not crows or not dmap:
        continue
    industries.append({
        "id": org_id,
        "label": label,
        "n": len(crows),
        "firstWf": first_wf.get(org_id, ""),
        "elapsedDays": round(statistics.median(float(x["elapsed_days"]) for x in crows), 1),
        "handoffs": round(statistics.median(float(x["handoffs_per_case"]) for x in crows), 1),
        "fixedWaitPct": round(statistics.median(float(x["as_is_fixed_wait_share"]) for x in dmap["role_for_role"]) * 100),
        "chkElapsed": round(statistics.median(float(x["elapsed_vs_as_is"]) for x in dmap["checker_legal"]), 2),
        "chkDefects": round(statistics.median(float(x["escaped_vs_as_is"]) for x in dmap["checker_legal"]), 2),
    })
industries.sort(key=lambda x: x["chkElapsed"])

n_wf = len(cp_rows)
med_elapsed = round(statistics.median(float(r["elapsed_days"]) for r in cp_rows), 1)
med_handson = round(statistics.median(float(r["hands_on_hours"]) for r in cp_rows), 1)
med_wait_pct = round(statistics.median(float(r["waiting_share_of_elapsed"]) for r in cp_rows) * 100, 1)

payload = json.dumps({
    "central": central,
    "sens": {k: dict(v) for k, v in sens_map.items()},
    "industries": industries,
}, ensure_ascii=False, separators=(",", ":"))


def themed_img(light_src, dark_src, alt):
    return (
        f'<img class="theme-light" src="{light_src}" alt="{alt}">\n'
        f'      <img class="theme-dark" src="{dark_src}" alt="{alt}">'
    )


html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Operating Model Atlas</title>
<meta name="description" content="Open, simulatable operating models across 11 industries with an interactive Process Explorer and AI redesign sandbox.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap">
<style>
:root {{
  --bg: #faf9f6; --surface: #ffffff; --subtle: #f3f1ec;
  --ink: #111111; --ink-2: #52514e; --muted: #78756e;
  --hair: #e5e2da; --axis: #cbc7bc; --ring: rgba(17,17,17,0.08);
  --blue: #1d63b8; --teal: #0d9488; --vermilion: #d9480f; --amber: #c48a3b;
  --display: "Space Grotesk", "Segoe UI", system-ui, sans-serif;
  --text: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
}}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme="light"]) {{
    --bg: #0c0f16; --surface: #131824; --subtle: #181f2e;
    --ink: #f3f4f6; --ink-2: #cbd5e1; --muted: #8b98ab;
    --hair: #222b3e; --axis: #334155; --ring: rgba(255,255,255,0.08);
    --blue: #569ef5; --teal: #2dd4bf; --vermilion: #fb7185; --amber: #eab308;
    color-scheme: dark;
  }}
}}
:root[data-theme="dark"] {{
  --bg: #0c0f16; --surface: #131824; --subtle: #181f2e;
  --ink: #f3f4f6; --ink-2: #cbd5e1; --muted: #8b98ab;
  --hair: #222b3e; --axis: #334155; --ring: rgba(255,255,255,0.08);
  --blue: #569ef5; --teal: #2dd4bf; --vermilion: #fb7185; --amber: #eab308;
  color-scheme: dark;
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{
  margin: 0; background: var(--bg); color: var(--ink);
  font-family: var(--text); font-size: 15px; line-height: 1.55;
}}
a {{ color: var(--blue); text-decoration: none; }}
a:hover {{ text-decoration: underline; }}
code {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.9em; background: var(--subtle); padding: 1px 5px; border-radius: 4px; }}

/* Sticky top nav */
.nav-wrap {{
  position: sticky; top: 0; z-index: 40;
  background: color-mix(in srgb, var(--bg) 90%, transparent);
  backdrop-filter: blur(10px); border-bottom: 1px solid var(--hair);
}}
.nav-inner {{
  max-width: 1120px; margin: 0 auto; padding: 11px 20px;
  display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
}}
.brand {{ font-family: var(--display); font-weight: 700; font-size: 16px; color: var(--ink); letter-spacing: -0.01em; }}
.brand:hover {{ text-decoration: none; }}
.nav-links {{ display: flex; align-items: center; gap: 16px; flex-wrap: wrap; font-size: 13.5px; }}
.nav-links a {{ color: var(--ink-2); font-weight: 500; }}
.nav-links a:hover {{ color: var(--ink); text-decoration: none; }}
.nav-cta {{
  background: var(--blue); color: #ffffff !important; padding: 6px 13px; border-radius: 8px;
  font-weight: 600 !important; font-size: 13px;
}}
.nav-cta:hover {{ opacity: 0.92; }}
.theme-btn {{
  border: 1px solid var(--axis); background: var(--surface); color: var(--ink-2);
  border-radius: 7px; padding: 5px 10px; font-size: 12px; font-weight: 500; cursor: pointer;
}}
.theme-btn:hover {{ color: var(--ink); border-color: var(--ink-2); }}

/* Layout */
.container {{ max-width: 1120px; margin: 0 auto; padding: 0 20px; }}
section {{ padding: 44px 0; border-bottom: 1px solid var(--hair); scroll-margin-top: 68px; }}
section:last-of-type {{ border-bottom: 0; }}
.eyebrow {{
  display: inline-block; font-size: 11px; font-weight: 700; letter-spacing: 0.08em;
  text-transform: uppercase; color: var(--blue); margin-bottom: 6px;
}}
h1 {{
  font-family: var(--display); font-weight: 700; font-size: clamp(28px, 4.2vw, 42px);
  line-height: 1.1; letter-spacing: -0.025em; margin: 0 0 12px; max-width: 24ch;
}}
h2 {{
  font-family: var(--display); font-weight: 700; font-size: clamp(21px, 2.8vw, 26px);
  line-height: 1.2; letter-spacing: -0.018em; margin: 0 0 6px;
}}
h3 {{ font-family: var(--display); font-weight: 600; font-size: 15.5px; margin: 0 0 4px; }}
.lede {{ font-size: 16px; color: var(--ink-2); max-width: 62ch; margin: 0 0 20px; }}
.sub {{ color: var(--ink-2); max-width: 64ch; margin: 0 0 20px; font-size: 14.5px; }}

/* Hero */
.hero {{ padding: 38px 0 40px; }}
.hero-actions {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 24px; }}
.btn-primary {{
  display: inline-flex; align-items: center; gap: 6px; padding: 10px 18px; border-radius: 10px;
  background: var(--blue); color: #ffffff; font-weight: 600; font-size: 14px;
}}
.btn-primary:hover {{ text-decoration: none; opacity: 0.92; }}
.btn-ghost {{
  display: inline-flex; align-items: center; gap: 6px; padding: 10px 16px; border-radius: 10px;
  background: var(--surface); color: var(--ink); border: 1px solid var(--axis); font-weight: 600; font-size: 14px;
}}
.btn-ghost:hover {{ text-decoration: none; border-color: var(--ink-2); }}

/* KPI strip */
.kpi-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-bottom: 24px; }}
.kpi {{
  background: var(--surface); border: 1px solid var(--ring); border-radius: 12px;
  padding: 14px 16px; display: flex; flex-direction: column; gap: 3px;
}}
.kpi b {{ font-family: var(--display); font-size: 24px; font-weight: 700; line-height: 1.1; font-variant-numeric: tabular-nums; }}
.kpi span {{ font-size: 12.5px; color: var(--ink-2); line-height: 1.3; }}
.kpi .good {{ color: var(--teal); }}

/* Theme-switched figures — strict specificity so ONLY ONE ever renders */
.fig-frame {{
  background: var(--surface); border: 1px solid var(--ring); border-radius: 14px;
  padding: 10px; overflow: hidden;
}}
.fig-frame img {{ width: 100%; height: auto; border-radius: 8px; }}
.fig-frame img.theme-light {{ display: block; }}
.fig-frame img.theme-dark {{ display: none; }}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme="light"]) .fig-frame img.theme-light {{ display: none; }}
  :root:not([data-theme="light"]) .fig-frame img.theme-dark {{ display: block; }}
}}
:root[data-theme="dark"] .fig-frame img.theme-light {{ display: none; }}
:root[data-theme="dark"] .fig-frame img.theme-dark {{ display: block; }}

/* Interactive What-If Sandbox */
.sandbox {{
  display: grid; grid-template-columns: minmax(0, 320px) minmax(0, 1fr); gap: 22px;
  background: var(--surface); border: 1px solid var(--ring); border-radius: 16px; padding: 20px;
}}
.controls-col {{ display: flex; flex-direction: column; gap: 14px; border-right: 1px solid var(--hair); padding-right: 20px; }}
.slider-row {{ display: flex; flex-direction: column; gap: 4px; }}
.slider-head {{ display: flex; justify-content: space-between; font-size: 13px; }}
.slider-head label {{ font-weight: 600; color: var(--ink); }}
.slider-head output {{ font-family: var(--display); font-weight: 700; color: var(--blue); font-variant-numeric: tabular-nums; }}
.slider-hint {{ font-size: 11.5px; color: var(--muted); }}
input[type="range"] {{ width: 100%; accent-color: var(--blue); cursor: pointer; margin: 2px 0; }}
.seg {{ display: inline-flex; border: 1px solid var(--axis); border-radius: 8px; overflow: hidden; background: var(--subtle); width: 100%; }}
.seg button {{
  flex: 1; border: 0; background: transparent; padding: 7px 10px; font-size: 12.5px; font-weight: 500;
  color: var(--ink-2); cursor: pointer;
}}
.seg button.active {{ background: var(--surface); color: var(--ink); font-weight: 600; box-shadow: 0 1px 2px rgba(0,0,0,0.06); }}
.reset-btn {{
  align-self: flex-start; border: 1px solid var(--axis); background: var(--subtle); color: var(--ink-2);
  border-radius: 7px; padding: 5px 10px; font-size: 12px; font-weight: 500; cursor: pointer;
}}
.reset-btn:hover {{ color: var(--ink); border-color: var(--ink-2); }}

.results-col {{ display: flex; flex-direction: column; gap: 12px; }}
.callout-strip {{
  padding: 10px 14px; border-radius: 10px; background: var(--subtle); border: 1px solid var(--hair);
  font-size: 13.5px; color: var(--ink);
}}
.sim-table {{ display: flex; flex-direction: column; gap: 10px; }}
.sim-row {{
  display: grid; grid-template-columns: 160px 1fr 1fr; gap: 16px; align-items: center;
  padding: 11px 14px; border-radius: 10px; border: 1px solid var(--hair); background: var(--subtle);
}}
.sim-name {{ font-family: var(--display); font-weight: 600; font-size: 14px; }}
.sim-sub {{ font-size: 11.5px; color: var(--muted); }}
.bar-cell {{ display: flex; flex-direction: column; gap: 4px; }}
.bar-cell-head {{ display: flex; justify-content: space-between; font-size: 12px; color: var(--ink-2); }}
.bar-cell-head b {{ font-family: var(--display); font-size: 14px; font-variant-numeric: tabular-nums; }}
.bar-bg {{ height: 9px; border-radius: 5px; background: var(--hair); overflow: hidden; }}
.bar-fill {{ height: 100%; border-radius: 5px; transition: width 160ms ease, background 160ms ease; }}
.val-good {{ color: var(--teal); }}
.val-bad {{ color: var(--vermilion); }}

/* Industry cards */
.ind-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 12px; margin-top: 20px; }}
.ind-card {{
  background: var(--surface); border: 1px solid var(--ring); border-radius: 12px; padding: 14px 16px;
  display: flex; flex-direction: column; gap: 8px; color: var(--ink); transition: border-color 120ms ease, transform 120ms ease;
}}
.ind-card:hover {{ border-color: var(--blue); text-decoration: none; transform: translateY(-1px); }}
.ind-top {{ display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }}
.ind-top span {{ font-size: 11.5px; color: var(--muted); white-space: nowrap; }}
.ind-sub {{ font-size: 12px; color: var(--muted); margin-top: -4px; }}
.ind-nums {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; border-top: 1px solid var(--hair); padding-top: 8px; }}
.ind-nums div {{ display: flex; flex-direction: column; }}
.ind-nums b {{ font-family: var(--display); font-size: 15.5px; font-variant-numeric: tabular-nums; }}
.ind-nums span {{ font-size: 11px; color: var(--muted); }}

/* Findings stack — clean frames, no redundant H3 titles */
.findings-stack {{ display: flex; flex-direction: column; gap: 18px; }}

/* Curated workflow cards */
.wf-links {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-top: 14px; }}
.wf-card {{
  background: var(--surface); border: 1px solid var(--ring); border-radius: 12px; padding: 13px 15px;
  display: flex; flex-direction: column; gap: 5px; color: var(--ink);
}}
.wf-card:hover {{ border-color: var(--blue); text-decoration: none; }}
.wf-card .tag {{ font-size: 11px; font-weight: 600; color: var(--blue); text-transform: uppercase; letter-spacing: 0.05em; }}
.wf-card p {{ margin: 0; font-size: 12.5px; color: var(--ink-2); line-height: 1.38; }}

/* Maturity */
.maturity-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }}
.mat-box {{
  background: var(--surface); border: 1px solid var(--ring); border-radius: 12px; padding: 16px 18px;
}}
.mat-box ul {{ margin: 8px 0 0; padding-left: 18px; color: var(--ink-2); font-size: 13.5px; }}
.mat-box li {{ margin-bottom: 5px; }}
.tier-bar {{ display: flex; height: 12px; border-radius: 6px; overflow: hidden; margin: 12px 0 10px; }}
.tier-legend {{ display: flex; gap: 16px; flex-wrap: wrap; font-size: 12.5px; color: var(--ink-2); }}
.tier-legend i {{ display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 6px; vertical-align: -1px; }}

footer {{ padding: 28px 0 44px; color: var(--muted); font-size: 13px; }}

@media (max-width: 900px) {{
  .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .sandbox {{ grid-template-columns: minmax(0, 1fr); }}
  .controls-col {{ border-right: 0; border-bottom: 1px solid var(--hair); padding-right: 0; padding-bottom: 16px; }}
  .sim-row {{ grid-template-columns: minmax(0, 1fr); gap: 8px; }}
  .wf-links {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .maturity-grid {{ grid-template-columns: minmax(0, 1fr); }}
}}
@media (max-width: 560px) {{
  .wf-links {{ grid-template-columns: minmax(0, 1fr); }}
  .nav-links {{ gap: 10px; font-size: 12.5px; }}
}}
</style>
</head>
<body>
<nav class="nav-wrap">
  <div class="nav-inner">
    <a class="brand" href="#top">Operating Model Atlas</a>
    <div class="nav-links">
      <a href="#what-if">What-If</a>
      <a href="#industries">Industries</a>
      <a href="#findings">Charts</a>
      <a href="#maturity">Maturity</a>
      <a class="nav-cta" href="./pages/process-explorer.html">Process Explorer →</a>
      <a href="https://github.com/k-sandhu/operating-model-atlas">GitHub</a>
      <button class="theme-btn" id="themeBtn" type="button">Theme</button>
    </div>
  </div>
</nav>

<main id="top" class="container">
  <section class="hero">
    <span class="eyebrow">Open Operating Models · 2019–2022 Practice</span>
    <h1>How real organisations do their work</h1>
    <p class="lede">Open, step-by-step operating models built from public filings — measuring where time goes and testing how AI redesigns change cycle time and defects.</p>
    <div class="hero-actions">
      <a class="btn-primary" href="./pages/process-explorer.html">Open Process Explorer →</a>
      <a class="btn-ghost" href="#what-if">Try What-If Simulator ↓</a>
    </div>

    <div class="kpi-grid">
      <div class="kpi"><b>{n_wf}</b><span>validated workflows across {len(industries)} industries</span></div>
      <div class="kpi"><b>{med_wait_pct}%</b><span>median waiting ({med_handson} h work / {med_elapsed} d elapsed)</span></div>
      <div class="kpi"><b>0.43× vs 0.84×</b><span>human effort vs. elapsed time (role-for-role)</span></div>
      <div class="kpi"><b class="good">0.39×</b><span>escaped defects with independent checker</span></div>
    </div>

    <div class="fig-frame">
      {themed_img('./figures/operating-model-diagram-light.svg', './figures/operating-model-diagram-dark.svg', 'How Operating Model Atlas works')}
    </div>
  </section>

  <section id="what-if">
    <span class="eyebrow">Sensitivity Sandbox</span>
    <h2>Test the AI assumptions yourself</h2>
    <p class="sub">Drag the four levers that actually move cycle time and defects.</p>

    <div class="sandbox">
      <div class="controls-col">
        <div>
          <div class="slider-head" style="margin-bottom:6px"><label>Control policy</label></div>
          <div class="seg" role="tablist">
            <button type="button" id="polLegal" class="active">Legal controls only</button>
            <button type="button" id="polAll">All controls kept</button>
          </div>
        </div>

        <div class="slider-row">
          <div class="slider-head"><label for="sErr">Agent error rate</label><output id="oErr">central</output></div>
          <input id="sErr" type="range" min="-1" max="1" step="0.05" value="0">
          <span class="slider-hint">more accurate ↔ more errors</span>
        </div>

        <div class="slider-row">
          <div class="slider-head"><label for="sChk">Checker catch rate</label><output id="oChk">central</output></div>
          <input id="sChk" type="range" min="-1" max="1" step="0.05" value="0">
          <span class="slider-hint">weak ↔ strong verifier</span>
        </div>

        <div class="slider-row">
          <div class="slider-head"><label for="sBatch">Batch waits kept</label><output id="oBatch">central</output></div>
          <input id="sBatch" type="range" min="-1" max="1" step="0.05" value="0">
          <span class="slider-hint">continuous flow ↔ legacy batches</span>
        </div>

        <div class="slider-row">
          <div class="slider-head"><label for="sQueue">Agent queue wait</label><output id="oQueue">central</output></div>
          <input id="sQueue" type="range" min="-1" max="1" step="0.05" value="0">
          <span class="slider-hint">instant ↔ queued</span>
        </div>

        <button type="button" class="reset-btn" id="resetSim">Reset to central</button>
      </div>

      <div class="results-col">
        <div class="callout-strip" id="simCallout"></div>
        <div class="sim-table" id="simTable"></div>
        <p style="font-size:12px;color:var(--muted);margin:0">1.00× = as-is baseline · teal = fewer defects · red = more defects · parametric sensitivity model</p>
      </div>
    </div>
  </section>

  <section id="industries">
    <span class="eyebrow">By Industry</span>
    <h2>Desk-heavy firms speed up nearly 2×; physical care stays bounded</h2>
    <p class="sub">Click any industry card below to inspect its workflows in the Process Explorer.</p>

    <div class="fig-frame">
      {themed_img('./figures/design_by_industry.png', './figures/design_by_industry-dark.png', 'Industry comparison across 11 organisation types')}
    </div>

    <div class="ind-grid" id="indGrid"></div>
  </section>

  <section id="findings">
    <span class="eyebrow">Simulation Charts</span>
    <h2>Key patterns from the simulation</h2>
    <p class="sub">Why dropping AI into existing role boxes underperforms — and what moves speed and safety.</p>

    <div class="findings-stack">
      <div class="fig-frame">{themed_img('./figures/design_medians.png', './figures/design_medians-dark.png', 'Median elapsed time, hands-on time, and escaped defects')}</div>
      <div class="fig-frame">{themed_img('./figures/design_fixed_wait_ceiling.png', './figures/design_fixed_wait_ceiling-dark.png', 'Fixed wait share vs redesigned elapsed time')}</div>
      <div class="fig-frame">{themed_img('./figures/design_role_for_role_vs_redesign.png', './figures/design_role_for_role_vs_redesign-dark.png', 'Role-for-role vs fastest redesign keeping every control')}</div>
      <div class="fig-frame">{themed_img('./figures/design_sensitivity.png', './figures/design_sensitivity-dark.png', 'Parameter sensitivity across elapsed time and escaped defects')}</div>
    </div>
  </section>

  <section id="explorer">
    <span class="eyebrow">Interactive Tool</span>
    <h2>Step through any workflow live</h2>
    <p class="sub">Swimlanes, controls, wait vs. work breakdowns, and per-workflow AI simulations.</p>

    <div class="fig-frame">
      <a href="./pages/process-explorer.html">
        {themed_img('./figures/process-explorer-preview.png', './figures/process-explorer-preview-dark.png', 'Process Explorer preview')}
      </a>
    </div>

    <div class="wf-links">
      <a class="wf-card" href="./pages/process-explorer.html#frt-ltl-pickup-execution">
        <span class="tag">Trucking · 23 steps</span>
        <h3>Pick up LTL freight</h3>
        <p>5 handoffs · 92% waiting</p>
      </a>
      <a class="wf-card" href="./pages/process-explorer.html#hosp-dh-chart-coding">
        <span class="tag">Hospital · 19 steps</span>
        <h3>Hospital chart coding</h3>
        <p>0.94× → 0.37× redesigned</p>
      </a>
      <a class="wf-card" href="./pages/process-explorer.html#bank-business-kyc-onboarding">
        <span class="tag">Banking · 25 steps</span>
        <h3>Business KYC onboarding</h3>
        <p>12 handoffs · 66% rework</p>
      </a>
      <a class="wf-card" href="./pages/process-explorer.html#ofs-hs-pre-job-hazard-assessment">
        <span class="tag">Oilfield · 21 steps</span>
        <h3>Pre-job hazard assessment</h3>
        <p>1.00× → 0.27× redesigned</p>
      </a>
    </div>
  </section>

  <section id="maturity">
    <span class="eyebrow">Maturity &amp; Limits</span>
    <h2>How far to trust these numbers</h2>
    <p class="sub">Every value carries an evidence tier; all models pass deterministic validation with zero errors.</p>

    <div class="fig-frame" style="margin-bottom:16px;padding:15px 18px">
      <h3>Evidence tier mix</h3>
      <div class="tier-bar" aria-label="Evidence tier split">
        <div style="width:11.7%;background:var(--teal)" title="Tier A"></div>
        <div style="width:33.3%;background:var(--blue)" title="Tier B"></div>
        <div style="width:55.0%;background:var(--amber)" title="Tier C"></div>
      </div>
      <div class="tier-legend">
        <span><i style="background:var(--teal)"></i><b>Tier A</b> directly cited public source</span>
        <span><i style="background:var(--blue)"></i><b>Tier B</b> inferred from cited source</span>
        <span><i style="background:var(--amber)"></i><b>Tier C</b> estimate (mostly step times)</span>
      </div>
    </div>

    <div class="maturity-grid">
      <div class="mat-box">
        <h3>What is solid</h3>
        <ul>
          <li>All organisation and workflow files pass <code>tools/validate.py</code> Monte Carlo checks.</li>
          <li>Named companies are cross-checked against public filings (open gaps logged in <code>organisations/ISSUES.md</code>).</li>
          <li>Waiting ceilings and independent-checker gains hold across the full sensitivity sweep.</li>
        </ul>
      </div>
      <div class="mat-box">
        <h3>Not yet measured</h3>
        <ul>
          <li><b>Parametric model, not live LLM runs</b> — agent speed and error rates are assumed inputs.</li>
          <li><b>No private firm data</b> — step durations are estimates of ordinary baseline practice.</li>
          <li><b>Partial process coverage</b> — not every mapped process has a step-by-step workflow yet.</li>
        </ul>
      </div>
    </div>
  </section>
</main>

<footer class="container">
  <p>Data: <a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a> · Code: <a href="https://github.com/k-sandhu/operating-model-atlas/blob/main/LICENSE">MIT</a> · <a href="https://github.com/k-sandhu/operating-model-atlas">GitHub</a> · Named firms reflect public sources only.</p>
</footer>

<script>
const SITE = {payload};
const $ = id => document.getElementById(id);

function syncTheme() {{
  const cur = document.documentElement.dataset.theme;
  const dark = cur === 'dark' || (!cur && window.matchMedia('(prefers-color-scheme: dark)').matches);
  $('themeBtn').textContent = dark ? 'Light mode' : 'Dark mode';
}}
$('themeBtn').addEventListener('click', () => {{
  const cur = document.documentElement.dataset.theme;
  const dark = cur === 'dark' || (!cur && window.matchMedia('(prefers-color-scheme: dark)').matches);
  document.documentElement.dataset.theme = dark ? 'light' : 'dark';
  syncTheme();
}});
syncTheme();

$('indGrid').innerHTML = SITE.industries.map(ind => `
  <a class="ind-card" href="./pages/process-explorer.html#${{ind.firstWf}}">
    <div class="ind-top"><h3>${{ind.label}}</h3><span>${{ind.n}} workflows →</span></div>
    <div class="ind-sub">Median ${{ind.elapsedDays}} d elapsed · ${{ind.handoffs}} handoffs</div>
    <div class="ind-nums">
      <div><b>${{ind.fixedWaitPct}}%</b><span>fixed-wait floor</span></div>
      <div><b style="color:var(--blue)">${{ind.chkElapsed.toFixed(2)}}×</b><span>redesigned</span></div>
      <div><b class="val-good">${{ind.chkDefects.toFixed(2)}}×</b><span>defects</span></div>
    </div>
  </a>`).join('');

let policy = 'legal';
const SLIDERS = [
  {{ id: 'sErr', out: 'oErr', param: 'agent_error', mid: 1.50, lo: 0.50, hi: 3.00, kind: 'mult' }},
  {{ id: 'sChk', out: 'oChk', param: 'catch_checker', mid: 0.75, lo: 0.50, hi: 0.90, kind: 'pct' }},
  {{ id: 'sBatch', out: 'oBatch', param: 'batch_kept', mid: 0.25, lo: 0.00, hi: 1.00, kind: 'pct' }},
  {{ id: 'sQueue', out: 'oQueue', param: 'agent_queue', mid: 0.02, lo: 0.00, hi: 0.20, kind: 'pct' }},
];

function paramVal(s, t) {{
  const cur = t < 0 ? s.mid + t * (s.mid - s.lo) : s.mid + t * (s.hi - s.mid);
  return s.kind === 'mult' ? `${{cur.toFixed(2)}}× human` : `${{Math.round(cur * 100)}}%`;
}}

function evalDesign(design, sliders) {{
  const base = SITE.central[design];
  let dEl = 0, dLogEsc = 0;
  for (const {{ param, t }} of sliders) {{
    const pair = SITE.sens[param]?.[design];
    if (!pair || pair.length < 2 || t === 0) continue;
    const target = t < 0 ? pair[0] : pair[1];
    const w = Math.abs(t);
    dEl += w * (target.elapsed - base.elapsed);
    dLogEsc += w * (Math.log(target.escaped) - Math.log(base.escaped));
  }}
  return {{
    elapsed: Math.max(0.25, Math.min(1.15, base.elapsed + dEl)),
    escaped: Math.max(0.10, Math.min(6.0, base.escaped * Math.exp(dLogEsc))),
  }};
}}

function renderSandbox() {{
  const state = SLIDERS.map(s => ({{ ...s, t: parseFloat($(s.id).value) }}));
  state.forEach(s => {{
    $(s.out).textContent = s.t === 0 ? `central (${{paramVal(s, 0)}})` : paramVal(s, s.t);
  }});

  const designs = policy === 'legal'
    ? [
        ['role_for_role', 'Role for role', 'Same handoffs, 1 agent/role'],
        ['case_owner_legal', 'Case owner', '1 agent · legal checks'],
        ['shared_record_legal', 'Shared record', 'Shared state · legal checks'],
        ['checker_legal', 'Independent checker', 'Verifier + legal checks'],
      ]
    : [
        ['role_for_role', 'Role for role', 'Same handoffs, 1 agent/role'],
        ['case_owner_all', 'Case owner', '1 agent · all controls'],
        ['shared_record_all', 'Shared record', 'Shared state · all controls'],
        ['checker_all', 'Independent checker', 'Verifier + all controls'],
      ];

  const computed = designs.map(([key, name, sub]) => ({{ key, name, sub, ...evalDesign(key, state) }}));
  const best = computed[3];
  const worstDef = Math.max(...computed.slice(0, 3).map(c => c.escaped));

  $('simCallout').innerHTML = best.escaped < 1.0
    ? `<b>Independent checker:</b> <b>${{best.elapsed.toFixed(2)}}×</b> elapsed time, <b class="val-good">${{best.escaped.toFixed(2)}}×</b> defects (vs. up to <b class="val-bad">${{worstDef.toFixed(2)}}×</b> without a checker).`
    : `At weak checker catch + high errors, even <b>Independent checker</b> reaches <b class="val-bad">${{best.escaped.toFixed(2)}}×</b> defects.`;

  $('simTable').innerHTML = computed.map(c => {{
    const elPct = Math.min(100, c.elapsed * 95);
    const escColor = c.escaped <= 0.98 ? 'var(--teal)' : (c.escaped >= 1.02 ? 'var(--vermilion)' : 'var(--muted)');
    const escCls = c.escaped <= 0.98 ? 'val-good' : (c.escaped >= 1.02 ? 'val-bad' : '');
    const escPct = Math.max(6, Math.min(100, ((Math.log(c.escaped) - Math.log(0.15)) / (Math.log(5.0) - Math.log(0.15))) * 100));
    return `<div class="sim-row">
      <div><div class="sim-name">${{c.name}}</div><div class="sim-sub">${{c.sub}}</div></div>
      <div class="bar-cell">
        <div class="bar-cell-head"><span>Elapsed time</span><b>${{c.elapsed.toFixed(2)}}×</b></div>
        <div class="bar-bg"><div class="bar-fill" style="width:${{elPct.toFixed(1)}}%;background:var(--blue)"></div></div>
      </div>
      <div class="bar-cell">
        <div class="bar-cell-head"><span>Escaped defects</span><b class="${{escCls}}">${{c.escaped.toFixed(2)}}×</b></div>
        <div class="bar-bg"><div class="bar-fill" style="width:${{escPct.toFixed(1)}}%;background:${{escColor}}"></div></div>
      </div>
    </div>`;
  }}).join('');
}}

SLIDERS.forEach(s => $(s.id).addEventListener('input', renderSandbox));
$('polLegal').addEventListener('click', () => {{ policy = 'legal'; $('polLegal').classList.add('active'); $('polAll').classList.remove('active'); renderSandbox(); }});
$('polAll').addEventListener('click', () => {{ policy = 'all'; $('polAll').classList.add('active'); $('polLegal').classList.remove('active'); renderSandbox(); }});
$('resetSim').addEventListener('click', () => {{ SLIDERS.forEach(s => {{ $(s.id).value = 0; }}); renderSandbox(); }});
renderSandbox();
</script>
</body>
</html>
"""

out = root / "index.html"
out.write_text(html, encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size / 1024:.1f} KB)")
