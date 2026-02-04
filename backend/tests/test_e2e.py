from fastapi.testclient import TestClient
from app.main import app
import io
import fitz

client = TestClient(app)


def test_e2e_flow():
    # Register
    res = client.post("/api/v1/auth/register", json={"email": "demo@eoex.pub", "password": "secret"})
    assert res.status_code in (200, 201, 400)

    # Login
    res = client.post("/api/v1/auth/login", json={"email": "demo@eoex.pub", "password": "secret"})
    assert res.status_code == 200
    token = res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Subscription plans + subscribe
    res = client.get("/api/v1/subscriptions/plans")
    assert res.status_code == 200
    plan_id = res.json()[0]["id"]

    res = client.post("/api/v1/subscriptions", json={"planId": plan_id, "paymentMethodId": "demo"}, headers=headers)
    assert res.status_code == 201

    # Create magazine
    res = client.post(
        "/api/v1/magazines",
        json={"templateId": "eoex-flagship-v1", "title": "EOEX Test Issue"},
        headers=headers,
    )
    assert res.status_code == 201
    magazine_id = res.json()["id"]

    # Publish
    res = client.post(f"/api/v1/magazines/{magazine_id}/publish", headers=headers)
    assert res.status_code == 202
    flipbook_id = res.json()["flipbookId"]

    # Fetch flipbook
    res = client.get(f"/api/v1/flipbooks/{flipbook_id}", headers=headers)
    assert res.status_code == 200
    assert "pages" in res.json()


def test_import_pdf_and_delete():
    # Login with demo user
    res = client.post("/api/v1/auth/login", json={"email": "demo@eoex.pub", "password": "secret"})
    assert res.status_code == 200
    token = res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create a minimal PDF in memory
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "EOEX PDF Import")
    pdf_bytes = doc.tobytes()
    doc.close()

    files = {
        "pdf": ("sample.pdf", io.BytesIO(pdf_bytes), "application/pdf"),
    }
    data = {"title": "Imported Demo"}
    res = client.post("/api/v1/magazines/import-pdf", files=files, data=data, headers=headers)
    assert res.status_code == 201
    magazine_id = res.json()["id"]

    # Ensure cover is present after import
    res = client.get("/api/v1/magazines", headers=headers)
    assert res.status_code == 200
    imported = [m for m in res.json() if m["id"] == magazine_id][0]
    assert imported["coverImageUrl"]

    # Delete magazine
    res = client.delete(f"/api/v1/magazines/{magazine_id}", headers=headers)
    assert res.status_code == 204


def test_demo_login():
    res = client.post("/api/v1/auth/login", json={"email": "demo@eoex.pub", "password": "secret"})
    assert res.status_code == 200


def test_delete_magazine():
    res = client.post("/api/v1/auth/login", json={"email": "demo@eoex.pub", "password": "secret"})
    token = res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    res = client.post(
        "/api/v1/magazines",
        json={"templateId": "eoex-flagship-v1", "title": "Delete Me"},
        headers=headers,
    )
    magazine_id = res.json()["id"]

    res = client.delete(f"/api/v1/magazines/{magazine_id}", headers=headers)
    assert res.status_code == 204
