"""The publisher spider must issue requests through Scrapy's async start() API.

Scrapy 2.13+ calls Spider.start(); newer releases no longer call
start_requests(), which silently produced crawls with zero pages.
"""

import asyncio

import scrapers.publisher.spider as spider


def test_start_yields_only_reviewed_seeds_per_market(tmp_path, monkeypatch):
    (tmp_path / "publisher_seeds.csv").write_text(
        "seed_id,start_urls,publishers,titles,reviewed\n"
        "example.com,https://example.com,X,t,yes\n"
        "other.com,https://other.com,Y,t,no\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(spider, "CONFIG", tmp_path)
    s = spider.PublisherSpider(markets="KR,GB")

    async def collect():
        return [r async for r in s.start()]

    requests = asyncio.run(collect())
    assert [(r.url, r.meta["market"], r.meta["seed_id"]) for r in requests] == [
        ("https://example.com/", "KR", "example.com"),
        ("https://example.com/", "GB", "example.com"),
    ]


def test_cap_middleware_drops_queued_requests_after_cap():
    import pytest
    import scrapy
    from scrapy.exceptions import IgnoreRequest

    s = spider.PublisherSpider(markets="KR", max_pages_per_seed=2)
    mw = spider.SeedPageCapMiddleware(crawler=None)
    req = scrapy.Request("https://example.com/a", meta={"seed_id": "example.com", "market": "KR"})
    other = scrapy.Request("https://example.com/robots.txt")
    assert mw.process_request(req, s) is None
    s.page_counts[("example.com", "KR")] = 2
    with pytest.raises(IgnoreRequest):
        mw.process_request(req, s)
    assert mw.process_request(other, s) is None  # robots.txt etc. pass through
    gb = scrapy.Request("https://example.com/a", meta={"seed_id": "example.com", "market": "GB"})
    assert mw.process_request(gb, s) is None  # cap is per market
