from fastapi import APIRouter

inventory_route = APIRouter()

@inventory_route.post("/ingredients")
async def create_ingredient():
    pass

@inventory_route.get("/ingredients")
async def list_ingredient():
    pass

@inventory_route.get("/ingredients/{ingredient_id}")
async def get_ingredient():
    pass

@inventory_route.patch("/ingredients/{ingredient_id}")
async def update_ingredient():
    pass

@inventory_route.delete("/ingredients/{ingredient_id}")
async def delete_ingredient():
    pass

@inventory_route.post("/stock")
async def list_stock_levels():
    pass

@inventory_route.post("/stock/adjustments")
async def adjust_stoke():
    pass

@inventory_route.get("/movements")
async def stock_movement_history():
    pass

@inventory_route.get("/alerts/low-stock")
async def low_stock_alerts():
    pass

@inventory_route.patch("/ingredients/{ingredient_id}/threshold")
async def update_low_stock_threshold():
    pass


