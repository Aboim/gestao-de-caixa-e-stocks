def test_create_product(auth_headers, client):
    payload = {"ProductName": "Test Product", "unitPrice": 9.99, "Stock": 50}
    resp = client.post("/items/", json=payload, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["ProductName"] == "Test Product"
    assert data["unitPrice"] == 9.99
    assert data["Stock"] == 50
    assert data["id"] is not None


def test_get_all_products(auth_headers, client):
    p1 = {"ProductName": "A", "unitPrice": 1.0, "Stock": 10}
    p2 = {"ProductName": "B", "unitPrice": 2.0, "Stock": 20}
    client.post("/items/", json=p1, headers=auth_headers)
    client.post("/items/", json=p2, headers=auth_headers)

    resp = client.get("/items/", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2


def test_get_single_product(auth_headers, client):
    payload = {"ProductName": "Single", "unitPrice": 5.0, "Stock": 3}
    create_resp = client.post("/items/", json=payload, headers=auth_headers)
    pid = create_resp.json()["id"]

    resp = client.get(f"/items/{pid}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["ProductName"] == "Single"


def test_get_product_not_found(auth_headers, client):
    resp = client.get("/items/9999", headers=auth_headers)
    assert resp.status_code == 404


def test_update_product(auth_headers, client):
    payload = {"ProductName": "Old", "unitPrice": 1.0, "Stock": 5}
    create_resp = client.post("/items/", json=payload, headers=auth_headers)
    pid = create_resp.json()["id"]

    update = {"ProductName": "Updated", "unitPrice": 2.5}
    resp = client.patch(f"/items/{pid}", json=update, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["ProductName"] == "Updated"
    assert data["unitPrice"] == 2.5
    assert data["Stock"] == 5


def test_update_product_not_found(auth_headers, client):
    resp = client.patch("/items/9999", json={"ProductName": "X"}, headers=auth_headers)
    assert resp.status_code == 404


def test_delete_product(auth_headers, client):
    payload = {"ProductName": "ToDelete", "unitPrice": 1.0, "Stock": 1}
    create_resp = client.post("/items/", json=payload, headers=auth_headers)
    pid = create_resp.json()["id"]

    resp = client.delete(f"/items/{pid}", headers=auth_headers)
    assert resp.status_code == 200

    get_resp = client.get(f"/items/{pid}", headers=auth_headers)
    assert get_resp.status_code == 404


def test_delete_product_not_found(auth_headers, client):
    resp = client.delete("/items/9999", headers=auth_headers)
    assert resp.status_code == 404
