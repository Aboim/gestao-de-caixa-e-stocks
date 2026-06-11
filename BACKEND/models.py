from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Float
from sqlalchemy.orm import relationship

if __package__:
    from .database import Base
else:
    from database import Base

class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    ProductName = Column(String(255), index=True)
    unitPrice = Column(Float, index=True)
    Stock = Column(Integer, index=True)
    DefectiveStock = Column(Integer, default=0, index=True)

    sales = relationship("Sale", back_populates="item")


class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    TransactionId = Column(Integer, index=True, nullable=True)  # agrupa linhas da mesma compra
    ProductItem = Column(Integer, ForeignKey("items.id"))
    Quantity = Column(Integer)
    UnitPrice = Column(Float)
    Saletotal = Column(Float)

    item = relationship("Item", back_populates="sales")


class Return(Base):
    __tablename__ = "returns"

    id = Column(Integer, primary_key=True, index=True)
    SaleId = Column(Integer, ForeignKey("sales.id"))
    ProductItem = Column(Integer, ForeignKey("items.id"))
    Quantity = Column(Integer)
    Reason = Column(String(255))
    
    sale = relationship("Sale")
    item = relationship("Item")
    