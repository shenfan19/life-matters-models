# models/history: the surroundings of past lives

`history/` holds what the people of a time and place had and met, year by year, as LM models: food, water, cold, epidemics, work, the households they lived in, the institutions that opened or shut doors to them, and real people. Two kinds of file share the folder and one system of layers (ADR 0178, ADR 0180). Points describe one place and a span of years from its sources. Layers give every land cell of the world and every year from 100 to 1900 a value for each dimension, first from sources that cover the whole world through rules that are the same everywhere; regions and points refine them. Where several layers describe the same quantity, the finer wins by `priority`: mechanisms 40, climate zones 30, regions 20, points 10.

A file of this folder describes surroundings only. Bodies are computed by the systems that read it; a point never says how long people lived, except as an anchor kept for checking.

## Layout

```
history/
  points/<realm>/<point>.yaml   one place and span of years; a realm is a state, a people or a culture that several points share
  zones/                        defaults by climate zone, one file each, importing its strata template
  rules/                        strata templates and background_from_hyde.yaml, the refinement by HYDE land use and population
  regions/                      regions that override a dimension where history knows better than the global source
  timelines/                    dated arrivals of a crop, a medicine or a technique, region by region; another source is another file
  institutions/                 institutions and the doors they open by stratum, such as examinations or a sea ban
  people/                       real people: dates, places by year and recorded facts, one file a person, shared by every game
  mechanisms/                   LM models that turn dimensions into the inputs of a body
../../models_bin/grid/          the world grid, with sources.yaml, dimensions.yaml, calibration/ and report_coverage.yaml
../../models_csv/history/       CSV tables of table equations, at the same relative path as the file that reads them
```

Realms of the points now: `song`, `ming`, `qing`, `joseon`, `edo`, `rome`, `england`, `france`, `iceland`, `ireland`, `sweden`, `puebloan`, `mandan`, and `reference`, which holds a synthetic population for calibration. A point marked `visibility: dev` is a draft shown only in development views.

## How a point is written in LM format

A point is written in LM format 1.1 (ADR 0181): metadata holds notes only, variables declare, equations set every value that changes with the year, and the facts of the years are entries of `references`.

| Part | In a point |
|------|------------|
| `metadata.description` | Besides `problem`, `result` and `limitations`: `place`, the place in words; `strata`, the strata of the households in order; `strata_source`, the `evidence_level` and `reference` of the strata as a whole. A point of a grid cell also has `grid_background`, how its background was made |
| `metadata.status`, `metadata.visibility` | The status of the point, and `dev` for a draft shown only in development views |
| `imports` | The strata template of `rules/` when the point uses its strata; the point writes only what differs |
| `variables`, parameters | `first_year` and `last_year`; `shock_first` and `shock_last` when a shock is recorded; the households of each stratum, `<field>_<stratum>` for share, food, wealth, activity and exposure; the usual ages at marriage; the exposure to pathogens of an ordinary year |
| `variables`, input | `recorded`: 1 for the years as recorded, 0 for the same years without the recorded changes |
| `variables`, states | The changes of a year, `food_delta`, `fluid_delta`, `cold_level`, `epidemic_level`, in the input units of a body, and the food each stratum has after the shock reaches it |
| `equations` | `ordinary_year` sets every change to 0, one priority above the tables; `recorded_<change>` is a table by `year` with one row a recorded year, its value, `evidence_level` and `reference`, applied while `recorded` is 1; then the bookkeeping of the food of each stratum. Mechanisms shared by many points belong in `mechanisms/` or `references/social` and are imported |
| `simulation.plans` | `history`, the years as recorded; `no_shock`, the same years with `recorded` at 0, for comparison |
| `references` | Every source the point draws on, each with `citation`, `contributes`, `side` (`contemporary`, `outsider`, `own_people` or `modern_study`) and `read` (`full` or `summary`); then the facts of the years, each with a `strand`. The strands are `economy`, `polity`, `military`, `health` and `daily`, each entry with an `id` when other files refer to it, `years` as `[from, to]`, a `fact`, a `value` and `unit` when there is a number, `evidence_level` and `reference`; the strand `local` holds the local events a year of a life can be built on, with `year`, a year or `[from, to]`. A strand with no source is left out |

