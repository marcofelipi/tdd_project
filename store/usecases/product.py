from typing import List
from uuid import UUID
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
import pymongo
from store.db.mongo import db_client
from store.models.product import ProductModel
from store.schemas.product import ProductIn, ProductOut, ProductUpdate, ProductUpdateOut
from store.core.exceptions import NotFoundException


class ProductUsecase:
    def __init__(self) -> None:
        self.client: AsyncIOMotorClient = db_client.get()
        self.database: AsyncIOMotorDatabase = self.client.get_database()
        self.collection = self.database.get_collection("products")

    async def create(self, body: ProductIn) -> ProductOut:
        from store.core.exceptions import InsertError
        product_model = ProductModel(**body.model_dump())
        try:
            result = await self.collection.insert_one(product_model.model_dump())
            if not result.acknowledged:
                raise InsertError(message="Falha ao inserir produto no banco de dados.")
        except Exception as exc:
            raise InsertError(message=f"Erro ao inserir produto: {exc}")

        return ProductOut(**product_model.model_dump())

    async def get(self, id: UUID) -> ProductOut:
        result = await self.collection.find_one({"id": id})

        if not result:
            raise NotFoundException(message=f"Product not found with filter: {id}")

        return ProductOut(**result)


    async def query(self, price_min: float = None, price_max: float = None) -> List[ProductOut]:
        query = {}
        if price_min is not None or price_max is not None:
            query['price'] = {}
            if price_min is not None:
                query['price']['$gt'] = price_min
            if price_max is not None:
                query['price']['$lt'] = price_max
            # Remove empty dict if no filters
            if not query['price']:
                del query['price']
        return [ProductOut(**item) async for item in self.collection.find(query)]

    async def update(self, id: UUID, body: ProductUpdate) -> ProductUpdateOut:
        from datetime import datetime
        update_data = body.model_dump(exclude_none=True)
        # Atualiza updated_at para agora, a menos que o usuário envie um valor
        if 'updated_at' not in update_data:
            update_data['updated_at'] = datetime.utcnow()
        result = await self.collection.find_one_and_update(
            filter={"id": id},
            update={"$set": update_data},
            return_document=pymongo.ReturnDocument.AFTER,
        )
        if not result:
            raise NotFoundException(message=f"Produto não encontrado para atualização: {id}")
        return ProductUpdateOut(**result)

    async def delete(self, id: UUID) -> bool:
        product = await self.collection.find_one({"id": id})
        if not product:
            raise NotFoundException(message=f"Product not found with filter: {id}")

        result = await self.collection.delete_one({"id": id})

        return True if result.deleted_count > 0 else False


product_usecase = ProductUsecase()
