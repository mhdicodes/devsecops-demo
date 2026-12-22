import tempfile
from pathlib import Path

from hypothesis import given, settings
from hypothesis import strategies as st

import app as app_module

# Any text without lone surrogates (they cannot be sent over HTTP anyway)
safe_text = st.text(alphabet=st.characters(blacklist_categories=("Cs",)), max_size=200)


def fresh_client():
    """A new empty database for every random example."""
    app_module.DB = str(Path(tempfile.mkdtemp()) / "fuzz.db")
    return app_module.app.test_client()


@settings(max_examples=200, deadline=None)
@given(text=safe_text)
def test_add_note_never_crashes(text):
    client = fresh_client()
    response = client.post("/notes", json={"text": text})
    expected = 201 if text.strip() else 400
    assert response.status_code == expected


@settings(max_examples=200, deadline=None)
@given(query=safe_text)
def test_search_never_crashes(query):
    client = fresh_client()
    client.post("/notes", json={"text": "hello"})
    response = client.get("/search", query_string={"q": query})
    # Whatever the input, the server must answer normally with a list
    assert response.status_code == 200
    assert isinstance(response.get_json(), list)


def test_sql_injection_payload_returns_nothing():
    client = fresh_client()
    client.post("/notes", json={"text": "secret note"})
    response = client.get("/search", query_string={"q": "' OR '1'='1"})
    assert response.status_code == 200
    assert response.get_json() == []
