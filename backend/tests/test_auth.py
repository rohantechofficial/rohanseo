from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)
def test_register_login_me():
    r=client.post("/api/auth/register", json={"name":"Test User","email":"test@example.com","password":"password123"})
    assert r.status_code in (200,400)  # 400 if re-run / first user already exists
    r=client.post("/api/auth/login", json={"email":"test@example.com","password":"password123"})
    assert r.status_code==200; tok=r.json()["access_token"]
    r=client.get("/api/auth/me", headers={"Authorization":f"Bearer {tok}"}); assert r.status_code==200
def test_health():
    assert client.get("/health").status_code==200
