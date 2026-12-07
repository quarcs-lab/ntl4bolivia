# NTL4Bolivia MCP server

A local [Model Context Protocol](https://modelcontextprotocol.io) server for **NTL4Bolivia 2.2**: night lights for
Bolivia's 343 municipalities and indigenous territories, 1992–2024, in four annual datasets (`viirs-like-original`,
`viirs-like-reharmonized`, `dmsp-like-original`, `dmsp-like-reharmonized`) and two monthly datasets
(`viirs-like-monthly-original`, `viirs-like-monthly-reharmonized`; April 1992 – December 2024), all six version 2.2,
each with many zonal statistics per unit and year or month: the plain mean `ntl_mean` (the default), the
population-weighted mean `ntl_pw`, quantiles, totals, spread, lit shares and more, and, new in 2.2, the inequality of
light inside each unit (the Gini, Theil, Atkinson, Hoover and top shares of three views, the NLDI, the clusters of lit
land and the settlements; for departments and Bolivia, the parts within and between units). Only `ntl_mean` and `ntl_pw` of each
annual dataset (eight series) were evaluated; the common evaluation says which series to use for what. The monthly
datasets were judged at the seam only (evaluation amendment 2), not against the benchmarks. The server lets an AI
assistant (Claude Desktop, Claude Code, Cursor, VS Code and other MCP clients) look up units, read the findings and
documents, run read-only SQL on the annual panels, read the monthly series and their seasons, read the inequality
inside a unit, and run ready-made analyses that follow the project's rules.

The server runs on your computer. On first use it downloads about 55 MB from the website (part of the JSON API and,
for each annual dataset, `panel.csv`, `aggregates.csv` and `anomalies.csv`, plus the shared census and atlas files);
a monthly dataset's `panel.csv.gz` and `aggregates.csv` (20–26 MB) only when a monthly tool first reads it. It checks
every file against its published SHA-256 (`data/catalog.json`) and caches it in `~/.cache/ntl4bolivia/2.2/`.
Nothing is sent anywhere else.

## Install

