import app as app_module


def test_home(tmp_path, monkeypatch):
    monkeypatch.setattr(app_module, "DB", str(tmp_path / "t.db"))
    client = app_module.app.test_client()
    r = client.get("/")
    assert r.status_code == 200


def test_add_and_list(tmp_path, monkeypatch):
    monkeypatch.setattr(app_module, "DB", str(tmp_path / "t.db"))
    client = app_module.app.test_client()
    assert client.post("/notes", json={"text": "hello"}).status_code == 201
    assert client.get("/notes").get_json()[0]["text"] == "hello"


def test_empty_note_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(app_module, "DB", str(tmp_path / "t.db"))
    client = app_module.app.test_client()
    assert client.post("/notes", json={"text": ""}).status_code == 400
