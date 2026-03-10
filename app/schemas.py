from pydantic import BaseModel, ConfigDict, EmailStr, Field


class AccountBase(BaseModel):
    username: str
    email: EmailStr


class AccountCreate(AccountBase):
    password: str


class AccountUpdate(AccountBase):
    pass


class AccountResponse(BaseModel):
    id: int
    username: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class ProductBase(BaseModel):
    name: str
    description: str | None = None
    price: float = Field(gt=0)


class ProductCreate(ProductBase):
    account_id: int


class ProductUpdate(ProductBase):
    pass


class ProductResponse(ProductBase):
    id: int
    account_id: int

    model_config = ConfigDict(from_attributes=True)
