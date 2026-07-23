def test_create_return_restores_stock(auth_headers, client):
    p = {"ProductName": "Returnable", "unitPrice": 10.0, "Stock": 50}
    pid = client.post("/items/", json=p, headers=auth_headers).json()["id"]

    sale_resp = client.post(
        "/sales/", json={"lines": [{"ProductItem": pid, "Quantity": 5}]}, headers=auth_headers
    )
    sale_id = sale_resp.json()[0]["id"]

    return_payload = {
        "SaleId": sale_id,
        "ProductItem": pid,
        "Quantity": 3,
        "Reason": "Customer return",
    }
    resp = client.post("/returns/", json=return_payload, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["Quantity"] == 3
    assert data["Reason"] == "Customer return"

    get_resp = client.get(f"/items/{pid}", headers=auth_headers)
    assert get_resp.json()["Stock"] == 48


def test_return_without_sale_id(auth_headers, client):
    p = {"ProductName": "NoSale", "unitPrice": 5.0, "Stock": 10}
    pid = client.post("/items/", json=p, headers=auth_headers).json()["id"]

    return_payload = {
        "SaleId": None,
        "ProductItem": pid,
        "Quantity": 2,
        "Reason": "Unsold return",
    }
    resp = client.post("/returns/", json=return_payload, headers=auth_headers)
    assert resp.status_code == 200

    get_resp = client.get(f"/items/{pid}", headers=auth_headers)
    assert get_resp.json()["Stock"] == 12


def test_return_nonexistent_sale(auth_headers, client):
    return_payload = {
        "SaleId": 9999,
        "ProductItem": 1,
        "Quantity": 1,
        "Reason": "Test",
    }
    resp = client.post("/returns/", json=return_payload, headers=auth_headers)
    assert resp.status_code == 404


def test_return_quantity_exceeds_sale(auth_headers, client):
    p = {"ProductName": "LimitedSale", "unitPrice": 2.0, "Stock": 20}
    pid = client.post("/items/", json=p, headers=auth_headers).json()["id"]

    sale_resp = client.post(
        "/sales/", json={"lines": [{"ProductItem": pid, "Quantity": 2}]}, headers=auth_headers
    )
    sale_id = sale_resp.json()[0]["id"]

    return_payload = {
        "SaleId": sale_id,
        "ProductItem": pid,
        "Quantity": 10,
        "Reason": "Too many",
    }
    resp = client.post("/returns/", json=return_payload, headers=auth_headers)
    assert resp.status_code == 400


def test_return_mismatched_product(auth_headers, client):
    p1 = {"ProductName": "A", "unitPrice": 1.0, "Stock": 10}
    p2 = {"ProductName": "B", "unitPrice": 1.0, "Stock": 10}
    pid1 = client.post("/items/", json=p1, headers=auth_headers).json()["id"]
    pid2 = client.post("/items/", json=p2, headers=auth_headers).json()["id"]

    sale_resp = client.post(
        "/sales/", json={"lines": [{"ProductItem": pid1, "Quantity": 2}]}, headers=auth_headers
    )
    sale_id = sale_resp.json()[0]["id"]

    return_payload = {
        "SaleId": sale_id,
        "ProductItem": pid2,
        "Quantity": 1,
        "Reason": "Mismatch",
    }
    resp = client.post("/returns/", json=return_payload, headers=auth_headers)
    assert resp.status_code == 400


def test_get_returns(auth_headers, client):
    p = {"ProductName": "R", "unitPrice": 1.0, "Stock": 100}
    pid = client.post("/items/", json=p, headers=auth_headers).json()["id"]

    client.post(
        "/returns/",
        json={"SaleId": None, "ProductItem": pid, "Quantity": 1, "Reason": "Test"},
        headers=auth_headers,
    )

    resp = client.get("/returns/", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
