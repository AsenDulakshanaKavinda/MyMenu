import uuid

from fastapi import APIRouter, Depends, Query, status

from core_service.auth.user import get_current_user
from core_service.modules.tables.dependencies import get_table_handler
from core_service.modules.tables.handlers import TableHandler
from core_service.modules.tables.schemas import (
    DiningTableCreate,
    DiningTableResponse,
    DiningTableUpdate,
    GuestSessionCreate,
    GuestSessionResponse,
    QRCodeResponse,
    TableSessionDetails,
)

table_router = APIRouter(
    prefix="/tables",
    tags=["Tables"],
)


# Dining table management
@table_router.post(
    "/restaurants/{restaurant_id}",
    response_model=DiningTableResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_table(
    restaurant_id: uuid.UUID,
    data: DiningTableCreate,
    current_user=Depends(get_current_user),
    handler: TableHandler = Depends(get_table_handler),
):
    return await handler.create_table(
        restaurant_id=restaurant_id,
        user_id=current_user.id,
        data=data,
    )


@table_router.get(
    "/restaurants/{restaurant_id}",
    response_model=list[DiningTableResponse],
)
async def list_tables(
    restaurant_id: uuid.UUID,
    current_user=Depends(get_current_user),
    handler: TableHandler = Depends(get_table_handler),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
):
    return await handler.list_tables(
        restaurant_id=restaurant_id,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
    )


@table_router.get(
    "/restaurants/{restaurant_id}/{table_id}",
    response_model=DiningTableResponse,
)
async def get_table(
    restaurant_id: uuid.UUID,
    table_id: uuid.UUID,
    current_user=Depends(get_current_user),
    handler: TableHandler = Depends(get_table_handler),
):
    return await handler.get_table(
        restaurant_id=restaurant_id,
        table_id=table_id,
        user_id=current_user.id,
    )


@table_router.patch(
    "/restaurants/{restaurant_id}/{table_id}",
    response_model=DiningTableResponse,
)
async def update_table(
    restaurant_id: uuid.UUID,
    table_id: uuid.UUID,
    data: DiningTableUpdate,
    current_user=Depends(get_current_user),
    handler: TableHandler = Depends(get_table_handler),
):
    return await handler.update_table(
        restaurant_id=restaurant_id,
        table_id=table_id,
        user_id=current_user.id,
        data=data,
    )


@table_router.delete(
    "/restaurants/{restaurant_id}/{table_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_table(
    restaurant_id: uuid.UUID,
    table_id: uuid.UUID,
    current_user=Depends(get_current_user),
    handler: TableHandler = Depends(get_table_handler),
):
    await handler.delete_table(
        restaurant_id=restaurant_id,
        table_id=table_id,
        user_id=current_user.id,
    )


# QR code management
@table_router.post(
    "/restaurants/{restaurant_id}/{table_id}/qr-code",
    response_model=QRCodeResponse,
    status_code=status.HTTP_201_CREATED,
)
async def generate_qr_code(
    restaurant_id: uuid.UUID,
    table_id: uuid.UUID,
    current_user=Depends(get_current_user),
    handler: TableHandler = Depends(get_table_handler),
):
    return await handler.generate_qr_code(
        restaurant_id=restaurant_id,
        table_id=table_id,
        user_id=current_user.id,
    )


# Customer guest sessions
@table_router.post(
    "/sessions",
    response_model=GuestSessionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def exchange_qr_token_for_guest_session(
    data: GuestSessionCreate,
    handler: TableHandler = Depends(get_table_handler),
):
    return await handler.exchange_qr_token_for_guest_session(
        raw_qr_token=data.qr_token,
    )


# Staff session lookup
@table_router.get(
    "/restaurants/{restaurant_id}/sessions/{session_id}",
    response_model=TableSessionDetails,
)
async def get_table_session(
    restaurant_id: uuid.UUID,
    session_id: uuid.UUID,
    current_user=Depends(get_current_user),
    handler: TableHandler = Depends(get_table_handler),
):
    return await handler.get_table_session(
        restaurant_id=restaurant_id,
        session_id=session_id,
        user_id=current_user.id,
    )
