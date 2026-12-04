# Operating model atlas

A library of how eleven kinds of organisation do their work, written step by step from public sources:
443 process workflows, 11 organisation files and the tools to check, simulate and browse them.

## What this is

Think about a single pallet picked up by a trucking company. A dispatcher assigns the pickup to a city
driver. The driver drives to the shipper, checks in, waits for the freight to be staged, checks the bill of
lading, loads, and drives on to the next stop. That evening the pallet is unloaded and sorted at a terminal,
and a billing clerk later rates the shipment and sends the invoice. Each of those steps has a person who
does it, a few minutes of hands-on work, a wait before it can start, and a chance that something goes wrong
and the work loops back.

Written down, that is a workflow. Put every workflow a company runs side by side, together with its
departments, roles, headcounts, equipment and the volumes that drive the work, and you have a description
of how the organisation operates. Consultants call this an operating model. Inside companies it usually
lives in scattered process documents, staffing spreadsheets and people's heads, and it is almost never
published.

This repository is an attempt to write such descriptions in the open, in one consistent format, for
organisations of very different kinds: a hospital, a gold mine, an electricity distributor, a pension fund
and a trucking company among them. Each organisation file is modelled on public information about a real
type of organisation (annual reports, regulatory filings, technical reports, job postings) and describes
the ordinary practice of 2019 to 2022. Each workflow is precise enough to simulate: every step has a role,
a range of hands-on minutes, a range of waiting time, branch probabilities and the controls that apply.

Why bother? Questions about how work should be organised, including how AI agents might change it, are
usually argued from anecdotes. A shared, checkable description of how work runs today lets someone measure
instead: where the time goes, how many handoffs a case passes through, which checks are required by law,
and how a proposed change would move those numbers.

## What is in it

| Organisation file | Kind of organisation | Modelled on | Employees | Processes mapped | Workflows |
|---|---|---|---:|---:|---:|
| `community-hospital-corp` | Multi-site community hospital, Ontario | Halton Healthcare | 5,911 | 88 | 34 |
| `diagnostic-lab-services-co` | Medical laboratory and health services | Name withheld (see below) | 3,300 | 88 | 44 |
| `electric-distribution-utility` | Municipal electricity distributor, Ontario | Hydro Ottawa | 658 | 78 | 38 |
| `equipment-finance-co` | Independent equipment leasing and finance | No single firm | 340 | 67 | 31 |
| `freight-carrier-co` | Less-than-truckload and truckload carrier | Mullen Group LTL, TFI International | 3,603 | 89 | 37 |
| `general-contractor-co` | National general contractor | Bird Construction | 2,880 | 81 | 37 |
| `mining-operator-co` | Single-mine gold producer, northern Ontario | Wesdome (Eagle River) | 266 | 81 | 38 |
| `oilfield-services-co` | Pressure pumping (fracturing, cementing, coiled tubing) | Trican Well Service | 1,387 | 81 | 37 |
| `pension-investment-manager` | National public pension fund manager | Name withheld | 2,052 | 90 | 36 |
| `power-generation-co` | Merchant power generator (gas, wind, hydro), Alberta | TransAlta | 1,289 | 81 | 38 |
| `public-asset-manager` | Public-sector asset manager for several clients | Name withheld | 242 | 78 | 49 |

Another 24 workflows describe common processes (bank onboarding, insurance claims, IT incidents and
others) without an organisation file. Across all 443 workflows there are 10,082 steps, 3,234 controls and
3,151 cited sources.

An organisation file holds units, roles with headcounts and loaded hourly cost, systems, equipment and other
limited resources, the business objects that pass between processes, the demand drivers that set volumes,
and a map of every process with the links between them. A workflow file fills in one process from that map.

## One workflow, step by step

`workflows/frt-ltl-pickup-execution.json` describes how the trucking company picks up freight, about
100,000 times a month. Its first steps:

