from app.utils.ssrf import validate_url, normalize_domain
def test_blocks_private():
    ok,_=validate_url("http://127.0.0.1/admin"); assert not ok
    ok,_=validate_url("http://10.0.0.5/"); assert not ok
    ok,_=validate_url("http://192.168.1.1/"); assert not ok
    ok,_=validate_url("http://169.254.169.254/latest/meta-data/"); assert not ok
def test_blocks_non_http():
    ok,_=validate_url("ftp://example.com/"); assert not ok
def test_allows_public(monkeypatch):
    # Sandbox DNS maps example.com to reserved 198.18/15, so patch DNS to a real global IP.
    import socket
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 0))])
    ok,_=validate_url("https://example.com/"); assert ok
def test_normalize():
    assert normalize_domain("https://www.Example.com/path")== "example.com"
