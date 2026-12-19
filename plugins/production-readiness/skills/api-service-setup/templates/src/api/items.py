"""Example resource router. Replace with real endpoints."""

from fastapi import APIRouter
from pydantic import BaseModel

from my_package.errors import NotFoundError

router = APIRouter(prefix="/items", tags=["items"])

_ITEMS = {1: "first item"}


class Item(BaseModel):
    id: int
    name: str


@router.get("/{item_id}")
def get_item(item_id: int) -> Item:
    if item_id not in _ITEMS:
        raise NotFoundError(f"Item {item_id} not found")
    return Item(id=item_id, name=_ITEMS[item_id])
