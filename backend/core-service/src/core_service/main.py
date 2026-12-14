from contextlib import asynccontextmanager

from fastapi import FastAPI


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI()

@app.get("/")
async def root():
    return {"message": "This is the core service"}
