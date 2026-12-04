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
    "pension-investment-manager": ("Pension investment manager", "National public pension fund"),
    "public-asset-manager": ("Public-sector asset manager", "Multi-client public asset manager"),
    "power-generation-co": ("Power generation", "Merchant gas, wind & hydro generator"),
    "equipment-finance-co": ("Equipment finance", "Independent leasing & finance"),
    "freight-carrier-co": ("Trucking (LTL & truckload)", "Freight carrier & terminal network"),
    "oilfield-services-co": ("Oilfield services", "Pressure pumping & field ops"),
    "electric-distribution-utility": ("Electricity utility", "Municipal electricity distributor"),
    "mining-operator-co": ("Gold mining", "Single-mine underground producer"),
    "general-contractor-co": ("General contractor", "National construction contractor"),
    "diagnostic-lab-services-co": ("Medical laboratory", "Community lab & health services"),
    "community-hospital-corp": ("Community hospital", "Multi-site acute care hospital"),
}


def read_csv(name):
    with (root / name).open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


cp_rows = read_csv("coordination_profile.csv")
ds_rows = read_csv("design_sim_results.csv")
sens_rows = read_csv("design_sim_sensitivity.csv")

# Aggregate sensitivity data for the live What-If explorer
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

# Aggregate industry cards from real CSVs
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
for org_id, (label, subtitle) in ORG_LABELS.items():
    crows = cp_by_org[org_id]
    dmap = ds_by_org[org_id]
    if not crows or not dmap:
        continue
    industries.append({
        "id": org_id,
        "label": label,
        "subtitle": subtitle,
        "n": len(crows),
        "firstWf": first_wf.get(org_id, ""),
        "elapsedDays": round(statistics.median(float(x["elapsed_days"]) for x in crows), 1),
        "handsOnH": round(statistics.median(float(x["hands_on_hours"]) for x in crows), 1),
        "waitPct": round(statistics.median(float(x["waiting_share_of_elapsed"]) for x in crows) * 100, 1),
        "handoffs": round(statistics.median(float(x["handoffs_per_case"]) for x in crows), 1),
        "fixedWaitPct": round(statistics.median(float(x["as_is_fixed_wait_share"]) for x in dmap["role_for_role"]) * 100),
        "r4rElapsed": round(statistics.median(float(x["elapsed_vs_as_is"]) for x in dmap["role_for_role"]), 2),
        "chkElapsed": round(statistics.median(float(x["elapsed_vs_as_is"]) for x in dmap["checker_legal"]), 2),
        "r4rDefects": round(statistics.median(float(x["escaped_vs_as_is"]) for x in dmap["role_for_role"]), 2),
        "chkDefects": round(statistics.median(float(x["escaped_vs_as_is"]) for x in dmap["checker_legal"]), 2),
    })
industries.sort(key=lambda x: x["chkElapsed"])

# Global summary stats
n_wf = len(cp_rows)
med_elapsed = round(statistics.median(float(r["elapsed_days"]) for r in cp_rows), 1)
med_handson = round(statistics.median(float(r["hands_on_hours"]) for r in cp_rows), 1)
med_wait_pct = round(statistics.median(float(r["waiting_share_of_elapsed"]) for r in cp_rows) * 100, 1)
med_handoffs = round(statistics.median(float(r["handoffs_per_case"]) for r in cp_rows), 1)

