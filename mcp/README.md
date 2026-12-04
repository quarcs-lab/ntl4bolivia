# NTL4Bolivia MCP server

A local [Model Context Protocol](https://modelcontextprotocol.io) server for **NTL4Bolivia 1.0**: eight night-light
datasets for Bolivia's 343 municipalities and indigenous territories, 1992–2024, and the common evaluation that
says which to use for what. It lets an AI assistant (Claude Desktop, Claude Code, Cursor, VS Code and other MCP
clients) look up units, read the findings and documents, run read-only SQL on the panels, and run ready-made analyses
that follow the project's rules.

The server runs on your computer. On first use it downloads about 30 MB from the website (the JSON API and the eight
panel CSVs), checks every file against its published SHA-256, and caches it in `~/.cache/ntl4bolivia/1.0/`.
Nothing is sent anywhere else.

## Install

Needs [uv](https://docs.astral.sh/uv/). The wheel is served by the website.

**Claude Code**

```sh
claude mcp add ntl4bolivia -- uvx --from https://quarcs-lab.github.io/ntl4bolivia/mcp/ntl4bolivia_mcp-1.0.0-py3-none-any.whl ntl4bolivia-mcp
```

**Claude Desktop** (`claude_desktop_config.json`), **Cursor** (`.cursor/mcp.json`) and other clients:

```json
{
  "mcpServers": {
    "ntl4bolivia": {
      "command": "uvx",
      "args": ["--from", "https://quarcs-lab.github.io/ntl4bolivia/mcp/ntl4bolivia_mcp-1.0.0-py3-none-any.whl", "ntl4bolivia-mcp"]
    }
  }
}
```

**VS Code** (`.vscode/mcp.json`): the same, under `"servers"` with `"type": "stdio"`.

**From a clone of the repository:** `uv run --directory mcp ntl4bolivia-mcp`.

ChatGPT and other chat apps that cannot start a local server can read
[`llms.txt`](https://quarcs-lab.github.io/ntl4bolivia/llms.txt) and the
[JSON API](https://quarcs-lab.github.io/ntl4bolivia/api/v1/index.json) instead.

## Tools

| group | tools |
|---|---|
| data lookup | `list_datasets`, `describe_dataset`, `find_unit`, `get_unit`, `get_series`, `get_cross_section`, `compare_units` |
| findings and documents | `get_findings`, `get_recommendation`, `get_scorecard`, `list_documents`, `read_document`, `search_documents` |
| read-only SQL | `list_tables`, `run_sql` (DuckDB; one SELECT; no files, network or settings; 10 s; ≤ 1000 rows) |
| analyses | `growth`, `rank`, `department_summary`, `correlate_with_benchmark` |

Resources: `ntl4bolivia://findings`, `ntl4bolivia://llms-full`, `ntl4bolivia://docs/{dataset}/{doc}`.
Prompts: `profile_municipality`, `which_dataset`, `explain_for_students`.

**The seam policy.** Both light series join two satellite eras. `growth` and `compare_units` never compute a change
across the seam on an original dataset: they switch to the reharmonized dataset of the same series and weight, report
the change with its 95 % interval (for one unit, the interval of its era-1 value; for an aggregate, the link's
common error of each fifth added in full plus the units' own errors), and attach the evaluation's caveat: no dataset
is validated for change across the seam in version 1.0. Every answer names the dataset and version and carries
caveats, sources and a citation.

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
uv build --wheel                               # dist/ntl4bolivia_mcp-1.0.0-py3-none-any.whl
```

License: CC BY 4.0 ([LICENSE](LICENSE)), for this server's code as for the data and documents it serves. Cite the
dataset you use; see the website's
[Cite page](https://quarcs-lab.github.io/ntl4bolivia/cite/).
