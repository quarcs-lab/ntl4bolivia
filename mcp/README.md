# NTL4Bolivia MCP server

A local [Model Context Protocol](https://modelcontextprotocol.io) server for **NTL4Bolivia 2.0**: night lights for
Bolivia's 343 municipalities and indigenous territories, 1992–2024, in four datasets (`viirs-like-original`,
`viirs-like-reharmonized`, `dmsp-like-original`, `dmsp-like-reharmonized`), each with many zonal statistics per unit
and year: the plain mean `ntl_mean` (the default), the population-weighted mean `ntl_pw`, quantiles, totals, spread,
lit shares and more. Only `ntl_mean` and `ntl_pw` of each dataset (eight series) were evaluated; the common evaluation
says which series to use for what. The server lets an AI assistant (Claude Desktop, Claude Code, Cursor, VS Code and
other MCP clients) look up units, read the findings and documents, run read-only SQL on the panels, and run ready-made
analyses that follow the project's rules.

The server runs on your computer. On first use it downloads about 30 MB from the website (part of the JSON API and,
for each dataset, `panel.csv`, `aggregates.csv` and `anomalies.csv`, plus the shared census and atlas files), checks
every file against its published SHA-256 (`data/catalog.json`), and caches it in `~/.cache/ntl4bolivia/2.0/`.
Nothing is sent anywhere else.

## Install

Needs [uv](https://docs.astral.sh/uv/). The wheel is served by the website.

**Claude Code**

```sh
claude mcp add ntl4bolivia -- uvx --from https://quarcs-lab.github.io/ntl4bolivia/mcp/ntl4bolivia_mcp-2.0.0-py3-none-any.whl ntl4bolivia-mcp
```

**Claude Desktop** (`claude_desktop_config.json`), **Cursor** (`.cursor/mcp.json`) and other clients:

```json
{
  "mcpServers": {
    "ntl4bolivia": {
      "command": "uvx",
      "args": ["--from", "https://quarcs-lab.github.io/ntl4bolivia/mcp/ntl4bolivia_mcp-2.0.0-py3-none-any.whl", "ntl4bolivia-mcp"]
    }
  }
}
```

**VS Code** (`.vscode/mcp.json`): the same, under `"servers"` with `"type": "stdio"`.

**From a clone of the repository:** `uv run --directory mcp ntl4bolivia-mcp`.

ChatGPT and other chat apps that cannot start a local server can read
[`llms.txt`](https://quarcs-lab.github.io/ntl4bolivia/llms.txt) and the
[JSON API](https://quarcs-lab.github.io/ntl4bolivia/api/v2/index.json) instead.

**Upgrading from 1.0.** A 1.0.0 server cannot read the 2.0 website: change `1.0.0` to `2.0.0` in the command
above. Each 1.0 dataset is one statistic of a 2.0 dataset: `viirs-like-original-pw` is `dataset="viirs-like-original",
statistic="ntl_pw"`, and so on. The 1.0 data stay in the GitHub release
[v1.0](https://github.com/quarcs-lab/ntl4bolivia/releases/tag/v1.0).

## Tools

| group | tools |
|---|---|
| data lookup | `list_datasets`, `list_statistics`, `describe_dataset`, `find_unit`, `get_unit`, `get_series`, `get_cross_section`, `compare_units` |
| findings and documents | `get_findings`, `get_recommendation`, `get_scorecard`, `list_documents`, `read_document`, `search_documents` |
| read-only SQL | `list_tables`, `run_sql` (DuckDB; one SELECT; no files, network or settings; 10 s; ≤ 1000 rows) |
| analyses | `growth`, `rank`, `department_summary`, `correlate_with_benchmark` |

Every tool that reads values takes a `statistic` (default `ntl_mean`); an id the dataset lacks is answered with the
reason and the dataset's list of statistics.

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
- a count, a lit share, the CV or the Gini is refused, because a link rescales light; it cannot fix counts or shares.
  The answer gives the change within each era instead;
- sizes (pixels, people) do not depend on the satellite and are computed as asked.

`rank` refuses growth across the seam. Every answer names the dataset, the statistic and the version, says "not
evaluated" for any statistic other than `ntl_mean` and `ntl_pw`, and carries caveats, sources and a citation.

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
uv build --wheel                               # dist/ntl4bolivia_mcp-2.0.0-py3-none-any.whl
```

License: CC BY 4.0 ([LICENSE](LICENSE)), for this server's code as for the data and documents it serves. Cite the
dataset you use; see the website's
[Cite page](https://quarcs-lab.github.io/ntl4bolivia/cite/).