Needs [uv](https://docs.astral.sh/uv/). The wheel is served by the website.

**Claude Code**

```sh
claude mcp add ntl4bolivia -- uvx --from https://quarcs-lab.github.io/ntl4bolivia/mcp/ntl4bolivia_mcp-2.2.0-py3-none-any.whl ntl4bolivia-mcp
```

**Claude Desktop** (`claude_desktop_config.json`), **Cursor** (`.cursor/mcp.json`) and other clients:

```json
{
  "mcpServers": {
    "ntl4bolivia": {
      "command": "uvx",
      "args": ["--from", "https://quarcs-lab.github.io/ntl4bolivia/mcp/ntl4bolivia_mcp-2.2.0-py3-none-any.whl", "ntl4bolivia-mcp"]
    }
  }
}
```

**VS Code** (`.vscode/mcp.json`): the same, under `"servers"` with `"type": "stdio"`.

**From a clone of the repository:** `uv run --directory mcp ntl4bolivia-mcp`.

ChatGPT and other chat apps that cannot start a local server can read
[`llms.txt`](https://quarcs-lab.github.io/ntl4bolivia/llms.txt) and the
[JSON API](https://quarcs-lab.github.io/ntl4bolivia/api/v2/index.json) instead.

**Upgrading from 2.0 or 2.1.** A 2.0.0 or 2.1.0 server cannot read the 2.2 website: it starts, and every tool answers
with a notice that says how to upgrade. Change `2.0.0` or `2.1.0` to `2.2.0` in the command above. In 2.2 every column
of 2.1 is unchanged; the datasets gain the inequality statistics, and the reharmonized ones the CV and the Gini.

**Upgrading from 1.0.** A 1.0.0 server cannot read the 2.2 website: change `1.0.0` to `2.2.0` in the command
above. Each 1.0 dataset is one statistic of an annual dataset: `viirs-like-original-pw` is `dataset="viirs-like-original",
statistic="ntl_pw"`, and so on. The 1.0 data stay in the GitHub release
[v1.0](https://github.com/quarcs-lab/ntl4bolivia/releases/tag/v1.0).

## Tools

| group | tools |
|---|---|
| data lookup | `list_datasets`, `list_statistics`, `describe_dataset`, `find_unit`, `get_unit`, `get_series`, `get_cross_section`, `compare_units` |
| findings and documents | `get_findings`, `get_recommendation`, `get_scorecard`, `list_documents`, `read_document`, `search_documents` |
| read-only SQL | `list_tables`, `run_sql` (the annual datasets; DuckDB; one SELECT; no files, network or settings; 10 s; ≤ 1000 rows) |
| analyses | `growth`, `rank`, `department_summary`, `correlate_with_benchmark` |
| monthly datasets | `get_monthly_series`, `seasonality` |
| inequality inside the units | `get_inequality` |

Every tool that reads values takes a `statistic` (default `ntl_mean`); an id the dataset lacks is answered with the
reason and the dataset's list of statistics. `list_datasets`, `describe_dataset`, `list_statistics` and the document
tools cover the monthly datasets too; the other annual tools refuse a monthly id and name the monthly tools.

Resources: `ntl4bolivia://findings`, `ntl4bolivia://llms-full`, `ntl4bolivia://statistics`,
`ntl4bolivia://docs/{dataset}/{doc}`.
Prompts: `profile_municipality`, `which_dataset`, `explain_for_students`.

**The seam policy, statistic by statistic.** Both light series join two satellite eras (VIIRS-like 1992–2011 |
2012–2024, DMSP-like 1992–2013 | 2014–2024). `growth` and `compare_units` never compute a change across the seam on an
original dataset:

- a statistic that scales with light (means, quantiles, totals, the standard deviation) is switched to the
  reharmonized dataset of the same series, and the change is reported with its 95 % interval (for one unit, the
  interval of its era-1 value, value × exp(∓1.96 × link_sd of the statistic's family); for an aggregate of the
  additive statistics, the link's common error of each fifth added in full plus the units' own errors) and the
  evaluation's caveat: no series is validated for change across the seam;
- a count or a lit share is refused, because a link rescales light; it cannot fix counts or shares. So is an
  inequality statistic (the CV, the Gini and the statistics of 2.2), in every dataset, the reharmonized ones included: a
  change of satellite changes how light is spread among pixels, and no link undoes that. The answer gives the change
  within each era instead;
- sizes (pixels, people) do not depend on the satellite and are computed as asked.

`rank` refuses growth across the seam. Every answer names the dataset, the statistic and the dataset's version (2.2)
in its `report_as`, says "not evaluated" for any statistic other than
`ntl_mean` and `ntl_pw` (and for every monthly number), and carries caveats, sources and a citation.

**The months.** `get_monthly_series(dataset, unit, statistic, start, end)` gives one place's months (a unit by geo_id,
INE code or name; a department as `department:La Paz`; or `Bolivia`): each month's value and era, its flags
(`flag_obs_gap` clouds, `flag_fire` fires, `flag_repeat_months` a repeated reconstructed month, `flag_viirs_2012` the
first VIIRS months), and in the reharmonized dataset the 95 % interval of each era-1 value (for a department or
Bolivia, the published envelope). `seasonality(dataset, unit, statistic)` gives each era's typical month over its full
years (era 1 1993–2011, era 2 2013–2024): the median across years of the month over its year's 12-month mean (the
difference, for lit shares and the Gini). The seam falls between 2012-03 and 2012-04: the original monthly dataset
failed amendment 2's seam check, so no change is read across it there. The VIIRS input changed in January 2017 (the
reharmonized dataset reduces the step, does not remove it). The monthly panel is loaded on first use, from the cached
`panel.csv.gz`, into a database of its own; the SQL tables hold the annual datasets.

**Inequality inside the units (2.2).** `get_inequality(place, dataset, period)` gives every inequality statistic of a
unit, a department or Bolivia in one year (an annual dataset; default 2024) or month (a monthly dataset, a core set),
grouped by view: area (the land pixels), people (the pixels weighted by their people), light per person, the NLDI, the
spatial structure of the lit land, the settlements and, 2015–2024, the people statistics with each year's people. It
adds the share of people in lit pixels, to read them with: where many people live in dark pixels, the full people and
light-per-person indices mostly measure who has light at all. For a department or Bolivia it also gives each view's
Theil T and MLD of the lit split into the parts within and between its units (the SQL table `decompositions`). None of
these statistics was evaluated, and light is not income; each dataset's `INEQUALITY.md` defines them.

## Environment

| variable | default | |
|---|---|---|
| `NTL4B_BASE` | `https://quarcs-lab.github.io/ntl4bolivia/` | the website to read (a local preview works) |
| `NTL4B_CACHE` | `~/.cache/ntl4bolivia` | the cache folder |

## Develop

```sh
cd mcp
uv sync
uv run python -m ntl4bolivia_mcp.describe      # the tool list as JSON (the website's AI page reads it)
uv run pytest                                  # starts a local copy of the built site (site/dist) and a real stdio client
NTL4B_DIST=../site/public uv run pytest        # the same against the data build alone (npm run data)
uv build --wheel                               # dist/ntl4bolivia_mcp-2.2.0-py3-none-any.whl
```

`legacy/` keeps the wheels of the earlier servers (1.0.0, 2.0.0, 2.1.0), which the website keeps serving (`npm run mcp` copies
them) so that an installed older server starts and tells its user how to upgrade.

License: CC BY 4.0 ([LICENSE](LICENSE)), for this server's code as for the data and documents it serves. Cite the
dataset you use; see the website's
[Cite page](https://quarcs-lab.github.io/ntl4bolivia/cite/).
