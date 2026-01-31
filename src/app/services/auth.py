from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from src.app import models, schemas
from src.app.core import security

async def create_seller(db: AsyncSession, seller_in: schemas.SellerCreate) -> models.Seller:
    db_seller = models.Seller(
        business_name=seller_in.business_name,
        email=seller_in.email,
        webhook_url=seller_in.webhook_url,
        country=seller_in.country,
        settlement_currency=seller_in.settlement_currency
    )
    db.add(db_seller)
    await db.commit()
    await db.refresh(db_seller)
    return db_seller

async def create_api_key(db: AsyncSession, seller_id: str) -> schemas.ApiKeyCreated:
    raw_key, prefix = security.generate_api_key()
    hashed_key = security.get_password_hash(raw_key)
    
    db_key = models.ApiKey(
        seller_id=seller_id,
        key_prefix=prefix,
        hashed_key=hashed_key,
        name="Default Key"
    )
    db.add(db_key)
    await db.commit()
    await db.refresh(db_key)
    
    return schemas.ApiKeyCreated(
        id=db_key.id,
        name=db_key.name,
        key_prefix=db_key.key_prefix,
        created_at=db_key.created_at,
        is_active=db_key.is_active,
        key=raw_key # Return raw key only once
    )

async def get_seller_by_api_key(db: AsyncSession, raw_key: str) -> models.Seller | None:
    # This is inefficient in real life (scanning), but for this design we assume 
    # we can lookup by prefix or something. 
    # Better: select * from api_keys where prefix = raw_key[:12]
    # Then verify hash.
    prefix = raw_key[:12]
    result = await db.execute(select(models.ApiKey).where(models.ApiKey.key_prefix == prefix))
    api_keys = result.scalars().all()
    
    for key_record in api_keys:
        if security.verify_password(raw_key, key_record.hashed_key):
             # Load seller
             seller_result = await db.execute(select(models.Seller).where(models.Seller.id == key_record.seller_id))
             return seller_result.scalar_one_or_none()
    return None
