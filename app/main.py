from fastapi import FastAPI
from app.router import account_router, access_router, product_router

app = FastAPI(title="TDD test API")

app.include_router(account_router)
app.include_router(access_router)
app.include_router(product_router)
