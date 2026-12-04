# Operating Model Atlas

Open, simulatable operating models for **11 kinds of organisation** built from public sources: **443 step-by-step workflows**, **10,082 steps**, **3,234 controls**, and **3,151 cited sources** — plus a validator, simulator, and interactive [Process Explorer](pages/process-explorer.html).

Each workflow models ordinary 2019–2022 practice with roles, hands-on minutes, waiting times, branch probabilities, and controls — so questions about how work runs (and how AI agents change it) can be tested against concrete numbers instead of anecdotes.

---

## Key findings

Across all 443 workflows (`tools/coordination_profile.py` and `tools/design_sim.py` under central assumptions, not live measurements):

- **Work is mostly waiting:** the median case takes **5.3 hours** of hands-on work spread over **7.3 days** (**95.9%** waiting, **69%** of it internal queues/approvals), with **7.7 handoffs** and **22%** of hands-on time spent on checks.
- **Swapping roles for agents barely moves cycle time:** replacing each role 1-for-1 cuts median human effort to **0.43×**, but elapsed time only to **0.84×** — and lets **1.56×** more defects escape.
- **Only an independent checker cuts defects:** adding a separate verifier drops escaped defects to **0.39×–0.42×** of baseline.

![Design comparison across 443 workflows](figures/design_medians.png)

![Fixed wait floor across 443 workflows](figures/design_fixed_wait_ceiling.png)

More charts in `figures/`: [role-for-role vs. workflow redesign](figures/design_role_for_role_vs_redesign.png) · [parameter sensitivity](figures/design_sensitivity.png).

---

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

Plus **24 cross-industry workflows** (bank onboarding, insurance claims, IT incidents, etc.) not tied to a single organisation.

---

## Quick start

Open `pages/process-explorer.html` in any browser to inspect all 443 workflows, step timings, and AI redesign comparisons.

To run the validator, renderers, or simulator locally (Python 3.9+ stdlib; `numpy` + `matplotlib` for charts):

```bash
python tools/validate.py organisations/*.json                           # check organisation files
python tools/validate.py workflows/*.json --index workflows_index.csv   # validate, simulate & index
python tools/build_explorer.py                                          # rebuild pages/process-explorer.html
python tools/coordination_profile.py                                    # where elapsed time goes
python tools/design_sim.py && python tools/design_sim_charts.py         # AI redesign simulation & charts
```

See [`SCHEMA.md`](SCHEMA.md) for the v0.3 schema and [`examples/`](examples/) for a minimal starter pair.

---

## Details & methodology

<details>
<summary><b>Example workflow: picking up LTL freight</b> (<code>workflows/frt-ltl-pickup-execution.json</code>)</summary>

<br>

About 100,000 pickup stops a month; first steps:

| Step | Who | What | Hands-on min (low / mode / high) | Wait before | Goes next |
|---|---|---|---|---|---|
| s01 | P&D driver | Receive the pickup on the handheld | 0.3 / 0.5 / 1.5 | none | s02 |
| s02 | P&D driver | Drive to the shipper | 3 / 7 / 18 | 15 / 90 / 360 | s03 |
| s03 | P&D driver | Check in at the shipping office | 0.5 / 1.5 / 3 | 0 / 3 / 15 | s04 |
| s04 | Shipper | Stage the freight and free a door | outside party | 0 / 10 / 45 | s06 (88%), s05 (12%) |
| s05 | P&D driver | Decide whether to wait or leave | 2 / 4 / 10 | 0 / 0 / 5 | s06 (55%), s23 (45%) |
| s07 | P&D driver | Receive and check the bill of lading | 0.5 / 1.5 / 4 | 0 / 0 / 3 | s09 (92%), s08 (8%) |

</details>

<details>
<summary><b>Evidence tiers, outside checks, and how the files were built</b></summary>

<br>

Every role, volume, step, and benchmark carries an evidence tier (**A:** 2,329 stated in a cited public source · **B:** 6,614 inferred from a cited or comparable source · **C:** 10,926 author estimates, including most step times). Treat the files as checkable estimates of common practice, not internal records of any company.

- **Cross-checks:** workflow authors logged disagreements in [`organisations/ISSUES.md`](organisations/ISSUES.md), and the seven named operating companies were checked against published headcounts/filings (Trucking: 785 drivers vs ~789 implied by Old Dominion; Bird Construction: 2,458 staff; TransAlta: 1,282; Halton Healthcare: 5,228 staff + 931 medical staff; Hydro Ottawa: 13% above 581 FTE; Trican: 23% above 1,124 staff; Wesdome: rebuilt from technical reports).
- **Withheld names:** three files (laboratory, pension manager, public asset manager) withhold source page URLs (`"url": ""`); their figures are unchanged.
- **Authoring:** written by Claude Opus agents in Claude Code from cited public sources, validated end-to-end by `tools/validate.py`, and corrected via the scripts in `tools/`.

</details>

<details>
<summary><b>Repository layout</b></summary>

<br>

```text
SCHEMA.md                  format specification (v0.3)
organisations/             11 organisation files + ISSUES.md
workflows/                 443 workflow JSON files
pages/                     rendered Markdown pages + process-explorer.html
tools/                     validator, renderers, simulators, chart & explorer builders
figures/                   simulation charts
examples/                  minimal organisation and workflow starter
*.csv / validation_*.txt   indexed metrics, simulation outputs, validator logs
```

</details>

---

## Licence

Data (`organisations/`, `workflows/`, `pages/`, tables, figures): [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) ([`LICENSE-DATA`](LICENSE-DATA)). Code (`tools/`): [MIT](LICENSE). Organisation names indicate public sources modelled only; files do not represent internal company processes and are not endorsed by any named organisation.
