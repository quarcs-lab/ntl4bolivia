"""The server's tools, resources and prompts as JSON (for the website's AI page, so the page cannot drift from the
server). Usage: python -m ntl4bolivia_mcp.describe > tools.json"""
import asyncio
import json
import sys

from . import DATA_VERSION, __version__
from .server import mcp

GROUPS = {
    "data lookup": ["list_datasets", "list_statistics", "describe_dataset", "find_unit", "get_unit", "get_series",
                    "get_cross_section", "compare_units"],
    "findings and documents": ["get_findings", "get_recommendation", "get_scorecard", "list_documents", "read_document", "search_documents"],
    "read-only SQL": ["list_tables", "run_sql"],
    "analyses": ["growth", "rank", "department_summary", "correlate_with_benchmark"],
    "monthly datasets": ["get_monthly_series", "seasonality"],
    "inequality inside the units": ["get_inequality"],
}


async def describe() -> dict:
    tools = {t.name: t for t in await mcp.list_tools()}
    grouped = [g for names in GROUPS.values() for g in names]
    missing = set(tools) - set(grouped)
    if missing:
        raise SystemExit(f"describe: tools without a group: {sorted(missing)}")
    res = await mcp.list_resources()
    tpl = await mcp.list_resource_templates()
    prompts = await mcp.list_prompts()
    return {
        "server": "ntl4bolivia", "package": "ntl4bolivia-mcp", "version": __version__, "data_version": DATA_VERSION,
        "groups": [{"group": g, "tools": [{"name": n, "description": " ".join((tools[n].description or "").split()),
                                           "parameters": {k: {kk: vv for kk, vv in v.items() if kk in ("type", "description", "enum", "default", "anyOf")}
                                                          for k, v in tools[n].input_schema.get("properties", {}).items()},
                                           "required": tools[n].input_schema.get("required", [])} for n in names]}
                   for g, names in GROUPS.items()],
        "resources": [{"uri": str(r.uri), "description": r.description} for r in res] + [{"uri": t.uri_template, "description": t.description} for t in tpl],
        "prompts": [{"name": p.name, "description": p.description, "arguments": [a.name for a in (p.arguments or [])]} for p in prompts],
    }


if __name__ == "__main__":
    json.dump(asyncio.run(describe()), sys.stdout, indent=1, ensure_ascii=False)
    sys.stdout.write("\n")
