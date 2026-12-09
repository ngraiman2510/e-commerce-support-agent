from app.schemas.cart import AddCartItemRequest, UpdateCartItemRequest
from app.services import cart_service
from fastapi import APIRouter

router = APIRouter(prefix="/cart", tags=["Cart"])


@router.get("/{session_id}")
def read_cart(session_id: str):
    return cart_service.build_cart_response(session_id)


@router.post("/{session_id}/items")
def add_cart_item(session_id: str, payload: AddCartItemRequest):
    return cart_service.add_item(session_id, payload.product_id, payload.quantity)


@router.patch("/{session_id}/items/{product_id}")
def change_cart_item_quantity(
    session_id: str, product_id: str, payload: UpdateCartItemRequest
):
    return cart_service.update_item(session_id, product_id, payload.quantity)


@router.delete("/{session_id}/items/{product_id}")
def delete_cart_item(session_id: str, product_id: str):
    return cart_service.remove_item(session_id, product_id)
