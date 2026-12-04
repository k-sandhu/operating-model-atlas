# Operating Model Atlas

Open, simulatable operating models for **11 kinds of organisation** built from public sources: **443 step-by-step workflows**, **10,082 steps**, **3,234 controls**, and **3,151 cited sources**.

[**Interactive Deep Dive & What-If Sandbox →**](https://k-sandhu.github.io/operating-model-atlas/) &nbsp;·&nbsp; [**Process Explorer →**](https://k-sandhu.github.io/operating-model-atlas/pages/process-explorer.html) &nbsp;·&nbsp; [`SCHEMA.md`](SCHEMA.md)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./figures/operating-model-diagram-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./figures/operating-model-diagram-light.svg">
    <img alt="How Operating Model Atlas works: 11 organisation models, 443 step-by-step workflows, and Monte Carlo AI redesign tests" src="./figures/operating-model-diagram-dark.svg" width="100%">
  </picture>
</p>

## Interactive Process Explorer

Browse any of the 443 workflows — swimlane handoffs, mandatory controls, step wait vs. hands-on time, and per-workflow AI redesign tests. Click to open live:

<p align="center">
  <a href="https://k-sandhu.github.io/operating-model-atlas/pages/process-explorer.html">
    <img alt="Interactive Process Explorer showing LTL freight pickup workflow, KPIs, and swimlane flow" src="./figures/process-explorer-preview.png" width="100%">
  </a>
</p>

## Simulation findings

- **Work is mostly waiting:** median case takes **5.3 hours** hands-on over **7.3 days** (**95.9%** waiting), with **7.7 handoffs**.
- **Swapping roles 1-for-1 for agents** cuts human effort to **0.43×**, elapsed time only to **0.84×**, and raises escaped defects **1.56×**. Only an **independent checker** cuts escaped defects (**0.39×**).

![Design comparison across 443 workflows](figures/design_medians.png)

![Industry comparison across 11 organisation types](figures/design_by_industry.png)

More charts in `figures/`: [fixed-wait floor](figures/design_fixed_wait_ceiling.png) · [role-for-role vs. workflow redesign](figures/design_role_for_role_vs_redesign.png) · [parameter sensitivity](figures/design_sensitivity.png).

## Organisations covered

| Organisation file | Kind of organisation | Modelled on | Staff | Workflows |
|---|---|---|---:|---:|
| `community-hospital-corp` | Multi-site community hospital, Ontario | Halton Healthcare | 5,911 | 34 |
| `diagnostic-lab-services-co` | Medical laboratory & health services | Name withheld | 3,300 | 44 |
| `electric-distribution-utility` | Municipal electricity distributor, Ontario | Hydro Ottawa | 658 | 38 |
| `equipment-finance-co` | Independent equipment leasing & finance | No single firm | 340 | 31 |
| `freight-carrier-co` | LTL & truckload freight carrier | Mullen Group LTL, TFI | 3,603 | 37 |
| `general-contractor-co` | National general contractor | Bird Construction | 2,880 | 37 |
| `mining-operator-co` | Single-mine gold producer, northern Ontario | Wesdome (Eagle River) | 266 | 38 |
| `oilfield-services-co` | Pressure pumping (frac, cementing, coiled tubing) | Trican Well Service | 1,387 | 37 |
| `pension-investment-manager` | National public pension fund manager | Name withheld | 2,052 | 36 |
| `power-generation-co` | Merchant power generator, Alberta | TransAlta | 1,289 | 38 |
| `public-asset-manager` | Multi-client public-sector asset manager | Name withheld | 242 | 49 |

Plus **24 cross-industry workflows** (bank onboarding, insurance claims, IT incidents, etc.).

## Run locally

Python 3.9+ stdlib (`numpy` + `matplotlib` for charts):

```bash
python tools/validate.py organisations/*.json                           # validate organisation files
python tools/validate.py workflows/*.json --index workflows_index.csv   # validate, simulate & index
python tools/build_explorer.py                                          # rebuild pages/process-explorer.html
python tools/coordination_profile.py                                    # measure waits & handoffs
python tools/design_sim.py && python tools/design_sim_charts.py         # AI redesign simulation & charts
```

<details>
<summary><b>Details: evidence tiers, outside checks, example step table &amp; repo layout</b></summary>

<br>

- **Evidence tiers:** **A** (2,329 stated in cited public sources) · **B** (6,614 inferred from cited/comparable sources) · **C** (10,926 author estimates, including most step times). Files are checkable estimates of common 2019–2022 practice, not internal company records.
- **Cross-checks:** disagreements are logged in [`organisations/ISSUES.md`](organisations/ISSUES.md); the seven named operating companies were checked against published filings (Trucking: 785 drivers vs ~789 implied by Old Dominion; Bird Construction: 2,458 staff; TransAlta: 1,282; Halton Healthcare: 5,228 staff + 931 medical staff; Hydro Ottawa: 13% above 581 FTE; Trican: 23% above 1,124 staff; Wesdome: rebuilt from technical reports).
- **Withheld names:** three files (laboratory, pension manager, public asset manager) withhold source page URLs (`"url": ""`); their figures are unchanged.
- **Authoring:** drafted by Claude Opus agents in Claude Code from cited public sources, validated end-to-end by `tools/validate.py`, and corrected via the scripts in `tools/`.

```text
SCHEMA.md                  format specification (v0.3)
organisations/             11 organisation files + ISSUES.md
workflows/                 443 workflow JSON files
pages/                     rendered Markdown pages + process-explorer.html
tools/                     validator, renderers, simulators, chart & explorer builders
figures/                   diagrams, explorer preview, simulation charts
examples/                  minimal organisation and workflow starter
*.csv / validation_*.txt   indexed metrics, simulation outputs, validator logs
```

</details>

## Licence

Data (`organisations/`, `workflows/`, `pages/`, tables, figures): [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) ([`LICENSE-DATA`](LICENSE-DATA)). Code (`tools/`): [MIT](LICENSE). Organisation names indicate public sources modelled only and do not imply endorsement.
