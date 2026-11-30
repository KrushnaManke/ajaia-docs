from fastapi.testclient import TestClient

from conftest import login


def test_private_document_is_not_visible_to_other_users(client: TestClient):
    owner_client = login(TestClient(client.app), "krishna@example.com")
    created = owner_client.post(
        "/documents",
        json={"title": "Private notes", "content": {"type": "doc", "content": []}},
    )
    assert created.status_code == 201

    other_client = login(TestClient(client.app), "rahul@example.com")
    response = other_client.get(f"/documents/{created.json()['id']}")
    assert response.status_code == 404


def test_owner_can_share_and_revoke_editor_access(client: TestClient):
    owner_client = login(TestClient(client.app), "krishna@example.com")
    created = owner_client.post("/documents", json={"title": "Team notes"})
    document_id = created.json()["id"]

    shared = owner_client.post(
        f"/documents/{document_id}/shares",
        json={"email": "rahul@example.com", "role": "editor"},
    )
    assert shared.status_code == 201
    share_id = shared.json()["id"]

    collaborator = login(TestClient(client.app), "rahul@example.com")
    assert collaborator.get(f"/documents/{document_id}").status_code == 200
    update = collaborator.patch(
        f"/documents/{document_id}",
        json={"content": {"type": "doc", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Edited by Rahul"}]}]}},
    )
    assert update.status_code == 200
    assert update.json()["content"]["content"][0]["content"][0]["text"] == "Edited by Rahul"

    listing = owner_client.get(f"/documents/{document_id}/shares")
    assert listing.status_code == 200
    assert [share["user"]["email"] for share in listing.json()] == ["rahul@example.com"]
    revoked = owner_client.delete(f"/shares/{share_id}")
    assert revoked.status_code == 204
    assert collaborator.get(f"/documents/{document_id}").status_code == 404


def test_login_logout_and_upload_validation(client: TestClient):
    session = login(TestClient(client.app), "priya@example.com")
    me = session.get("/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == "priya@example.com"
    assert session.post("/auth/logout").status_code == 204
    assert session.get("/auth/me").status_code == 401

    logged_in = login(TestClient(client.app), "priya@example.com")
    uploaded = logged_in.post(
        "/documents/upload",
        files={"file": ("draft.md", "# Hello\n\nA **bold** note.", "text/markdown")},
    )
    assert uploaded.status_code == 201
    assert uploaded.json()["content"]["content"][0]["type"] == "heading"
    assert uploaded.json()["content"]["content"][1]["content"][1]["marks"][0]["type"] == "bold"

    invalid = logged_in.post("/documents/upload", files={"file": ("draft.pdf", b"no", "application/pdf")})
    assert invalid.status_code == 415

    invalid_utf8 = logged_in.post(
        "/documents/upload",
        files={"file": ("draft.txt", b"\xff", "text/plain")},
    )
    assert invalid_utf8.status_code == 400
    oversized = logged_in.post(
        "/documents/upload",
        files={"file": ("large.txt", b"x" * (2 * 1024 * 1024 + 1), "text/plain")},
    )
    assert oversized.status_code == 413
