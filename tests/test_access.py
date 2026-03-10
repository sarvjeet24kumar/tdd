import pytest

@pytest.mark.asyncio
async def test_account_register_success(client, sample_account):
    """Test POST /register success"""
    response = await client.post("/register", json=sample_account)
    assert response.status_code == 200
    assert response.json()["message"] == "Account created, please verify your email"

@pytest.mark.asyncio
async def test_account_register_duplicate_username(client, sample_account):
    """Test POST /register with duplicate username"""
    # First registration
    await client.post("/register", json=sample_account)
    
    # Second registration with same data
    response = await client.post("/register", json=sample_account)
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"].lower()

@pytest.mark.asyncio
async def test_account_register_invalid_email(client, sample_account, faker):
    """Test POST /register with invalid email"""
    sample_account["email"] = faker.word()  
    response = await client.post("/register", json=sample_account)
    assert response.status_code == 422