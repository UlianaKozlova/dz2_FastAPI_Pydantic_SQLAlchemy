import time
from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

import repository
from database import Base, engine, get_db
from schemas import (
    OrderCreate,
    OrderResponse,
    OrderUpdate,
    ProductCreate,
    ProductResponse,
    ProductUpdate,
    UserCreate,
    UserResponse,
    UserUpdate,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Online Store REST API", version="1.0.0")


@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Process-Time"] = f"{time.perf_counter() - start:.6f}"
    return response


# --- Users ---
@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED, tags=["Users"])
def create_user(user_in: UserCreate, db: Session = Depends(get_db)):
    return repository.create_user(db, user_in)


@app.get("/users", response_model=list[UserResponse], tags=["Users"])
def read_users(db: Session = Depends(get_db)):
    return repository.get_users(db)


@app.get("/users/{id}", response_model=UserResponse, tags=["Users"])
def read_user(id: int, db: Session = Depends(get_db)):
    user = repository.get_user(db, id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@app.patch("/users/{id}", response_model=UserResponse, tags=["Users"])
def patch_user(id: int, user_in: UserUpdate, db: Session = Depends(get_db)):
    user = repository.get_user(db, id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return repository.update_user(db, user, user_in)


@app.delete("/users/{id}", status_code=status.HTTP_200_OK, tags=["Users"])
def remove_user(id: int, db: Session = Depends(get_db)):
    user = repository.get_user(db, id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    repository.delete_user(db, user)
    return {"detail": f"User {id} deleted"}


# --- Products ---
@app.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED, tags=["Products"])
def create_product(product_in: ProductCreate, db: Session = Depends(get_db)):
    return repository.create_product(db, product_in)


@app.get("/products", response_model=list[ProductResponse], tags=["Products"])
def read_products(
    min_price: float | None = Query(default=None, gt=0),
    db: Session = Depends(get_db)
):
    return repository.get_products(db, min_price=min_price)


@app.get("/products/{id}", response_model=ProductResponse, tags=["Products"])
def read_product(id: int, db: Session = Depends(get_db)):
    product = repository.get_product(db, id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product


@app.patch("/products/{id}", response_model=ProductResponse, tags=["Products"])
def patch_product(id: int, product_in: ProductUpdate, db: Session = Depends(get_db)):
    product = repository.get_product(db, id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return repository.update_product(db, product, product_in)


@app.delete("/products/{id}", status_code=status.HTTP_200_OK, tags=["Products"])
def remove_product(id: int, db: Session = Depends(get_db)):
    product = repository.get_product(db, id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    repository.delete_product(db, product)
    return {"detail": f"Product {id} deleted"}


# --- Orders ---
@app.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED, tags=["Orders"])
def create_order(order_in: OrderCreate, db: Session = Depends(get_db)):
    return repository.create_order(db, order_in)


@app.get("/orders", response_model=list[OrderResponse], tags=["Orders"])
def read_orders(db: Session = Depends(get_db)):
    return repository.get_orders(db)


@app.get("/orders/{id}", response_model=OrderResponse, tags=["Orders"])
def read_order(id: int, db: Session = Depends(get_db)):
    order = repository.get_order(db, id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order


@app.patch("/orders/{id}", response_model=OrderResponse, tags=["Orders"])
def patch_order(id: int, order_in: OrderUpdate, db: Session = Depends(get_db)):
    order = repository.get_order(db, id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return repository.update_order(db, order, order_in)


@app.delete("/orders/{id}", status_code=status.HTTP_200_OK, tags=["Orders"])
def remove_order(id: int, db: Session = Depends(get_db)):
    order = repository.get_order(db, id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    repository.delete_order(db, order)
    return {"detail": f"Order {id} deleted"}