| Step | Who | What | Hands-on minutes (low / most likely / high) | Wait before it starts | Goes next |
|---|---|---|---|---|---|
| s01 | P&D driver | Receive the pickup on the handheld | 0.3 / 0.5 / 1.5 | none | s02 |
| s02 | P&D driver | Drive to the shipper | 3 / 7 / 18 | 15 / 90 / 360 | s03 |
| s03 | P&D driver | Check in at the shipping office | 0.5 / 1.5 / 3 | 0 / 3 / 15 | s04 |
| s04 | Shipper | Stage the freight and free a door | outside party | 0 / 10 / 45 | s06 (88%), s05 (12%) |
| s05 | P&D driver | Decide whether to wait or leave | 2 / 4 / 10 | 0 / 0 / 5 | s06 (55%), s23 (45%) |
| s07 | P&D driver | Receive and check the bill of lading | 0.5 / 1.5 / 4 | 0 / 0 / 3 | s09 (92%), s08 (8%) |

Each number carries an evidence tier and, where one exists, a source. The validator draws thousands of
cases through these branches and reports the simulated cycle time, the hands-on hours and the staff the
volume implies, and warns when they disagree with the role headcounts or the benchmark times the author
recorded. The files under `pages/` show every workflow as a readable page, and
`pages/process-explorer.html` draws each workflow and each organisation's process map in a browser.

## How far to trust it

Every role, volume, process, step and benchmark carries an evidence tier:

| Tier | Meaning | Count |
|---|---|---:|
| A | Stated in a cited public source | 2,329 |
| B | Inferred from a cited source, or from a source on comparable organisations | 6,614 |
| C | The author's estimate from general knowledge, with what it rests on | 10,926 |

Most step times are tier C. Treat the files as careful, checkable estimates of common practice, not as a
record of any one company's internal processes. None of them was written with access to a company's own
data.

The files were cross-checked twice. First, the authors of each organisation's workflows reported every
place where the organisation file disagreed with their research or their arithmetic; those reports, and what
was done about each, are in `organisations/ISSUES.md`. Second, the seven operating companies were corrected
against their own workflows and checked against published figures:

| Organisation file | Outside check |
|---|---|
| Trucking | Pickup and delivery drivers 785; Old Dominion's drivers per shipment give about 789 |
| General contractor | Bird Construction had 2,458 employees at the end of 2019 on $1.38 billion of revenue |
| Power generator | TransAlta reported 1,282 employees for 2021 |
| Hospital | Halton Healthcare reported 5,228 staff and 931 medical staff for 2021/22 |
| Electricity distributor | 13% above the 581 FTE Hydro Ottawa reported for 2020 |
| Oilfield services | 23% above the 1,124 employees Trican reported for 2022 |
| Gold mine | Rebuilt from the mine's published technical reports |

The two files above their published totals are open questions, recorded in `ISSUES.md`: either some
workflow volumes and step times are high, or more work is contracted out than the files show. Roughly half
of each organisation's mapped processes do not yet have a workflow, so roles with little documented work
were not cut.

Three organisation files (the laboratory, the pension fund manager and the public asset manager) do not
name the organisations they were modelled on. Their sources were opened when the files were written, but
links to those organisations' own pages are withheld (`"url": ""`), so those sources cannot be followed from
here. Their figures are unchanged.

## What the files show so far

`tools/coordination_profile.py` measures where time goes in each workflow. Across the 443 workflows, the
median case takes 5.3 hours of hands-on work spread over 7.3 days. The case is waiting for 95.9% of that
elapsed time, and 69% of the waiting is inside the organisation (queues, approvals, batches) rather than on
customers or outside parties. A median case passes between people 7.7 times, and checks take 22% of the
hands-on time.

`tools/design_sim.py` rewrites each workflow under several ways of organising AI agents (one agent per
existing role, one agent that owns the whole case, agents sharing one case record, an independent checker)
and compares elapsed time, person time and defects that escape to the end. It is a sensitivity analysis on
assumed parameters, not a measurement of any agent. Under its central assumptions, replacing each role with
an agent and keeping every handoff cuts median person time to 0.43 of today's but elapsed time only to 0.84,
because most waits are not caused by the work itself, and lets more defects escape (1.56 times as many).

