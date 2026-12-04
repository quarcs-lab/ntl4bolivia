"""Fixtures: a local copy of the built website (site/dist, built with SITE_BASE=/ntl4bolivia/) served over HTTP,
and a real MCP client that starts the server over stdio against it."""
import functools
import http.server
import json
import os
import sys
import threading
from contextlib import asynccontextmanager
from pathlib import Path

import pytest
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

DIST = Path(__file__).resolve().parents[2] / "site" / "dist"


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture(scope="session")
def site(tmp_path_factory):
    if not (DIST / "api" / "v1" / "index.json").exists():
        pytest.skip("build the site first: cd site && npm run data && SITE_BASE=/ntl4bolivia/ npm run build")
    root = tmp_path_factory.mktemp("www")
    (root / "ntl4bolivia").symlink_to(DIST)
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
    h.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield {"base": f"http://127.0.0.1:{srv.server_address[1]}/ntl4bolivia/", "dist": DIST,
           "cache": str(tmp_path_factory.mktemp("cache"))}
    srv.shutdown()


@pytest.fixture
def mcp_call(site):
    @asynccontextmanager
    async def session():
        env = {**os.environ, "NTL4B_BASE": site["base"], "NTL4B_CACHE": site["cache"]}
        params = StdioServerParameters(command=sys.executable, args=["-m", "ntl4bolivia_mcp"], env=env)
        async with stdio_client(params) as (r, w), ClientSession(r, w) as s:
            await s.initialize()
            yield s

    async def call(name, **args):
        async with session() as s:
            res = await s.call_tool(name, args)
            text = "".join(c.text for c in res.content if getattr(c, "type", "") == "text")
            return json.loads(text)
    call.session = session
    return call
