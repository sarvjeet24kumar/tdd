from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from .database import get_db
from .models import Account, Product
from .schemas import (
    AccountCreate,
    AccountUpdate,
    AccountResponse,
    ProductCreate,
    ProductUpdate,
    ProductResponse,
)
from .utils import hash_password, send_verification_mail

access_router = APIRouter(tags=["Register"])
account_router = APIRouter(tags=["Accounts"])
product_router = APIRouter(tags=["Products"])


@access_router.post("/register")
async def register_account(account: AccountCreate, db: AsyncSession = Depends(get_db)):
    # Check if username or email already exists
    result = await db.execute(
        select(Account).where(
            (Account.username == account.username) | (Account.email == account.email)
        )
    )
    if result.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account with this username or email already exists",
        )

    hashed_pwd = hash_password(account.password)
    db_account = Account(username=account.username, email=account.email, hashed_password=hashed_pwd)
    db.add(db_account)
    await db.commit()
    await db.refresh(db_account)
    await send_verification_mail(db_account.email)
    return {"message": "Account created, please verify your email"}




@account_router.post(
    "/accounts",
    status_code=status.HTTP_201_CREATED,
    response_model=AccountResponse,
)
async def create_account(account: AccountCreate, db: AsyncSession = Depends(get_db)):
    hashed_pwd = hash_password(account.password)
    db_account = Account(
        username=account.username,
        email=account.email,
        hashed_password=hashed_pwd,
        is_verified=True,
    )
    db.add(db_account)
    await db.commit()
    await db.refresh(db_account)
    return db_account


@account_router.get("/accounts", response_model=list[AccountResponse])
async def read_accounts(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Account))
    return result.scalars().all()


@account_router.get("/accounts/{account_id}", response_model=AccountResponse)
async def read_account(account_id: int, db: AsyncSession = Depends(get_db)):
    account = await db.get(Account, account_id)
    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Account not found"
        )
    return account


@account_router.put("/accounts/{account_id}", response_model=AccountResponse)
async def modify_account(
    account_id: int, account: AccountUpdate, db: AsyncSession = Depends(get_db)
):
    db_account = await db.get(Account, account_id)
    if db_account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Account not found"
        )
    db_account.username = account.username
    db_account.email = account.email
    await db.commit()
    await db.refresh(db_account)
    return db_account


@account_router.delete("/accounts/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_account(account_id: int, db: AsyncSession = Depends(get_db)):
    db_account = await db.get(Account, account_id)
    if db_account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Account not found"
        )
    await db.delete(db_account)
    await db.commit()
    return




@product_router.post(
    "/products/",
    status_code=status.HTTP_201_CREATED,
    response_model=ProductResponse,
)
async def add_product(product: ProductCreate, db: AsyncSession = Depends(get_db)):
    # Check if account exists
    account = await db.get(Account, product.account_id)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Account with id {product.account_id} not found"
        )
    
    db_product = Product(**product.model_dump())
    db.add(db_product)
    await db.commit()
    await db.refresh(db_product)
    return db_product


@product_router.get("/products/", response_model=list[ProductResponse])
async def read_products(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product))
    return result.scalars().all()


@product_router.get("/products/{product_id}", response_model=ProductResponse)
async def read_product(product_id: int, db: AsyncSession = Depends(get_db)):
    product = await db.get(Product, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
    return product


@product_router.put("/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int, product: ProductUpdate, db: AsyncSession = Depends(get_db)
):
    db_product = await db.get(Product, product_id)
    if db_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
    db_product.name = product.name
    db_product.description = product.description
    db_product.price = product.price
    await db.commit()
    await db.refresh(db_product)
    return db_product


@product_router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_product(product_id: int, db: AsyncSession = Depends(get_db)):
    db_product = await db.get(Product, product_id)
    if db_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
    await db.delete(db_product)
    await db.commit()
    return
