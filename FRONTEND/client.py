import os
import httpx
from typing import List, Optional, Dict, Any

# URL do backend: usa variável de ambiente ou default local
BACKEND_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:8000")


class StockSystemAPI:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (base_url or BACKEND_URL).rstrip("/")
        self._token: Optional[str] = None
        self._client_instance = None

    def _headers(self) -> Dict[str, str]:
        if self._token:
            return {"Authorization": f"Bearer {self._token}"}
        return {}

    @property
    def client(self):
        if self._client_instance is None:
            self._client_instance = httpx.AsyncClient(base_url=self.base_url, timeout=10.0)
        return self._client_instance

    async def close(self):
        if self._client_instance:
            await self._client_instance.aclose()

    async def login(self, username: str, password: str) -> bool:
        try:
            response = await self.client.post(
                "/auth/login",
                json={"username": username, "password": password},
            )
            if response.status_code == 200:
                data = response.json()
                self._token = data.get("access_token")
                return self._token is not None
            return False
        except httpx.HTTPError:
            return False

    def _normalize_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Converte campos do backend (PascalCase) para o formato esperado pelo frontend."""
        return {
            "id": item.get("id"),
            "name": item.get("ProductName", ""),
            "price": item.get("unitPrice", 0),
            "stock": item.get("Stock", 0),
        }

    def _normalize_sale(self, sale: Dict[str, Any]) -> Dict[str, Any]:
        """Converte campos do backend para o formato esperado pelo frontend."""
        return {
            "id": sale.get("id"),
            "transaction_id": sale.get("TransactionId"),
            "product_id": sale.get("ProductItem"),
            "quantity": sale.get("Quantity", 0),
            "total": sale.get("Saletotal", 0),
        }

    def _normalize_return(self, ret: Dict[str, Any]) -> Dict[str, Any]:
        """Converte campos do backend para o formato esperado pelo frontend."""
        return {
            "id": ret.get("id"),
            "sale_id": ret.get("SaleId"),
            "product_id": ret.get("ProductItem"),
            "quantity": ret.get("Quantity", 0),
            "reason": ret.get("Reason", ""),
        }

    async def get_products(self, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        try:
            response = await self.client.get("/items/", params={"skip": skip, "limit": limit}, headers=self._headers())
            response.raise_for_status()
            data = response.json()
            return [self._normalize_item(item) for item in data] if isinstance(data, list) else []
        except httpx.HTTPError as e:
            print(f"Error fetching products: {e}")
            return []

    async def create_product(self, product_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            payload = {
                "ProductName": product_data.get("name", ""),
                "unitPrice": float(product_data.get("price", 0)),
                "Stock": int(product_data.get("stock", 0)),
            }
            response = await self.client.post("/items/", json=payload, headers=self._headers())
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            print(f"Error creating product: {e}")
            return None

    async def update_product(self, product_id: int, product_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            payload = {
                "ProductName": product_data.get("name"),
                "unitPrice": product_data.get("price"),
                "Stock": product_data.get("stock"),
            }
            payload = {k: v for k, v in payload.items() if v is not None}
            response = await self.client.patch(f"/items/{product_id}", json=payload, headers=self._headers())
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            print(f"Error updating product: {e}")
            return None

    async def delete_product(self, product_id: int) -> bool:
        try:
            response = await self.client.delete(f"/items/{product_id}", headers=self._headers())
            response.raise_for_status()
            return True
        except httpx.HTTPError as e:
            print(f"Error deleting product: {e}")
            return False

    async def get_sales(self, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        try:
            response = await self.client.get("/sales/", params={"skip": skip, "limit": limit}, headers=self._headers())
            response.raise_for_status()
            data = response.json()
            return [self._normalize_sale(s) for s in data] if isinstance(data, list) else []
        except httpx.HTTPError as e:
            print(f"Error fetching sales: {e}")
            return []

    async def create_sale_transaction(self, lines: List[Dict[str, Any]]) -> Optional[List[Dict[str, Any]]]:
        """Regista um carrinho como uma única venda (várias linhas, um TransactionId)."""
        try:
            payload = {
                "lines": [
                    {"ProductItem": int(line.get("product_id")), "Quantity": int(line.get("quantity", 1))}
                    for line in lines
                ]
            }
            response = await self.client.post("/sales/", json=payload, headers=self._headers())
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            print(f"Error creating sale transaction: {e}")
            return None

    async def create_return(self, return_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            payload = {
                "SaleId": int(return_data.get("sale_id")),
                "ProductItem": int(return_data.get("product_id")),
                "Quantity": int(return_data.get("quantity", 1)),
                "Reason": return_data.get("reason", ""),
            }
            response = await self.client.post("/returns/", json=payload, headers=self._headers())
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            print(f"Error creating return: {e}")
            return None

    async def get_returns(self, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        try:
            response = await self.client.get("/returns/", params={"skip": skip, "limit": limit}, headers=self._headers())
            response.raise_for_status()
            data = response.json()
            return [self._normalize_return(r) for r in data] if isinstance(data, list) else []
        except httpx.HTTPError as e:
            print(f"Error fetching returns: {e}")
            return []

    async def check_connection(self) -> bool:
        try:
            response = await self.client.get("/health", timeout=2.0)
            return response.status_code == 200
        except httpx.HTTPError:
            return False
