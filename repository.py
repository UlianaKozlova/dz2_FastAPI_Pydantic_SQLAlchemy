from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from models import Order, OrderItem, Product, User
from schemas import (
    OrderCreate,
    OrderUpdate,
    ProductCreate,
    ProductUpdate,
    UserCreate,
    UserUpdate,
)

# --- Users ---
def create_user(db: Session, data: UserCreate) -> User:
    user = User(**data.model_dump())
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_users(db: Session) -> list[User]:
    return list(db.scalars(select(User)).all())


def get_user(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def update_user(db: Session, user: User, data: UserUpdate) -> User:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


def delete_user(db: Session, user: User) -> None:
    db.delete(user)
    db.commit()


# --- Products ---
def create_product(db: Session, data: ProductCreate) -> Product:
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def get_products(db: Session, min_price: float | None = None) -> list[Product]:
    stmt = select(Product)
    if min_price is not None:
        stmt = stmt.where(Product.price >= min_price)
    return list(db.scalars(stmt).all())


def get_product(db: Session, product_id: int) -> Product | None:
    return db.get(Product, product_id)


def update_product(db: Session, product: Product, data: ProductUpdate) -> Product:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product: Product) -> None:
    db.delete(product)
    db.commit()


# --- Orders ---
def create_order(db: Session, data: OrderCreate) -> Order:
    user = db.get(User, data.user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    order_items: list[OrderItem] = []
    for item in data.items:
        product = db.get(Product, item.product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product {item.product_id} not found"
            )
        order_items.append(OrderItem(product_id=item.product_id, quantity=item.quantity))

    order = Order(user_id=data.user_id, items=order_items)
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


def get_orders(db: Session) -> list[Order]:
    return list(db.scalars(select(Order)).all())


def get_order(db: Session, order_id: int) -> Order | None:
    return db.get(Order, order_id)


def update_order(db: Session, order: Order, data: OrderUpdate) -> Order:
    update_data = data.model_dump(exclude_unset=True)

    if "user_id" in update_data and update_data["user_id"] is not None:
        user = db.get(User, update_data["user_id"])
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        order.user_id = update_data["user_id"]

    if "items" in update_data and data.items is not None:
        new_items: list[OrderItem] = []
        for item in data.items:
            product = db.get(Product, item.product_id)
            if not product:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Product {item.product_id} not found"
                )
            new_items.append(OrderItem(product_id=item.product_id, quantity=item.quantity))
        order.items.clear()
        db.flush()
        order.items.extend(new_items)

    db.commit()
    db.refresh(order)
    return order


def delete_order(db: Session, order: Order) -> None:
    db.delete(order)
    db.commit()