Every value carries `evidence_level`, one of `historical`, `estimate`, `assumption` or `synthetic`, and a `reference`. A reference that ends in `to_check` has not yet been read against its source. The anchors of a point, outcomes recorded for checking only and never fitted, are kept in `models_bin/grid/calibration/anchors.yaml`, each a metric with its recorded value as a range `[low, high]`.

## Editorial policy

- Several accounts of the same event are given side by side, each with the side it comes from. An event known only from one side says so.
- Wars are written from the side of ordinary people: who was taken, who did not come back, what was lost. A war is called aggression only where historians broadly agree.
- Times and places whose history is still disputed between present-day states are out of scope.
- Peoples are named as they name themselves today.
- Outcomes kept as anchors are for checking only and are never fitted.

## Rules of the layers

- A dimension is active only when it has a default for every cell and every year of the grid. Finer layers change the value of a dimension defined in `models_bin/grid/dimensions.yaml`; they do not add quantities of their own. The order is zone default, global source with its rule, region, point.
- Dimensions are sorted by cause, not by effect. Their effects reach a body only through the LM variables they write, so that dimensions combine in the body.
- Every value carries a source; the layers give it as a citation key of their `references`.
- The coefficients of a mechanism are set once for every place and year; anchors are for checking only.
- Two layers. The grid is generated from global sources and never edited by hand; it changes only when a global source is added or replaced, and is then committed as a whole. Everything else, regions, points, timelines, rules and the catalogue of dimensions, is written by hand, the layers as LM files one region or one source per file, with table equations and CSV in `models_csv/` for long yearly series; a correction to the grid is a file of this folder laid over it, never an edit of the grid.

## Grid format

`grid.json` gives the years, the number of cells and, for each yearly dimension, its file, scale and source. A yearly file holds one signed byte per cell and year, cells in the order of `cells.csv`, then years in order; the value is the byte times the scale. Dryness and warmth are standardized anomalies per cell over the years of the grid.

## Use

Every file here runs in the LM Reference Engine on its own, from the folder of the engine:

```
python cli/main.py --sim-only models/history/points/song/song_liangzhe_1075.yaml
```

writes one CSV per plan. The tools of the grid are the `history` plugin of the engine; they read the layers through the loader of the engine and evaluate them with one step of it, so a layer means the same in a tool, a run and a game:

```
python plugins/history/build_grid.py RAW_DIR [climate] [plague] [hyde]
python plugins/history/export_point.py LON LAT FROM TO OUT.yaml
python plugins/history/check_shock_years.py
python plugins/history/report_coverage.py
```

`build_grid.py` needs the raw files named in `models_bin/grid/sources.yaml` in `RAW_DIR`, and numpy, yaml and h5py. The generated files of `models_bin/grid/` are kept in the repository, so the other tools run without the raw files. A game does not read this folder: it names the points and the cells it needs under `facts` in its `lm/deploy.yaml`, and the `lm_pack` plugin of the engine writes them into `lm/packs/facts/` (ADR 0180).

## Status

Every file is a draft written with AI assistance, not yet reviewed against its sources, and for now used only by games and for entertainment. Every file carries `metadata.ratings`; a file not yet rated has every field at 0.0. Dryness and warmth come from the Last Millennium Reanalysis, plague from the digitized Biraben inventory, population and land use from HYDE 3.2.1; the other background dimensions are assumptions by climate zone; the staple regions are coarse boxes; the coefficients of the mechanisms are not yet calibrated. HYDE allocates crop types by model before 1960, so its rice areas are not used for the staple where a region gives it. Corrections are welcome as issues.
