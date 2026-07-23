from typing import List
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

# Suporta uvicorn main:app (desde BACKEND) e fastapi run main.py (importa como BACKEND.main)
if __package__:
    from . import crud, models, schemas, auth
    from .database import SessionLocal, engine
else:
    import crud
    import models
    import schemas
    import auth
    from database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

# Migração: adicionar coluna TransactionId à tabela sales se não existir (BD já criada antes)
def _add_transaction_id_if_missing():
    from sqlalchemy import text
    with engine.connect() as conn:
        try:
            r = conn.execute(text("PRAGMA table_info(sales)"))
            columns = [row[1] for row in r.fetchall()]
            if "TransactionId" not in columns:
                conn.execute(text('ALTER TABLE sales ADD COLUMN "TransactionId" INTEGER'))
                conn.commit()
        except Exception:
            pass

_add_transaction_id_if_missing()

app = FastAPI()

# CORS: permite que o frontend (Flet web em outra porta) comunique com o backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especificar origens concretas
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class LoginRequest(BaseModel):
    username: str
    password: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/auth/login")
def login(data: LoginRequest):
    if data.username != auth.ADMIN_USER:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciais inválidas")
    stored_hash = auth.ADMIN_PASSWORD_HASH
    if stored_hash is None:
        stored_hash = auth.get_password_hash("admin")
    if not auth.verify_password(data.password, stored_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciais inválidas")
    token = auth.create_access_token(data={"sub": data.username})
    return {"access_token": token, "token_type": "bearer"}


@app.get("/items/", response_model=List[schemas.Item], dependencies=[Depends(auth.get_current_user)])
def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    items = crud.get_items(db, skip=skip, limit=limit)
    return items

@app.post("/items/", response_model=schemas.Item, dependencies=[Depends(auth.get_current_user)])
def create_item(item: schemas.ItemCreate, db: Session = Depends(get_db)):
    # logic to check for duplicates removed due to missing crud function and invalid syntax
    return crud.create_item(db=db, item=item)

@app.get("/items/{id}", response_model=schemas.Item, dependencies=[Depends(auth.get_current_user)])
def read_item(id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, id=id)
    if item is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return item

@app.patch("/items/{id}", response_model=schemas.Item, dependencies=[Depends(auth.get_current_user)])
def update_item(id: int, item: schemas.ItemUpdate, db: Session = Depends(get_db)):
    updated = crud.update_item(db, id=id, item=item)
    if updated is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return updated

@app.delete("/items/{id}", response_model=schemas.Item, dependencies=[Depends(auth.get_current_user)])
def delete_item(id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, id=id)
    if item is None:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(item)
    db.commit()
    return item

@app.post("/sales/", response_model=List[schemas.Sale], dependencies=[Depends(auth.get_current_user)])
def create_sales(data: schemas.SaleTransactionCreate, db: Session = Depends(get_db)):
    """Regista uma venda (carrinho) com várias linhas. Body: { \"lines\": [ {\"ProductItem\": id, \"Quantity\": n}, ... ] }."""
    return crud.create_sale_transaction(db=db, data=data)


@app.get("/sales/", response_model=List[schemas.Sale], dependencies=[Depends(auth.get_current_user)])
def read_sales(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    sales = crud.get_sales(db, skip=skip, limit=limit)
    return sales

@app.post("/returns/", response_model=schemas.Return, dependencies=[Depends(auth.get_current_user)])
def create_return(return_item: schemas.ReturnCreate, db: Session = Depends(get_db)):
    return crud.create_return(db=db, return_item=return_item)

@app.get("/returns/", response_model=List[schemas.Return], dependencies=[Depends(auth.get_current_user)])
def read_returns(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_returns(db, skip=skip, limit=limit)


@app.get("/dashboard/summary", response_model=schemas.DashboardSummary, dependencies=[Depends(auth.get_current_user)])
def dashboard_summary(db: Session = Depends(get_db)):
    items = crud.get_items(db, skip=0, limit=10000)
    sales = crud.get_sales(db, skip=0, limit=10000)
    returns = crud.get_returns(db, skip=0, limit=10000)

    total_products = len(items)
    total_stock_value = sum((item.Stock or 0) * (item.unitPrice or 0) for item in items)
    total_sales_count = len(sales)
    total_revenue = sum(sale.Saletotal or 0 for sale in sales)
    total_returns_count = len(returns)
    low_stock_products = len([item for item in items if (item.Stock or 0) < 5])

    return schemas.DashboardSummary(
        total_products=total_products,
        total_stock_value=total_stock_value,
        total_sales_count=total_sales_count,
        total_revenue=total_revenue,
        total_returns_count=total_returns_count,
        low_stock_products=low_stock_products,
    )


#@app.get("/users/{user_id}", response_model=schemas.User)
#def read_user(user_id: int, db: Session = Depends(get_db)):
#    db_user = crud.get_user(db, user_id=user_id)
#    if db_user is None:
#        raise HTTPException(status_code=404, detail="User not found")
#    return db_user


#@app.post("/users/{user_id}/items/", response_model=schemas.Item)
#def create_item_for_user(
#    user_id: int, item: schemas.ItemCreate, db: Session = Depends(get_db)):


