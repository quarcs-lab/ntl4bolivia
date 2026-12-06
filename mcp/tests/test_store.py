"""The cache: JSON and documents are kept while the website's build (data/catalog.json) is unchanged and fetched again
after a new build; a website of another version is refused with a message that says how to upgrade; a monthly panel is
downloaded only when a monthly tool first needs it, and checked against the catalogue."""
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
    with pytest.raises(DataVersionError, match=r"serves NTL4Bolivia 1\.0; this MCP server .* reads 2\.1.*ai/"):
        s.check_version("1.0")


def test_monthly_panel_is_loaded_on_first_use_and_checked(site, tmp_path):
    s = Store(site["base"], tmp_path)
    s.db                                                            # the annual database: no monthly file
    folder = s.cache / "data" / "viirs-like-monthly-original"
    gz = folder / "data" / "panel.csv.gz"
    assert not folder.exists()
    cols, acols = s.monthly_columns("viirs-like-monthly-original")
    want = s.catalog()["viirs-like-monthly-original/data/panel.csv.gz"]["sha256"]
    assert gz.exists() and s._sha(gz) == want
    assert {"ntl_mean", "share_lit", "flag_obs_gap", "flag_fire", "flag_repeat_months", "flag_viirs_2012"} <= cols
    assert {"zone", "ntl_mean", "obs_none_light_share", "fire_light_share"} <= acols
    assert not (s.cache / "data" / "viirs-like-monthly-reharmonized").exists()     # one dataset at a time

    gz.write_bytes(b"not the panel")                                # a damaged cached copy is downloaded again
    s2 = Store(site["base"], tmp_path)
    s2.monthly_columns("viirs-like-monthly-original")
    assert s2._sha(gz) == want
    n = s2.mquery("SELECT count(*) AS n FROM viirs_like_monthly_original WHERE geo_id = ?", ["BO-04-17-02"])[0]["n"]
    assert n == 393


def test_the_annual_tools_and_the_monthly_tools_keep_to_their_datasets(site, tmp_path):
    s = Store(site["base"], tmp_path)
    with pytest.raises(ValueError, match=r"monthly dataset .*get_monthly_series.*seasonality"):
        s.dataset("viirs-like-monthly-reharmonized")
    with pytest.raises(ValueError, match=r"annual dataset.*viirs-like-monthly-original"):
        s.monthly_dataset("viirs-like-original")
    assert s.any_dataset("viirs-like-monthly-original")["frequency"] == "monthly"
    assert s.any_dataset("viirs-like-original")["frequency"] == "annual"
