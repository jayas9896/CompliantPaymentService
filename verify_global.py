import asyncio
import uuid
import httpx
from src.app.core.config import settings

BASE_URL = "http://localhost:8000"

async def run_global_tour():
    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        # 1. Register a Multi-National Seller
        print("1. Creating Global Seller...")
        r = await client.post(f"{settings.API_V1_STR}/sellers", json={
            "business_name": "Global Corp",
            "email": f"global_{uuid.uuid4()}@corp.com",
            "country": "US", # Base
            "settlement_currency": "USD"
        })
        seller = r.json()
        print(f"   Seller ID: {seller['id']}")
        
        # 2. Get Key
        r = await client.post(f"{settings.API_V1_STR}/sellers/{seller['id']}/keys")
        raw_key = r.json()["key"]
        headers = {"X-API-KEY": raw_key}
        
        # 3. Test Flows
        scenarios = [
            {"method": "ALIPAY", "currency": "CNY", "amount": 10000},
            {"method": "PIX", "currency": "BRL", "amount": 5000},
            {"method": "SEPA", "currency": "EUR", "amount": 2000},
            {"method": "MPESA", "currency": "KES", "amount": 10000},
        ]
        
        for s in scenarios:
            print(f"\n⚡ Testing {s['method']} ({s['currency']})...")
            payload = {
                "amount": s['amount'],
                "currency": s['currency'],
                "payment_method": s['method'],
                "idempotency_key": str(uuid.uuid4())
            }
            res = await client.post(f"{settings.API_V1_STR}/payments", json=payload, headers=headers)
            
            if res.status_code == 200:
                data = res.json()
                print(f"   ✅ Created: Status={data['status']}, TX_ID={data.get('provider_transaction_id')}")
            else:
                 print(f"   ❌ Failed: {res.text}")

if __name__ == "__main__":
    print("Ensure uvicorn is running!")
    # asyncio.run(run_global_tour())
    pass