payload = json.dumps({
    "central": central,
    "sens": {k: dict(v) for k, v in sens_map.items()},
    "industries": industries,
    "summary": {
        "workflows": n_wf,
        "elapsedDays": med_elapsed,
        "handsOnH": med_handson,
        "waitPct": med_wait_pct,
        "handoffs": med_handoffs,
    },
}, ensure_ascii=False, separators=(",", ":"))

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Operating Model Atlas — How Organisations Work &amp; Where AI Changes Cycle Time</title>
<meta name="description" content="Open, simulatable operating models across 11 industries ({n_wf} step-by-step workflows) with an interactive Process Explorer and AI redesign sensitivity sandbox.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap">
<style>
:root {{
  --bg: #faf9f6; --surface: #ffffff; --subtle: #f3f1ec;
  --ink: #111111; --ink-2: #52514e; --muted: #78756e;
  --hair: #e5e2da; --axis: #cbc7bc; --ring: rgba(17,17,17,0.08);
  --blue: #1d63b8; --blue-bg: rgba(29,99,184,0.10);
  --teal: #0d9488; --teal-bg: rgba(13,148,136,0.11);
  --vermilion: #d9480f; --vermilion-bg: rgba(217,72,15,0.11);
  --amber: #c48a3b; --purple: #7c3aed;
  --display: "Space Grotesk", "Segoe UI", system-ui, sans-serif;
  --text: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
}}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme="light"]) {{
    --bg: #0c0f16; --surface: #131824; --subtle: #181f2e;
    --ink: #f3f4f6; --ink-2: #cbd5e1; --muted: #8b98ab;
    --hair: #222b3e; --axis: #334155; --ring: rgba(255,255,255,0.08);
    --blue: #569ef5; --blue-bg: rgba(86,158,245,0.15);
    --teal: #2dd4bf; --teal-bg: rgba(45,212,191,0.14);
    --vermilion: #fb7185; --vermilion-bg: rgba(251,113,133,0.15);
    --amber: #eab308; --purple: #a78bfa;
    color-scheme: dark;
  }}
}}
:root[data-theme="dark"] {{
  --bg: #0c0f16; --surface: #131824; --subtle: #181f2e;
  --ink: #f3f4f6; --ink-2: #cbd5e1; --muted: #8b98ab;
  --hair: #222b3e; --axis: #334155; --ring: rgba(255,255,255,0.08);
  --blue: #569ef5; --blue-bg: rgba(86,158,245,0.15);
  --teal: #2dd4bf; --teal-bg: rgba(45,212,191,0.14);
  --vermilion: #fb7185; --vermilion-bg: rgba(251,113,133,0.15);
  --amber: #eab308; --purple: #a78bfa;
  color-scheme: dark;
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{
  margin: 0; background: var(--bg); color: var(--ink);
  font-family: var(--text); font-size: 15px; line-height: 1.6;
}}
a {{ color: var(--blue); text-decoration: none; }}
a:hover {{ text-decoration: underline; }}

/* Sticky top nav */
.nav-wrap {{
  position: sticky; top: 0; z-index: 40;
  background: color-mix(in srgb, var(--bg) 88%, transparent);
  backdrop-filter: blur(10px); border-bottom: 1px solid var(--hair);
}}
.nav-inner {{
  max-width: 1120px; margin: 0 auto; padding: 12px 20px;
  display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap;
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
section {{ padding: 48px 0; border-bottom: 1px solid var(--hair); }}
section:last-of-type {{ border-bottom: 0; }}
.eyebrow {{
  display: inline-block; font-size: 11.5px; font-weight: 700; letter-spacing: 0.08em;
  text-transform: uppercase; color: var(--blue); margin-bottom: 8px;
}}
h1 {{
  font-family: var(--display); font-weight: 700; font-size: clamp(30px, 4.4vw, 44px);
  line-height: 1.1; letter-spacing: -0.025em; margin: 0 0 14px; max-width: 22ch;
}}
h2 {{
  font-family: var(--display); font-weight: 700; font-size: clamp(22px, 3vw, 28px);
  line-height: 1.18; letter-spacing: -0.02em; margin: 0 0 8px;
}}
h3 {{ font-family: var(--display); font-weight: 600; font-size: 16px; margin: 0 0 4px; }}
.lede {{ font-size: 16.5px; color: var(--ink-2); max-width: 68ch; margin: 0 0 22px; }}
.sub {{ color: var(--ink-2); max-width: 72ch; margin: 0 0 22px; font-size: 14.5px; }}

/* Hero */
.hero {{ padding: 44px 0 40px; }}
.hero-actions {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 28px; }}
.btn-primary {{
  display: inline-flex; align-items: center; gap: 6px; padding: 11px 18px; border-radius: 10px;
  background: var(--blue); color: #ffffff; font-weight: 600; font-size: 14.5px;
}}
.btn-primary:hover {{ text-decoration: none; opacity: 0.92; }}
.btn-ghost {{
  display: inline-flex; align-items: center; gap: 6px; padding: 11px 16px; border-radius: 10px;
  background: var(--surface); color: var(--ink); border: 1px solid var(--axis); font-weight: 600; font-size: 14.5px;
}}
.btn-ghost:hover {{ text-decoration: none; border-color: var(--ink-2); }}

/* KPI strip */
.kpi-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin-bottom: 26px; }}
.kpi {{
  background: var(--surface); border: 1px solid var(--ring); border-radius: 12px;
  padding: 16px 18px; display: flex; flex-direction: column; gap: 3px;
}}
.kpi b {{ font-family: var(--display); font-size: 26px; font-weight: 700; line-height: 1.1; font-variant-numeric: tabular-nums; }}
.kpi span {{ font-size: 12.5px; color: var(--ink-2); line-height: 1.35; }}
.kpi .good {{ color: var(--teal); }}

