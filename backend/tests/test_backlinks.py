from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)
def test_authority_not_configured():
    # login first (register may already exist)
    client.post("/api/auth/register", json={"name":"Auth Test","email":"auth-test@example.com","password":"password123"})
    r=client.post("/api/auth/login", json={"email":"auth-test@example.com","password":"password123"})
    tok=r.json()["access_token"]
    r=client.get("/api/authority/example.com", headers={"Authorization":f"Bearer {tok}"})
    assert r.status_code==200; assert r.json()["error"]=="provider_not_configured"; assert r.json()["da"] is None
