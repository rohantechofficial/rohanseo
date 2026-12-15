from app.utils.seo import analyze_html
HTML='<html><head><title>Test Page Title Here</title><meta name="description" content="A good description that is long enough to pass the check for length here."><link rel="canonical" href="https://example.com/"></head><body><h1>Main</h1><h2>Sub</h2><img src="a.png" alt="x"><img src="b.png"><a href="/internal">i</a><a href="https://other.com">e</a><script type="application/ld+json">{\"@type\":\"Article\"}</script></body></html>'
def test_analyze():
    r=analyze_html(HTML,"https://example.com/",200)
    assert r["title"]=="Test Page Title Here"; assert r["h1_count"]==1; assert r["images_missing_alt"]==1
    assert r["internal_links"]==1 and r["external_links"]==1; assert r["structured_data_count"]==1; assert r["https"] is True
def test_missing_title_recommendation():
    r=analyze_html("<html><body></body></html>","https://example.com/",200)
    assert any("title" in x.lower() for x in r["recommendations"])
