from fastapi import APIRouter

table_router = APIRouter()


@table_router.post("/")
async def create_table():
    pass


@table_router.get("/")
async def list_table():
    pass


@table_router.get("/{table_id}")
async def get_table():
    pass


@table_router.patch("/{table_id}")
async def update_table():
    pass


@table_router.delete("/{table_id}")
async def delete_table():
    pass


@table_router.post("/{table_id}/qr-code")
async def generate_qr_code():
    pass


@table_router.post("/session")
async def exchange_qr_token_for_guest_session():
    pass


@table_router.get("/sessions/{session_id}")
async def get_table_session():
    pass
