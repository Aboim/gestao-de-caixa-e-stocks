from typing import List, Optional
from pydantic import BaseModel, computed_field

class ItemBase(BaseModel):
    ProductName: str
    unitPrice: float
    Stock:int


class ItemCreate(ItemBase):
    pass


class ItemUpdate(BaseModel):
    ProductName: Optional[str] = None
    unitPrice: Optional[float] = None
    Stock: Optional[int] = None


class SaleBase(BaseModel):
    ProductItem: int
    Quantity: int


class SaleCreate(SaleBase):
    UnitPrice: Optional[float] = None


class SaleLineCreate(BaseModel):
    """Uma linha de uma venda (produto + quantidade)."""
    ProductItem: int
    Quantity: int


class SaleTransactionCreate(BaseModel):
    """Conjunto de linhas que formam uma única venda (carrinho)."""
    lines: List[SaleLineCreate]


class Sale(SaleBase):
    id: int
    TransactionId: Optional[int] = None
    UnitPrice: float
    Saletotal: float

    class Config:
        from_attributes = True


class ReturnBase(BaseModel):
    SaleId: Optional[int] = None
    ProductItem: int
    Quantity: int
    Reason: str

class ReturnCreate(ReturnBase):
    pass

class Return(ReturnBase):
    id: int

    class Config:
        from_attributes = True


class DashboardSummary(BaseModel):
    total_products: int
    total_stock_value: float
    total_sales_count: int
    total_revenue: float
    total_returns_count: int
    low_stock_products: int


class Item(ItemBase):
    id: int
    ProductName: str
    unitPrice: float
    Stock:int
    DefectiveStock: int = 0
    
    @computed_field
    def formatted_price(self) -> str:
        return f"{self.unitPrice:.2f} €"

    class Config:
        from_attributes = True

