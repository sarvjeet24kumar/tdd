import pytest


@pytest.mark.asyncio
async def test_create_account(client, sample_account):
    response = await client.post("/accounts", json=sample_account)
    assert response.status_code == 201
    assert response.json()["username"] == sample_account["username"]


@pytest.mark.asyncio
async def test_read_accounts(client):
    response = await client.get("/accounts")
    assert response.status_code == 200
    assert len(response.json()) >= 1


@pytest.mark.asyncio
async def test_read_account_success(client, test_account):
    response = await client.get(f"/accounts/{test_account.id}")
    assert response.status_code == 200
    assert response.json()["id"] == test_account.id

@pytest.mark.asyncio
async def test_read_account_not_found(client, faker):
    random_id = faker.random_int(min=9999, max=99999)
    response = await client.get(f"/accounts/{random_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Account not found"


@pytest.mark.asyncio
async def test_modify_account_success(client, test_account, faker):
    new_data = {"username": faker.user_name(), "email": faker.email()}
    response = await client.put(f"/accounts/{test_account.id}", json=new_data)
    assert response.status_code == 200
    assert response.json()["username"] == new_data["username"]

@pytest.mark.asyncio
async def test_modify_account_not_found(client, faker):
    random_id = faker.random_int(min=9999, max=99999)
    new_data = {"username": faker.user_name(), "email": faker.email()}
    response = await client.put(f"/accounts/{random_id}", json=new_data)
    assert response.status_code == 404
    assert response.json()["detail"] == "Account not found"


@pytest.mark.asyncio
async def test_remove_account_success(client, test_account):
    response = await client.delete(f"/accounts/{test_account.id}")
    assert response.status_code == 204

@pytest.mark.asyncio
async def test_remove_account_not_found(client, faker):
    random_id = faker.random_int(min=9999, max=99999)
    response = await client.delete(f"/accounts/{random_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Account not found"
