def test_login_valid(client):
    resp = client.post("/auth/login", json={"username": "admin", "password": "admin"})
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_password(client):
    resp = client.post("/auth/login", json={"username": "admin", "password": "wrong"})
    assert resp.status_code == 401


def test_login_invalid_username(client):
    resp = client.post("/auth/login", json={"username": "nobody", "password": "admin"})
    assert resp.status_code == 401


def test_protected_endpoint_without_token(client):
    resp = client.get("/items/")
    assert resp.status_code == 401


def test_protected_endpoint_invalid_token(client):
    resp = client.get("/items/", headers={"Authorization": "Bearer invalid"})
    assert resp.status_code == 401


def test_protected_endpoint_valid_token(auth_headers, client):
    resp = client.get("/items/", headers=auth_headers)
    assert resp.status_code == 200
