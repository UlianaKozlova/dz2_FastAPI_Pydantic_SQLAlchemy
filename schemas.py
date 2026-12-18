from typing import Annotated, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserCreate(BaseModel):
    name: Annotated[str, Field(min_length=2, max_length=100)]
    age: Annotated[int, Field(ge=0, le=120)]

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Name must contain at least 2 non-whitespace characters")
        return cleaned


class UserUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None, min_length=2, max_length=100)]
    age: Annotated[Optional[int], Field(default=None, ge=0, le=120)]

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: Optional[str]) -> Optional[str]:
        if value is not None:
            cleaned = value.strip()
            if len(cleaned) < 2:
                raise ValueError("Name must contain at least 2 non-whitespace characters")
            return cleaned
        return value


class UserResponse(BaseModel):
    id: int
    name: str
    age: int

    model_config = ConfigDict(from_attributes=True)


class ProductCreate(BaseModel):
    name: Annotated[str, Field(min_length=2, max_length=100)]
    price: Annotated[float, Field(gt=0)]

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Product name must contain at least 2 non-whitespace characters")
        return cleaned

    @field_validator("price")
    @classmethod
    def validate_price(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("Price must be greater than 0")
        return round(value, 2)


class ProductUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None, min_length=2, max_length=100)]
    price: Annotated[Optional[float], Field(default=None, gt=0)]

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: Optional[str]) -> Optional[str]:
        if value is not None:
            cleaned = value.strip()
            if len(cleaned) < 2:
                raise ValueError("Product name must contain at least 2 non-whitespace characters")
            return cleaned
        return value

    @field_validator("price")
    @classmethod
    def validate_price(cls, value: Optional[float]) -> Optional[float]:
        if value is not None:
            if value <= 0:
                raise ValueError("Price must be greater than 0")
            return round(value, 2)
        return value


class ProductResponse(BaseModel):
    id: int
    name: str
    price: float

    model_config = ConfigDict(from_attributes=True)


class OrderItemCreate(BaseModel):
    product_id: Annotated[int, Field(gt=0)]
    quantity: Annotated[int, Field(gt=0)]


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int

    model_config = ConfigDict(from_attributes=True)


class OrderCreate(BaseModel):
    user_id: Annotated[int, Field(gt=0)]
    items: Annotated[list[OrderItemCreate], Field(min_length=1)]

    @field_validator("items")
    @classmethod
    def validate_unique_products(cls, items: list[OrderItemCreate]) -> list[OrderItemCreate]:
        product_ids = [item.product_id for item in items]
        if len(product_ids) != len(set(product_ids)):
            raise ValueError("Duplicate product_id in order items is not allowed")
        return items


class OrderUpdate(BaseModel):
    user_id: Annotated[Optional[int], Field(default=None, gt=0)]
    items: Annotated[Optional[list[OrderItemCreate]], Field(default=None, min_length=1)]

    @field_validator("items")
    @classmethod
    def validate_unique_products(cls, items: Optional[list[OrderItemCreate]]) -> Optional[list[OrderItemCreate]]:
        if items is not None:
            product_ids = [item.product_id for item in items]
            if len(product_ids) != len(set(product_ids)):
                raise ValueError("Duplicate product_id in order items is not allowed")
        return items


class OrderResponse(BaseModel):
    id: int
    user_id: int
    items: list[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)
