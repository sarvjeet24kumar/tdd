import pytest_asyncio
import pytest


@pytest_asyncio.fixture
async def sample_product(test_account, faker):
    return {
        "name": faker.word(),
        "description": faker.sentence(),
        "price": faker.pyfloat(left_digits=2, right_digits=2, positive=True),
        "account_id": test_account.id,
    }


@pytest.mark.asyncio
async def test_create_product(client, sample_product):
    """Test POST /products/"""
    response = await client.post("/products/", json=sample_product)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == sample_product["name"]
    assert "id" in data


@pytest.mark.asyncio
async def test_get_all_products(client):
    """Test GET /products/"""
    response = await client.get("/products/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_get_product_by_id_success(client, sample_product):
    """Test GET /products/{product_id} success"""
    create_resp = await client.post("/products/", json=sample_product)
    product_id = create_resp.json()["id"]

    response = await client.get(f"/products/{product_id}")
    assert response.status_code == 200
    assert response.json()["id"] == product_id


@pytest.mark.asyncio
async def test_get_product_by_id_not_found(client, faker):
    """Test GET /products/{product_id} not found"""
    random_id = faker.random_int(min=9999, max=99999)
    response = await client.get(f"/products/{random_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"


@pytest.mark.asyncio
async def test_update_product_success(client, sample_product, faker):
    """Test PUT /products/{product_id} success"""
    create_resp = await client.post("/products/", json=sample_product)
    product_id = create_resp.json()["id"]

    updated_data = {
        "name": faker.word(),
        "description": faker.sentence(),
        "price": faker.pyfloat(left_digits=2, right_digits=2, positive=True),
    }
    response = await client.put(f"/products/{product_id}", json=updated_data)
    assert response.status_code == 200
    assert response.json()["name"] == updated_data["name"]


@pytest.mark.asyncio
async def test_update_product_not_found(client, faker):
    """Test PUT /products/{product_id} not found"""
    random_id = faker.random_int(min=9999, max=99999)
    updated_data = {
        "name": faker.word(),
        "description": faker.sentence(),
        "price": faker.pyfloat(left_digits=2, right_digits=2, positive=True),
    }
    response = await client.put(f"/products/{random_id}", json=updated_data)
    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"


@pytest.mark.asyncio
async def test_delete_product_success(client, sample_product):
    """Test DELETE /products/{product_id} success"""
    create_resp = await client.post("/products/", json=sample_product)
    product_id = create_resp.json()["id"]

    response = await client.delete(f"/products/{product_id}")
    assert response.status_code == 204

    get_resp = await client.get(f"/products/{product_id}")
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_product_not_found(client, faker):
    """Test DELETE /products/{product_id} not found"""
    random_id = faker.random_int(min=9999, max=99999)
    response = await client.delete(f"/products/{random_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"


@pytest.mark.asyncio
async def test_create_product_account_not_found(client, sample_product, faker):
    """Test POST /products/ with non-existent account_id"""
    sample_product["account_id"] = faker.random_int(min=9999, max=99999)
    response = await client.post("/products/", json=sample_product)
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_create_product_negative_price(client, sample_product):
    """Test POST /products/ with negative price"""
    sample_product["price"] = -10.0
    response = await client.post("/products/", json=sample_product)
    assert response.status_code == 422 
