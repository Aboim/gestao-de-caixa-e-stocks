def test_dashboard_summary_empty(auth_headers, client):
    resp = client.get("/dashboard/summary", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_products"] == 0
    assert data["total_stock_value"] == 0.0
    assert data["total_sales_count"] == 0
    assert data["total_revenue"] == 0.0
    assert data["total_returns_count"] == 0
    assert data["low_stock_products"] == 0


def test_dashboard_summary_with_data(auth_headers, client):
    p1 = {"ProductName": "A", "unitPrice": 10.0, "Stock": 3}
    p2 = {"ProductName": "B", "unitPrice": 5.0, "Stock": 20}
    pid1 = client.post("/items/", json=p1, headers=auth_headers).json()["id"]
    pid2 = client.post("/items/", json=p2, headers=auth_headers).json()["id"]

    client.post(
        "/sales/",
        json={"lines": [{"ProductItem": pid1, "Quantity": 1}, {"ProductItem": pid2, "Quantity": 2}]},
        headers=auth_headers,
    )

    client.post(
        "/returns/",
        json={"SaleId": None, "ProductItem": pid1, "Quantity": 1, "Reason": "Test"},
        headers=auth_headers,
    )

    resp = client.get("/dashboard/summary", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()

    assert data["total_products"] == 2
    assert data["total_stock_value"] == (3 * 10.0) + (18 * 5.0)
    assert data["total_sales_count"] == 2
    assert data["total_revenue"] == (1 * 10.0) + (2 * 5.0)
    assert data["total_returns_count"] == 1
    assert data["low_stock_products"] == 1


def test_dashboard_low_stock_detection(auth_headers, client):
    p1 = {"ProductName": "Low", "unitPrice": 1.0, "Stock": 2}
    p2 = {"ProductName": "Ok", "unitPrice": 1.0, "Stock": 10}
    p3 = {"ProductName": "Exactly5", "unitPrice": 1.0, "Stock": 5}
    client.post("/items/", json=p1, headers=auth_headers)
    client.post("/items/", json=p2, headers=auth_headers)
    client.post("/items/", json=p3, headers=auth_headers)

    resp = client.get("/dashboard/summary", headers=auth_headers)
    assert resp.json()["low_stock_products"] == 1


def test_dashboard_protected(client):
    resp = client.get("/dashboard/summary")
    assert resp.status_code == 401