/* Figures & frames */
.fig-frame {{
  background: var(--surface); border: 1px solid var(--ring); border-radius: 14px;
  padding: 12px; overflow: hidden;
}}
.fig-frame img {{ display: block; width: 100%; height: auto; border-radius: 8px; }}
.fig-cap {{ font-size: 13px; color: var(--muted); margin-top: 10px; padding: 0 4px; }}
.diagram-dark {{ display: none; }}
.diagram-light {{ display: block; }}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme="light"]) .diagram-dark {{ display: block; }}
  :root:not([data-theme="light"]) .diagram-light {{ display: none; }}
}}
:root[data-theme="dark"] .diagram-dark {{ display: block; }}
:root[data-theme="dark"] .diagram-light {{ display: none; }}

/* Interactive What-If Sandbox */
.sandbox {{
  display: grid; grid-template-columns: minmax(0, 340px) minmax(0, 1fr); gap: 22px;
  background: var(--surface); border: 1px solid var(--ring); border-radius: 16px; padding: 22px;
}}
.controls-col {{ display: flex; flex-direction: column; gap: 16px; border-right: 1px solid var(--hair); padding-right: 22px; }}
.slider-row {{ display: flex; flex-direction: column; gap: 5px; }}
.slider-head {{ display: flex; justify-content: space-between; font-size: 13px; }}
.slider-head label {{ font-weight: 600; color: var(--ink); }}
.slider-head output {{ font-family: var(--display); font-weight: 700; color: var(--blue); font-variant-numeric: tabular-nums; }}
.slider-hint {{ font-size: 11.5px; color: var(--muted); }}
input[type="range"] {{ width: 100%; accent-color: var(--blue); cursor: pointer; }}
.seg {{ display: inline-flex; border: 1px solid var(--axis); border-radius: 8px; overflow: hidden; background: var(--subtle); width: 100%; }}
.seg button {{
  flex: 1; border: 0; background: transparent; padding: 7px 10px; font-size: 12.5px; font-weight: 500;
  color: var(--ink-2); cursor: pointer;
}}
.seg button.active {{ background: var(--surface); color: var(--ink); font-weight: 600; box-shadow: 0 1px 2px rgba(0,0,0,0.06); }}
.reset-btn {{
  align-self: flex-start; border: 1px solid var(--axis); background: var(--subtle); color: var(--ink-2);
  border-radius: 7px; padding: 6px 11px; font-size: 12px; font-weight: 500; cursor: pointer;
}}
.reset-btn:hover {{ color: var(--ink); border-color: var(--ink-2); }}

