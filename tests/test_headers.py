import app as app_module

EXPECTED = [
    "Content-Security-Policy",
    "X-Content-Type-Options",
    "Cross-Origin-Resource-Policy",
    "Permissions-Policy",
    "Cache-Control",
]


def test_security_headers_present(tmp_path, monkeypatch):
    monkeypatch.setattr(app_module, "DB", str(tmp_path / "t.db"))
    client = app_module.app.test_client()
    for path in ["/", "/notes", "/search?q=x"]:
        r = client.get(path)
        for header in EXPECTED:
            assert header in r.headers, f"{header} missing on {path}"
    assert r.headers["X-Content-Type-Options"] == "nosniff"
