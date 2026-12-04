# Operating Model Atlas

Open, simulatable operating models built from public sources — with a validator, simulator, and interactive Process Explorer.

[**Interactive Deep Dive & What-If Sandbox →**](https://k-sandhu.github.io/operating-model-atlas/) &nbsp;·&nbsp; [**Process Explorer →**](https://k-sandhu.github.io/operating-model-atlas/pages/process-explorer.html) &nbsp;·&nbsp; [`SCHEMA.md`](SCHEMA.md)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./figures/operating-model-diagram-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./figures/operating-model-diagram-light.svg">
    <img alt="How Operating Model Atlas works" src="./figures/operating-model-diagram-dark.svg" width="100%">
  </picture>
</p>

## Interactive Process Explorer

Browse role swimlanes, mandatory controls, wait vs. work breakdowns, and per-workflow AI redesign simulations:

<p align="center">
  <a href="https://k-sandhu.github.io/operating-model-atlas/pages/process-explorer.html">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./figures/process-explorer-preview-dark.png">
      <source media="(prefers-color-scheme: light)" srcset="./figures/process-explorer-preview.png">
      <img alt="Interactive Process Explorer preview" src="./figures/process-explorer-preview.png" width="100%">
    </picture>
  </a>
</p>

## Simulation findings

- **Work is mostly waiting:** across modelled workflows, the vast majority of elapsed time is spent in queues, batches, and external waits rather than hands-on work.
- **Swapping roles 1-for-1 for agents** cuts human effort sharply, moves cycle time far less, and raises escaped defects — only adding an **independent checker** reduces escaped defects.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./figures/design_medians-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="./figures/design_medians.png">
    <img alt="Design comparison across modelled workflows" src="./figures/design_medians.png" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./figures/design_by_industry-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="./figures/design_by_industry.png">
    <img alt="Industry comparison" src="./figures/design_by_industry.png" width="100%">
  </picture>
</p>

More charts in `figures/`: [fixed-wait floor](figures/design_fixed_wait_ceiling.png) · [role-for-role vs. workflow redesign](figures/design_role_for_role_vs_redesign.png) · [parameter sensitivity](figures/design_sensitivity.png).

## Run locally

Python 3.9+ stdlib (`numpy` + `matplotlib` for charts):

```bash
python tools/validate.py organisations/*.json                           # validate organisation files
python tools/validate.py workflows/*.json --index workflows_index.csv   # validate, simulate & index
python tools/build_explorer.py && python tools/build_site.py            # rebuild Process Explorer & site
python tools/coordination_profile.py                                    # measure waits & handoffs
python tools/design_sim.py && python tools/design_sim_charts.py         # AI redesign simulation & charts
```

<details>
<summary><b>Details: evidence tiers, cross-checks &amp; repository layout</b></summary>

<br>

- **Evidence tiers:** every value carries a tier — **A** (cited public source), **B** (inferred from a cited or comparable source), or **C** (estimate, including most step times). Files model ordinary baseline practice, not internal company records.
- **Cross-checks:** workflow disagreements are logged in [`organisations/ISSUES.md`](organisations/ISSUES.md); named operating companies are checked against published filings. Three organisation files withhold source page URLs (`"url": ""`).
- **Authoring:** drafted with Claude Opus in Claude Code from cited public sources and verified with `tools/validate.py`.

```text
SCHEMA.md                  format specification
organisations/             organisation files + ISSUES.md
workflows/                 step-by-step workflow JSON files
pages/                     rendered pages + process-explorer.html
tools/                     validator, simulators, chart, explorer & site builders
figures/                   diagrams, explorer preview, light/dark charts
examples/                  minimal organisation and workflow starter
index.html                 GitHub Pages deep-dive site
```

</details>

## Licence

Data (`organisations/`, `workflows/`, `pages/`, tables, figures): [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) ([`LICENSE-DATA`](LICENSE-DATA)). Code (`tools/`): [MIT](LICENSE). Organisation names indicate public sources modelled only and do not imply endorsement.