.results-col {{ display: flex; flex-direction: column; gap: 14px; }}
.callout-strip {{
  padding: 11px 14px; border-radius: 10px; background: var(--subtle); border: 1px solid var(--hair);
  font-size: 13.5px; color: var(--ink);
}}
.sim-table {{ display: flex; flex-direction: column; gap: 12px; }}
.sim-row {{
  display: grid; grid-template-columns: 165px 1fr 1fr; gap: 16px; align-items: center;
  padding: 12px 14px; border-radius: 10px; border: 1px solid var(--hair); background: var(--subtle);
}}
.sim-name {{ font-family: var(--display); font-weight: 600; font-size: 14px; }}
.sim-sub {{ font-size: 11.5px; color: var(--muted); }}
.bar-cell {{ display: flex; flex-direction: column; gap: 4px; }}
.bar-cell-head {{ display: flex; justify-content: space-between; font-size: 12px; color: var(--ink-2); }}
.bar-cell-head b {{ font-family: var(--display); font-size: 14px; font-variant-numeric: tabular-nums; }}
.bar-bg {{ height: 9px; border-radius: 5px; background: var(--hair); overflow: hidden; position: relative; }}
.bar-fill {{ height: 100%; border-radius: 5px; transition: width 160ms ease, background 160ms ease; }}
.val-good {{ color: var(--teal); }}
.val-bad {{ color: var(--vermilion); }}

/* Industry cards */
.ind-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 12px; margin-top: 22px; }}
.ind-card {{
  background: var(--surface); border: 1px solid var(--ring); border-radius: 12px; padding: 15px 16px;
  display: flex; flex-direction: column; gap: 10px; color: var(--ink); transition: border-color 120ms ease, transform 120ms ease;
}}
.ind-card:hover {{ border-color: var(--blue); text-decoration: none; transform: translateY(-1px); }}
.ind-top {{ display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }}
.ind-top span {{ font-size: 11.5px; color: var(--muted); white-space: nowrap; }}
.ind-sub {{ font-size: 12.5px; color: var(--muted); margin-top: -6px; }}
.ind-nums {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; border-top: 1px solid var(--hair); padding-top: 9px; }}
.ind-nums div {{ display: flex; flex-direction: column; }}
.ind-nums b {{ font-family: var(--display); font-size: 15.5px; font-variant-numeric: tabular-nums; }}
.ind-nums span {{ font-size: 11px; color: var(--muted); }}

/* Findings grid */
.findings-stack {{ display: flex; flex-direction: column; gap: 24px; }}
.finding-card {{
  background: var(--surface); border: 1px solid var(--ring); border-radius: 14px; padding: 18px;
  display: flex; flex-direction: column; gap: 12px;
}}
.finding-card img {{ width: 100%; height: auto; border-radius: 8px; display: block; }}

/* Curated workflow cards */
.wf-links {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-top: 16px; }}
.wf-card {{
  background: var(--surface); border: 1px solid var(--ring); border-radius: 12px; padding: 14px 15px;
  display: flex; flex-direction: column; gap: 6px; color: var(--ink);
}}
.wf-card:hover {{ border-color: var(--blue); text-decoration: none; }}
.wf-card .tag {{ font-size: 11px; font-weight: 600; color: var(--blue); text-transform: uppercase; letter-spacing: 0.05em; }}
.wf-card p {{ margin: 0; font-size: 12.5px; color: var(--ink-2); line-height: 1.4; }}

/* Maturity & evidence */
.maturity-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; }}
.mat-box {{
  background: var(--surface); border: 1px solid var(--ring); border-radius: 12px; padding: 18px 20px;
}}
.mat-box ul {{ margin: 10px 0 0; padding-left: 18px; color: var(--ink-2); font-size: 13.5px; }}
.mat-box li {{ margin-bottom: 6px; }}
.tier-bar {{ display: flex; height: 14px; border-radius: 7px; overflow: hidden; margin: 14px 0 10px; }}
.tier-legend {{ display: flex; gap: 16px; flex-wrap: wrap; font-size: 12.5px; color: var(--ink-2); }}
.tier-legend i {{ display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 6px; vertical-align: -1px; }}

