from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import httpx
import uuid
from datetime import datetime

app = FastAPI(title="Order Service", version="1.0.0")

USER_SERVICE_URL = "http://localhost:8001"
PRODUCT_SERVICE_URL = "http://localhost:8002"

orders_db: dict = {}


class OrderItem(BaseModel):
    product_id: str
    quantity: int


class CreateOrderRequest(BaseModel):
    user_id: str
    items: List[OrderItem]


class OrderResponse(BaseModel):
    id: str
    user_id: str
    items: List[dict]
    total_price: float
    status: str
    created_at: str


@app.post("/orders", response_model=OrderResponse, status_code=201)
async def create_order(order: CreateOrderRequest):
    async with httpx.AsyncClient() as client:
        # Step 1 — validate user exists via User Service
        user_resp = await client.get(f"{USER_SERVICE_URL}/users/{order.user_id}")
        if user_resp.status_code == 404:
            raise HTTPException(status_code=404, detail="User not found")
        if user_resp.status_code != 200:
            raise HTTPException(status_code=502, detail="User Service unavailable")

        # Step 2 — validate every product and check stock via Product Service
        order_items = []
        total_price = 0.0

        for item in order.items:
            prod_resp = await client.get(
                f"{PRODUCT_SERVICE_URL}/products/{item.product_id}"
            )
            if prod_resp.status_code == 404:
                raise HTTPException(
                    status_code=404, detail=f"Product '{item.product_id}' not found"
                )
            if prod_resp.status_code != 200:
                raise HTTPException(status_code=502, detail="Product Service unavailable")

            product = prod_resp.json()

            if product["stock"] < item.quantity:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Insufficient stock for '{product['name']}'. "
                        f"Available: {product['stock']}, requested: {item.quantity}"
                    ),
                )

            subtotal = product["price"] * item.quantity
            order_items.append(
                {
                    "product_id": item.product_id,
                    "product_name": product["name"],
                    "quantity": item.quantity,
                    "price_per_unit": product["price"],
                    "subtotal": subtotal,
                }
            )
            total_price += subtotal

        # Step 3 — deduct stock for every item
        for item in order.items:
            reduce_resp = await client.put(
                f"{PRODUCT_SERVICE_URL}/products/{item.product_id}/reduce-stock",
                json={"quantity": item.quantity},
            )
            if reduce_resp.status_code != 200:
                raise HTTPException(
                    status_code=502, detail="Failed to reduce stock in Product Service"
                )

    # Step 4 — persist order
    order_id = str(uuid.uuid4())
    new_order = {
        "id": order_id,
        "user_id": order.user_id,
        "items": order_items,
        "total_price": total_price,
        "status": "confirmed",
        "created_at": datetime.now().isoformat(),
    }
    orders_db[order_id] = new_order
    return new_order


@app.get("/orders", response_model=List[OrderResponse])
def list_orders():
    return list(orders_db.values())


@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: str):
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    return orders_db[order_id]


@app.get("/health")
def health():
    return {"status": "ok", "service": "order-service", "port": 8003}
