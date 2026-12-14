from fastapi import FastAPI
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "This is the inventory service"}

