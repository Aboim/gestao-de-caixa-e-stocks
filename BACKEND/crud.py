from sqlalchemy import func
from sqlalchemy.orm import Session
from fastapi import HTTPException

if __package__:
    from . import models, schemas
else:
    import models
    import schemas



def get_items(db: Session, skip: int = 0, limit: int = 100):
    return (
        db.query(models.Item)
        .order_by(models.Item.id)
        .offset(skip)
        .limit(limit)
        .all()
    )



def get_item(db: Session, id: int):
    return db.query(models.Item).filter(models.Item.id == id).first()


def create_item(db: Session, item: schemas.ItemCreate):
    db_item = models.Item(
        ProductName=item.ProductName,
        unitPrice=item.unitPrice,
        Stock=item.Stock
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


def update_item(db: Session, id: int, item: schemas.ItemUpdate):
    db_item = get_item(db, id=id)
    if not db_item:
        return None
    if item.ProductName is not None:
        db_item.ProductName = item.ProductName
    if item.unitPrice is not None:
        db_item.unitPrice = item.unitPrice
    if item.Stock is not None:
        db_item.Stock = item.Stock
    db.commit()
    db.refresh(db_item)
    return db_item


def create_sale(db: Session, sale: schemas.SaleCreate):
    item = db.query(models.Item).filter(models.Item.id == sale.ProductItem).first()
    if not item:
        raise HTTPException(status_code=404, detail="ProductItem not found")
    
    if item.Stock < sale.Quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    
    # Calculate UnitPrice if not provided
    unit_price = sale.UnitPrice if sale.UnitPrice is not None else item.unitPrice
    
    # Create Sale record
    db_sale = models.Sale(
        ProductItem=sale.ProductItem,
        Quantity=sale.Quantity,
        UnitPrice=unit_price,
        Saletotal=unit_price * sale.Quantity
    )
    
    # Deduct stock
    item.Stock -= sale.Quantity
    
    db.add(db_sale)
    db.commit()
    db.refresh(db_sale)
    return db_sale


def get_sales(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Sale).offset(skip).limit(limit).all()


def create_sale_transaction(db: Session, data: schemas.SaleTransactionCreate):
    """Cria uma única venda (transação) com várias linhas. Todas as linhas partilham o mesmo TransactionId."""
    if not data.lines:
        raise HTTPException(status_code=400, detail="Nenhuma linha na venda")
    next_tid = (db.query(func.coalesce(func.max(models.Sale.TransactionId), 0)).scalar() or 0) + 1
    created = []
    try:
        for line in data.lines:
            item = db.query(models.Item).filter(models.Item.id == line.ProductItem).first()
            if not item:
                raise HTTPException(status_code=404, detail=f"Produto {line.ProductItem} não encontrado")
            if item.Stock < line.Quantity:
                raise HTTPException(status_code=400, detail=f"Stock insuficiente para {item.ProductName}")
            unit_price = item.unitPrice
            total = unit_price * line.Quantity
            db_sale = models.Sale(
                TransactionId=next_tid,
                ProductItem=line.ProductItem,
                Quantity=line.Quantity,
                UnitPrice=unit_price,
                Saletotal=total,
            )
            item.Stock -= line.Quantity
            db.add(db_sale)
            created.append(db_sale)
        db.commit()
        for s in created:
            db.refresh(s)
        return created
    except Exception:
        db.rollback()
        raise


def create_return(db: Session, return_item: schemas.ReturnCreate):
    # Verify Sale exists if SaleId provided
    if return_item.SaleId:
        sale = db.query(models.Sale).filter(models.Sale.id == return_item.SaleId).first()
        if not sale:
             raise HTTPException(status_code=404, detail="Sale not found")
        if sale.ProductItem != return_item.ProductItem:
             raise HTTPException(status_code=400, detail="ProductItem does not match Sale")

        if return_item.Quantity > sale.Quantity:
            raise HTTPException(status_code=400, detail="Return quantity cannot exceed sold quantity")

        # Deduct returned quantity from sale and update total
        sale.Quantity -= return_item.Quantity
        sale.Saletotal = sale.Quantity * sale.UnitPrice

    item = db.query(models.Item).filter(models.Item.id == return_item.ProductItem).first()
    if not item:
        raise HTTPException(status_code=404, detail="ProductItem not found")

    # Update Stock
    if return_item.Reason == "Defective":
        item.DefectiveStock += return_item.Quantity
    else:
        item.Stock += return_item.Quantity

    db_return = models.Return(
        SaleId=return_item.SaleId,
        ProductItem=return_item.ProductItem,
        Quantity=return_item.Quantity,
        Reason=return_item.Reason
    )
    
    
    db.add(db_return)
    db.commit()
    db.refresh(db_return)
    return db_return


def get_returns(db: Session, skip: int = 0, limit: int = 100):
    return (
        db.query(models.Return)
        .order_by(models.Return.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

