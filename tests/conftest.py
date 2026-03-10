import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from faker import Faker

from app.database import Base, get_db
from app.main import app
from app.utils import hash_password
from app.models import Account

fake = Faker()

SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(
    class_=AsyncSession, autocommit=False, autoflush=False, bind=engine
)


@pytest_asyncio.fixture
async def test_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    db = TestingSessionLocal()
    yield db

    await db.close()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client(test_db):
    async def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def faker():
    return fake


@pytest.fixture
def sample_account(faker):
    return {
        "username": faker.user_name(),
        "email": faker.email(),
        "password": faker.password(),
    }


@pytest_asyncio.fixture
async def test_account(test_db, faker):
    password = faker.password()
    hashed_password = hash_password(password)
    account = Account(
        username=faker.user_name(),
        email=faker.email(),
        hashed_password=hashed_password,
        is_verified=True,
    )
    test_db.add(account)
    await test_db.commit()
    await test_db.refresh(account)
    return account
