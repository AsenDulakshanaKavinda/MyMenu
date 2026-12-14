from fastapi import APIRouter

order_router = APIRouter()

order_router.get("/")
async def list_order():
    pass

order_router.get("/{order_id}")
async def get_order_details():
    pass

order_router.post("/{order_id}/reject")
async def reject_order():
    ...

order_router.post("/{order_id}/start-preparation")
async def start_cooking():
    ...

order_router.post("/{order_id}/mark-ready")
async def make_ready():
    ...

order_router.post("/{order_id}/complete")
async def complete_order():
    ...

order_router.post("/{order_id}/cancel")
async def cancel_order():
    ...

order_router.post("/kitchen/queue")
async def kitchen_queue():
    ...