![Design comparison across 443 workflows](figures/design_medians.png)

![Fixed wait floor across 443 workflows](figures/design_fixed_wait_ceiling.png)

All four charts — including [role-for-role vs. redesign](figures/design_role_for_role_vs_redesign.png) and [parameter sensitivity](figures/design_sensitivity.png) — live in `figures/`.

## Ways to use it

- **Measure work before redesigning it.** Count handoffs, waits, controls and hands-on time by industry or
  by function, and find the processes where waiting, not work, sets the cycle time.
- **Test redesign ideas on concrete processes.** Use a workflow as the specification for a real agent team
  and measure what the team does: messages, tool calls, errors caught and missed, elapsed time. The
  simulator gives a baseline to compare against.
- **Estimate exposure to automation by step.** Every step has one of 15 kinds (data entry, lookup,
  judgment, approval, communication, physical work, travel and others), a role and a time, so hands-on time
  can be grouped by what the work is, not only by job title.
- **Check controls against the law.** Each control records its basis and whether it is fixed by law, needs
  a policy change or is discretionary, which separates the checks a redesign must keep from those it may
  change.
- **Teach operations.** The explorer and the rendered pages show how a hospital admission, a mine's blast
  cycle or a pension fund's trade settlement actually moves, with who does what and how long it waits.
- **Improve the files.** People who know one of these industries can correct a step time, a volume or a
  headcount, cite a source and move a tier C value to tier B or A. The validator keeps every change
  consistent.

## Using the files

The tools need Python 3.9 or later and the standard library, except `tools/design_sim_charts.py`, which
needs numpy and matplotlib.

```bash
python tools/validate.py organisations/*.json                                   # check organisation files
python tools/validate.py workflows/*.json --index workflows_index.csv           # check, simulate and index workflows
python tools/render.py pages/workflows workflows/*.json                         # readable Markdown pages
python tools/build_explorer.py                                                  # pages/process-explorer.html
python tools/assemble_check.py                                                  # how workflows fit their organisation files
python tools/coordination_profile.py                                            # where time goes
python tools/design_sim.py && python tools/design_sim_charts.py                 # agent design sensitivity analysis
```

`SCHEMA.md` defines every field, unit and evidence rule (format version 0.3). `examples/` has one small
organisation file and one workflow to start from. `tools/sync_map_from_workflows.py` copies roles, links and
resources that new workflows add back into their organisation file, and the `tools/fixes_*.py` scripts record
every correction made to the organisation files, so each change can be read and repeated.

## Layout

```
SCHEMA.md                  the format
organisations/             11 organisation files and ISSUES.md (problems found and what was done)
workflows/                 443 workflow files
pages/                     rendered pages and the process explorer
tools/                     validator, renderers, checks, simulators, correction scripts
figures/                   charts from the design sensitivity analysis
examples/                  a minimal organisation and workflow
workflows_index.csv        one row per workflow with simulated results
coordination_profile.csv   where time goes, per workflow
design_sim_*.csv           design sensitivity results
validation_*.txt           latest validator output
```

## How it was made

The organisation files and workflows were written by Claude Opus agents in Claude Code, one batch of related
processes at a time, from public sources the agents opened and cited. Each agent worked from the format, the
validator and its organisation file, and could not edit the organisation file; it reported disagreements
instead. Every file passes the validator. Organisation files were then corrected from those reports and from
public filings by the scripts in `tools/`.

## Licence

The data (organisation files, workflows, pages, tables and figures) is licensed under
[Creative Commons Attribution-NonCommercial 4.0](https://creativecommons.org/licenses/by-nc/4.0/)
(`LICENSE-DATA`): you may share and adapt it with attribution, but not for commercial purposes. The code in
`tools/` is licensed under the MIT licence (`LICENSE`).

Organisation names are used only to say which public information a file was modelled on. The files do not
describe any company's internal processes and are not endorsed by any of the organisations named.
