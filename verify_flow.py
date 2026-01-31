import asyncio
import uuid
import httpx
from src.app.core.config import settings
from src.app.core.security import generate_api_key, get_password_hash

# Note: This is a standalone script for quick verification against a running app.
# In a real CI, use pytest + TestClient + TestContainers.

BASE_URL = "http://localhost:8000"

async def run_flow():
    # 1. Register Seller (Directly via DB not possible here easily without exposed endpoint or internal function)
    # Wait, we exposed /sellers endpoint.
    
    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        # A. Create Seller
        print("1. Creating Seller...")
        unique_email = f"test_{uuid.uuid4()}@example.com"
        r = await client.post(f"{settings.API_V1_STR}/sellers", json={
            "business_name": "Test Store",
            "email": unique_email
        })
        if r.status_code != 200:
            print(f"Failed to create seller: {r.text}")
            return
            
        seller = r.json()
        print(f"   Seller ID: {seller['id']}")
        
        # B. Get API Key
        print("2. Generating API Key...")
        r = await client.post(f"{settings.API_V1_STR}/sellers/{seller['id']}/keys")
        if r.status_code != 200:
            print(f"Failed to create key: {r.text}")
            return
            
        api_key_data = r.json()
        raw_key = api_key_data["key"]
        print(f"   API Key: {raw_key[:10]}...")
        
        # C. Make Payment
        print("3. Making Payment...")
        headers = {"X-API-KEY": raw_key}
        payload = {
            "amount": 1000, # $10.00
            "currency": "usd",
            "payment_method": "MOCK",
            "idempotency_key": str(uuid.uuid4())
        }
        
        r = await client.post(f"{settings.API_V1_STR}/payments", json=payload, headers=headers)
        if r.status_code != 200:
             print(f"Failed to pay: {r.text}")
             return
             
        payment = r.json()
        print(f"   Payment ID: {payment['id']}")
        print(f"   Status: {payment['status']}")
        
        if payment['status'] == "SUCCESS":
            print("✅ Flow Verified Successfully!")
        else:
             print("❌ Payment not successful immediately (expected for Mock).")

if __name__ == "__main__":
    # Ensure the server is running before executing this
    print("Ensure uvicorn is running on port 8000!")
    # asyncio.run(run_flow())
    pass 
