from pydantic import BaseModel, Field


class AddCartItemRequest(BaseModel):
    product_id: str = Field(min_length=1)
    quantity: int = Field(default=1, ge=1, le=100)


class UpdateCartItemRequest(BaseModel):
    quantity: int = Field(ge=1, le=100)


class CartItemResponse(BaseModel):
    product_id: str
    quantity: int
    product: dict
    line_total: float


class CartResponse(BaseModel):
    session_id: str
    items: list[CartItemResponse]
    count: int
    total: float
