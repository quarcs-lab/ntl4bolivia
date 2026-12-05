"""The cache: JSON and documents are kept while the website's build (data/catalog.json) is unchanged and fetched again
after a new build; a website of another version is refused with a message that says how to upgrade."""
import json

import httpx
import pytest

from ntl4bolivia_mcp.data import API, DataVersionError, Store


def test_cached_json_follows_the_build(site, tmp_path):
    s = Store(site["base"], tmp_path)
    real = s.json(API + "index.json")
    cached = s.cache / API / "index.json"
    stamp = cached.with_name("index.json.build")
    assert stamp.read_text() == s._build

    cached.write_text(json.dumps({**real, "description": "edited in the cache"}))
    assert Store(site["base"], tmp_path).json(API + "index.json")["description"] == "edited in the cache"   # same build: cached

    cached.write_text(json.dumps({**real, "description": "edited in the cache"}))
    stamp.write_text("an older build")
    assert Store(site["base"], tmp_path).json(API + "index.json") == real                                   # new build: fetched again


def test_offline_uses_the_cache(site, tmp_path):
    Store(site["base"], tmp_path).json(API + "datasets.json")
    off = Store("http://127.0.0.1:9/ntl4bolivia/", tmp_path)      # nothing listens on port 9
    assert len(off.json(API + "datasets.json")["datasets"]) == 4
    with pytest.raises(httpx.TransportError):
        Store("http://127.0.0.1:9/ntl4bolivia/", tmp_path / "empty").json(API + "datasets.json")


def test_another_version_is_refused(site, tmp_path):
    s = Store(site["base"], tmp_path)
    with pytest.raises(DataVersionError, match=r"serves NTL4Bolivia 1\.0; this MCP server .* reads 2\.0.*ai/"):
        s.check_version("1.0")