footer {{ padding: 32px 0 48px; color: var(--muted); font-size: 13px; }}

@media (max-width: 900px) {{
  .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .sandbox {{ grid-template-columns: minmax(0, 1fr); }}
  .controls-col {{ border-right: 0; border-bottom: 1px solid var(--hair); padding-right: 0; padding-bottom: 18px; }}
  .sim-row {{ grid-template-columns: minmax(0, 1fr); gap: 10px; }}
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
      <a href="#what-if">What-If Sandbox</a>
      <a href="#industries">11 Industries</a>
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
    <span class="eyebrow">Open Operating-Model Research · 2019–2022 Baseline Practice</span>
    <h1>How eleven kinds of organisation actually do their work</h1>
    <p class="lede">Most debates about AI in the workplace argue from anecdotes. This atlas maps {n_wf} step-by-step workflows from public filings across 11 industries — with roles, hands-on minutes, waiting times, and mandatory controls — so you can inspect where time goes and test how AI redesigns behave.</p>
    <div class="hero-actions">
      <a class="btn-primary" href="./pages/process-explorer.html">Open Interactive Process Explorer →</a>
      <a class="btn-ghost" href="#what-if">Try the What-If AI Simulator ↓</a>
    </div>

    <div class="kpi-grid">
      <div class="kpi"><b>{n_wf}</b><span>validated workflows across 11 industry archetypes (10,082 steps)</span></div>
      <div class="kpi"><b>{med_wait_pct}%</b><span>of median elapsed time ({med_elapsed} d) is waiting — only {med_handson} h is hands-on</span></div>
      <div class="kpi"><b>0.43× vs 0.84×</b><span>role-for-role AI cuts human effort sharply, but barely moves cycle time</span></div>
      <div class="kpi"><b class="good">0.39×</b><span>escaped defects when adding an independent checker (vs 1.56× without)</span></div>
    </div>

    <div class="fig-frame">
      <img class="diagram-dark" src="./figures/operating-model-diagram-dark.svg" alt="How Operating Model Atlas works: 11 organisation models, 443 workflows, and Monte Carlo AI redesign simulations">
      <img class="diagram-light" src="./figures/operating-model-diagram-light.svg" alt="How Operating Model Atlas works: 11 organisation models, 443 workflows, and Monte Carlo AI redesign simulations">
    </div>
  </section>

  <section id="what-if">
    <span class="eyebrow">Interactive Sensitivity Sandbox</span>
    <h2>Test the AI redesign assumptions yourself</h2>
    <p class="sub">Because the redesign numbers come from a parametric sensitivity model rather than live agent deployments, drag the four parameters that actually move the needle below. Values interpolate directly from the simulated sweeps across all {n_wf} workflows.</p>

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
          <span class="slider-hint">Lower (more accurate models) ↔ Higher (more mistakes)</span>
        </div>

        <div class="slider-row">
          <div class="slider-head"><label for="sChk">Checker's catch rate</label><output id="oChk">central</output></div>
          <input id="sChk" type="range" min="-1" max="1" step="0.05" value="0">
          <span class="slider-hint">Biggest driver of escaped defects for independent verification</span>
        </div>

        <div class="slider-row">
          <div class="slider-head"><label for="sBatch">Batch waits kept</label><output id="oBatch">central</output></div>
          <input id="sBatch" type="range" min="-1" max="1" step="0.05" value="0">
          <span class="slider-hint">0% (continuous flow) ↔ 100% (legacy batch schedules remain)</span>
        </div>

        <div class="slider-row">
          <div class="slider-head"><label for="sQueue">Agent queue wait</label><output id="oQueue">central</output></div>
          <input id="sQueue" type="range" min="-1" max="1" step="0.05" value="0">
          <span class="slider-hint">Instant agent dispatch ↔ queued behind rate limits/human gates</span>
        </div>

        <button type="button" class="reset-btn" id="resetSim">Reset to central assumptions</button>
      </div>

      <div class="results-col">
        <div class="callout-strip" id="simCallout"></div>
        <div class="sim-table" id="simTable"></div>
        <p style="font-size:12px;color:var(--muted);margin:0">Note: 1.00× = baseline as-is practice. Escaped defects &lt; 1.00× (teal) mean fewer defects reach the end; &gt; 1.00× (vermilion) mean more escape.</p>
      </div>
    </div>
  </section>

  <section id="industries">
    <span class="eyebrow">Cross-Industry Breakdown</span>
    <h2>Desk-heavy firms speed up nearly 2×; physical care stays bounded</h2>
    <p class="sub">Not all organisations respond the same way. Asset managers are dominated by internal desk queues and approvals; hospitals are bounded by hands-on clinical care; contractors and equipment financiers hit external waiting ceilings. Click any industry to open its workflows.</p>

    <div class="fig-frame">
      <img src="./figures/design_by_industry.png" alt="Industry-by-industry comparison of elapsed time speedup, fixed-wait floor, and escaped defects">
    </div>

    <div class="ind-grid" id="indGrid"></div>
  </section>

  <section id="findings">
    <span class="eyebrow">Key Simulation Charts</span>
    <h2>What the 443-workflow sweep shows</h2>
    <p class="sub">Four complementary views of why simply dropping AI agents into existing role boxes underperforms — and what actually moves cycle time and error rates.</p>

    <div class="findings-stack">
      <div class="finding-card">
        <h3>1. Effort drops faster than cycle time — and unverified agents raise defect risk</h3>
        <img src="./figures/design_medians.png" alt="Median elapsed time, people's hands-on time, and escaped defects across 7 AI designs">
      </div>
      <div class="finding-card">
        <h3>2. Fixed external and physical waits cap how fast any AI design can go</h3>
        <img src="./figures/design_fixed_wait_ceiling.png" alt="Fixed wait share versus shared-record elapsed time across 443 workflows">
      </div>
      <div class="finding-card">
        <h3>3. Redesigning around a shared case beats role-for-role in half of all processes — even keeping every control</h3>
        <img src="./figures/design_role_for_role_vs_redesign.png" alt="Role-for-role versus fastest redesign keeping every control across 443 workflows">
      </div>
      <div class="finding-card">
        <h3>4. Only a few parameters matter: batch waits drive speed; error and catch rates drive defects</h3>
        <img src="./figures/design_sensitivity.png" alt="Parameter sensitivity ranges across elapsed time and escaped defects">
      </div>
    </div>
  </section>

  <section id="explorer">
    <span class="eyebrow">Interactive Tool</span>
    <h2>Inspect any of the {n_wf} workflows step by step</h2>
    <p class="sub">Open the Process Explorer to trace role swimlanes, mandatory controls, outlier-safe step timing breakdowns, and per-workflow AI redesign simulations.</p>

    <div class="fig-frame">
      <a href="./pages/process-explorer.html">
        <img src="./figures/process-explorer-preview.png" alt="Interactive Process Explorer preview">
      </a>
    </div>

    <div class="wf-links">
      <a class="wf-card" href="./pages/process-explorer.html#frt-ltl-pickup-execution">
        <span class="tag">Trucking · 23 steps</span>
        <h3>Pick up LTL freight</h3>
        <p>5 role handoffs, 92% waiting, shipper dock delays and evening terminal strip.</p>
      </a>
      <a class="wf-card" href="./pages/process-explorer.html#hosp-dh-chart-coding">
        <span class="tag">Hospital · 19 steps</span>
        <h3>Hospital chart coding</h3>
        <p>Drops from 0.94× (role-for-role) to 0.37× when redesigned with all controls kept.</p>
      </a>
      <a class="wf-card" href="./pages/process-explorer.html#bank-business-kyc-onboarding">
        <span class="tag">Banking · 25 steps</span>
        <h3>Business KYC onboarding</h3>
        <p>12 handoffs, 66% rework rate, and a 66% fixed-wait floor from client documents.</p>
      </a>
      <a class="wf-card" href="./pages/process-explorer.html#ofs-hs-pre-job-hazard-assessment">
        <span class="tag">Oilfield · 21 steps</span>
        <h3>Pre-job hazard assessment</h3>
        <p>Largest redesign speedup in the atlas: 1.00× role-for-role → 0.27× redesigned.</p>
      </a>
    </div>
  </section>

  <section id="maturity">
    <span class="eyebrow">Maturity, Evidence &amp; Limitations</span>
    <h2>How far to trust these numbers</h2>
    <p class="sub">Every value carries an explicit evidence tier so readers can separate cited facts from informed estimates. All 11 organisation files and {n_wf} workflows pass deterministic schema and Monte Carlo validation (`0` errors).</p>

    <div class="fig-frame" style="margin-bottom:18px;padding:16px 20px">
      <h3>Evidence tier distribution across 19,869 coded values</h3>
      <div class="tier-bar" aria-label="Evidence tier split: 12% Tier A, 33% Tier B, 55% Tier C">
        <div style="width:11.7%;background:var(--teal)" title="Tier A: 2,329 (11.7%)"></div>
        <div style="width:33.3%;background:var(--blue)" title="Tier B: 6,614 (33.3%)"></div>
        <div style="width:55.0%;background:var(--amber)" title="Tier C: 10,926 (55.0%)"></div>
      </div>
      <div class="tier-legend">
        <span><i style="background:var(--teal)"></i><b>Tier A (12% · 2,329)</b> — stated directly in a cited public source</span>
        <span><i style="background:var(--blue)"></i><b>Tier B (33% · 6,614)</b> — inferred from a cited or comparable source</span>
        <span><i style="background:var(--amber)"></i><b>Tier C (55% · 10,926)</b> — author estimate (most step durations)</span>
      </div>
    </div>

    <div class="maturity-grid">
      <div class="mat-box">
        <h3>What is solid today</h3>
        <ul>
          <li><b>Consistent, validated structure:</b> 11/11 organisation models and {n_wf}/{n_wf} workflows pass `tools/validate.py` with 5,000-case Monte Carlo checks.</li>
          <li><b>Anchored to public filings:</b> 3,151 cited sources; seven named companies cross-checked against annual-report headcounts and volumes (open discrepancies logged transparently in <code>organisations/ISSUES.md</code>).</li>
          <li><b>Directional mechanics hold across sweeps:</b> waiting-share ceilings and the need for independent verification remain robust across the entire sensitivity grid.</li>
        </ul>
      </div>
      <div class="mat-box">
        <h3>What is not yet measured</h3>
        <ul>
          <li><b>Not live AI benchmarks:</b> redesign outcomes come from assumed agent speed, error, and catch-rate parameters — not empirical runs of real LLMs on these processes.</li>
          <li><b>No proprietary company data:</b> step durations are mostly Tier C estimates of ordinary 2019–2022 practice, not stopwatch measurements inside a specific firm.</li>
          <li><b>Partial process coverage:</b> roughly half of each organisation's mapped processes have full step-by-step workflows written up so far (the rest are mapped at high level).</li>
        </ul>
      </div>
    </div>
  </section>
</main>

<footer class="container">
  <p>Data licensed <a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a> · Code licensed <a href="https://github.com/k-sandhu/operating-model-atlas/blob/main/LICENSE">MIT</a> · <a href="https://github.com/k-sandhu/operating-model-atlas">View repository on GitHub</a>. Organisation names indicate public sources modelled only and do not imply endorsement.</p>
</footer>

<script>
const SITE = {payload};
const $ = id => document.getElementById(id);

// Theme toggle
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

// Render 11 industry cards
$('indGrid').innerHTML = SITE.industries.map(ind => `
  <a class="ind-card" href="./pages/process-explorer.html#${{ind.firstWf}}">
    <div class="ind-top"><h3>${{ind.label}}</h3><span>${{ind.n}} workflows →</span></div>
    <div class="ind-sub">${{ind.subtitle}} · median ${{ind.elapsedDays}} d elapsed (${{ind.handoffs}} handoffs)</div>
    <div class="ind-nums">
      <div><b>${{ind.fixedWaitPct}}%</b><span>fixed-wait floor</span></div>
      <div><b style="color:var(--blue)">${{ind.chkElapsed.toFixed(2)}}×</b><span>redesigned time</span></div>
      <div><b class="val-good">${{ind.chkDefects.toFixed(2)}}×</b><span>checker defects</span></div>
    </div>
  </a>`).join('');

// Interactive What-If Sandbox (exact central/low/high anchors from tools/design_sim.py!)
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
    const lo = pair[0], hi = pair[1];
    const target = t < 0 ? lo : hi;
    const w = Math.abs(t);
    dEl += w * (target.elapsed - base.elapsed);
    dLogEsc += w * (Math.log(target.escaped) - Math.log(base.escaped));
  }}
  return {{
    elapsed: Math.max(0.25, Math.min(1.15, base.elapsed + dEl)),
    person: base.person,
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
        ['role_for_role', 'Role for role', 'Same handoffs, 1 agent per role'],
        ['case_owner_legal', 'Case owner', '1 agent owns case; legal checks only'],
        ['shared_record_legal', 'Shared record', 'Agents share state; legal checks only'],
        ['checker_legal', 'Independent checker', 'Separate verifier + legal checks'],
      ]
    : [
        ['role_for_role', 'Role for role', 'Same handoffs, 1 agent per role'],
        ['case_owner_all', 'Case owner', '1 agent owns case; all controls kept'],
        ['shared_record_all', 'Shared record', 'Agents share state; all controls kept'],
        ['checker_all', 'Independent checker', 'Separate verifier + all controls kept'],
      ];

  const computed = designs.map(([key, name, sub]) => ({{ key, name, sub, ...evalDesign(key, state) }}));
  const best = computed[3];
  const worstDef = Math.max(...computed.slice(0, 3).map(c => c.escaped));

  $('simCallout').innerHTML = best.escaped < 1.0
    ? `Under these settings, <b>Independent checker</b> holds elapsed time at <b>${{best.elapsed.toFixed(2)}}×</b> while cutting escaped defects to <b class="val-good">${{best.escaped.toFixed(2)}}×</b> (vs up to <b class="val-bad">${{worstDef.toFixed(2)}}×</b> without a checker).`
    : `With a weak checker catch rate and high agent errors, even <b>Independent checker</b> rises to <b class="val-bad">${{best.escaped.toFixed(2)}}×</b> escaped defects — showing how sensitive safety is to verification quality.`;

  $('simTable').innerHTML = computed.map(c => {{
    const elPct = Math.min(100, c.elapsed * 95);
    const escColor = c.escaped <= 0.98 ? 'var(--teal)' : (c.escaped >= 1.02 ? 'var(--vermilion)' : 'var(--muted)');
    const escCls = c.escaped <= 0.98 ? 'val-good' : (c.escaped >= 1.02 ? 'val-bad' : '');
    // Log-mapped bar width for defects (0.15x..5.0x -> 6%..100%)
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
print(f"wrote {out} ({out.stat().st_size / 1024:.1f} KB): {n_wf} workflows, {len(industries)} industries")
