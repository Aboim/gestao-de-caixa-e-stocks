def test_create_sale_transaction_single_line(auth_headers, client):
    p = {"ProductName": "Product A", "unitPrice": 10.0, "Stock": 100}
    create_resp = client.post("/items/", json=p, headers=auth_headers)
    pid = create_resp.json()["id"]

    sale_payload = {"lines": [{"ProductItem": pid, "Quantity": 3}]}
    resp = client.post("/sales/", json=sale_payload, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["Quantity"] == 3
    assert data[0]["Saletotal"] == 30.0
    assert data[0]["TransactionId"] is not None


def test_create_sale_transaction_multiple_lines(auth_headers, client):
    p1 = {"ProductName": "Item 1", "unitPrice": 5.0, "Stock": 50}
    p2 = {"ProductName": "Item 2", "unitPrice": 3.0, "Stock": 30}
    pid1 = client.post("/items/", json=p1, headers=auth_headers).json()["id"]
    pid2 = client.post("/items/", json=p2, headers=auth_headers).json()["id"]

    sale_payload = {
        "lines": [
            {"ProductItem": pid1, "Quantity": 2},
            {"ProductItem": pid2, "Quantity": 4},
        ]
    }
    resp = client.post("/sales/", json=sale_payload, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2
    assert data[0]["TransactionId"] == data[1]["TransactionId"]


def test_sale_deducts_stock(auth_headers, client):
    p = {"ProductName": "StockTest", "unitPrice": 5.0, "Stock": 20}
    pid = client.post("/items/", json=p, headers=auth_headers).json()["id"]

    sale_payload = {"lines": [{"ProductItem": pid, "Quantity": 7}]}
    resp = client.post("/sales/", json=sale_payload, headers=auth_headers)
    assert resp.status_code == 200

    get_resp = client.get(f"/items/{pid}", headers=auth_headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["Stock"] == 13


def test_sale_insufficient_stock(auth_headers, client):
    p = {"ProductName": "LowStock", "unitPrice": 2.0, "Stock": 3}
    pid = client.post("/items/", json=p, headers=auth_headers).json()["id"]

    sale_payload = {"lines": [{"ProductItem": pid, "Quantity": 10}]}
    resp = client.post("/sales/", json=sale_payload, headers=auth_headers)
    assert resp.status_code == 400


def test_sale_nonexistent_product(auth_headers, client):
    sale_payload = {"lines": [{"ProductItem": 9999, "Quantity": 1}]}
    resp = client.post("/sales/", json=sale_payload, headers=auth_headers)
    assert resp.status_code == 404


def test_get_sales(auth_headers, client):
    p = {"ProductName": "S", "unitPrice": 1.0, "Stock": 100}
    pid = client.post("/items/", json=p, headers=auth_headers).json()["id"]
    client.post("/sales/", json={"lines": [{"ProductItem": pid, "Quantity": 5}]}, headers=auth_headers)

    resp = client.get("/sales/", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1


def test_sale_transaction_empty_lines(auth_headers, client):
    resp = client.post("/sales/", json={"lines": []}, headers=auth_headers)
    assert resp.status_code == 400


def test_sale_transaction_increments_transaction_id(auth_headers, client):
    p1 = {"ProductName": "P1", "unitPrice": 1.0, "Stock": 100}
    p2 = {"ProductName": "P2", "unitPrice": 1.0, "Stock": 100}
    pid1 = client.post("/items/", json=p1, headers=auth_headers).json()["id"]
    pid2 = client.post("/items/", json=p2, headers=auth_headers).json()["id"]

    r1 = client.post("/sales/", json={"lines": [{"ProductItem": pid1, "Quantity": 1}]}, headers=auth_headers)
    r2 = client.post("/sales/", json={"lines": [{"ProductItem": pid2, "Quantity": 1}]}, headers=auth_headers)

    tid1 = r1.json()[0]["TransactionId"]
    tid2 = r2.json()[0]["TransactionId"]
    assert tid2 > tid1
