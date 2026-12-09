from app.services import json_store
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("")
def list_products():
    """Return the product catalogue stored in products.json."""
    return json_store.get_products()


@router.get("/{product_id}")
def read_product(product_id: str):
    product = json_store.get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
