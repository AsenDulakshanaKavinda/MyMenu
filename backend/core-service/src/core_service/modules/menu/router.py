from fastapi import APIRouter


menu_router = APIRouter()


@menu_router.post("/categories")
async def crete_category():
    ...

@menu_router.get("/categories")
async def list_categories():
    ...

@menu_router.patch("/categories/{category_id}")
async def update_category():
    ...

@menu_router.delete("/categories/{category_id}")
async def delete_category():
    ...

@menu_router.post("/items")
async def crete_menu_item():
    ...

@menu_router.get("/items")
async def list_menu_item():
    ...

@menu_router.get("/items/{item_id}")
async def get_menu_item():
    ...

@menu_router.patch("/items/{item_id}")
async def update_menu_item():
    ...

@menu_router.delete("/items/{item_id}")
async def delete_menu_item():
    ...

@menu_router.patch("/items/{item_id}/availability")
async def change_availability():
    ...

@menu_router.get("/public/restaurants/{slug}")
async def get_public_menu():
    ...