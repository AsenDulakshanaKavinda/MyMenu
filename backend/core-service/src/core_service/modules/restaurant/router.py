from fastapi import APIRouter


restaurants_router = APIRouter()


@restaurants_router.post("/")
async def create_restaurant():
    ...

# todo - implement later
@restaurants_router.get("/")
async def list_users_restaurant():
    ...

@restaurants_router.get("/{restaurant_id}")
async def get_restaurant():
    ...

@restaurants_router.delete("/{restaurant_id}")
async def delete_restaurant():
    ...

@restaurants_router.get("/{restaurant_id}/members")
async def list_staff():
    ...

@restaurants_router.post("/{restaurant_id}/members")
async def invite_staff():
    ...

@restaurants_router.patch("/{restaurant_id}/members/{member_id}")
async def change_role():
    ...

@restaurants_router.delete("/{restaurant_id}/members/{member_id}")
async def remove_staff():
    ...

@restaurants_router.get("/{restaurant_id}/settings")
async def get_settings():
    ...

@restaurants_router.patch("/{restaurant_id}/settings")
async def update_settings():
    ...
