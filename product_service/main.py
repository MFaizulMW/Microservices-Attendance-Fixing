from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

app = FastAPI(title="Product Service", version="1.0.0")

products_db: dict = {
    "prod-001": {"id": "prod-001", "name": "Laptop",   "price": 15_000_000, "stock": 10},
    "prod-002": {"id": "prod-002", "name": "Mouse",    "price":    150_000, "stock": 50},
    "prod-003": {"id": "prod-003", "name": "Keyboard", "price":    350_000, "stock": 30},
}


class ProductResponse(BaseModel):
    id: str
    name: str
    price: float
    stock: int


class ReduceStockRequest(BaseModel):
    quantity: int


@app.get("/products", response_model=List[ProductResponse])
def list_products():
    return list(products_db.values())


@app.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: str):
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    return products_db[product_id]


@app.put("/products/{product_id}/reduce-stock")
def reduce_stock(product_id: str, req: ReduceStockRequest):
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")

    product = products_db[product_id]
    if product["stock"] < req.quantity:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient stock. Available: {product['stock']}",
        )

    products_db[product_id]["stock"] -= req.quantity
    return {
        "message": "Stock reduced",
        "product_id": product_id,
        "remaining_stock": products_db[product_id]["stock"],
    }


@app.get("/health")
def health():
    return {"status": "ok", "service": "product-service", "port": 8002}
