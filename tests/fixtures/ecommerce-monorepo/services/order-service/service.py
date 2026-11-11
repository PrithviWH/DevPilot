import sys
from pathlib import Path
from typing import Dict, Any, List

from models import Order, OrderItem
from repository import OrderRepository

# DEFECT: Circular dependency between order-service and payment-service
try:
    from services.payment_service.client import PaymentClient
except ImportError:
    PaymentClient = None

class OrderService:
    def __init__(self, repo: OrderRepository = None):
        self.repo = repo or OrderRepository()

    def process_order(self, order_id: int, user_id: int, items_data: List[Dict[str, Any]]) -> Order:
        """
        Processes an order creation.
        CONTRACT DEFECT: Strictly enforces order_id as integer.
        If controller passes string ID, raises TypeError.
        """
        if not isinstance(order_id, int):
            raise TypeError(f"order_id must be an integer, got {type(order_id).__name__}")

        items = [OrderItem(i["item_id"], i["quantity"], i["unit_price"]) for i in items_data]
        order = Order(order_id=order_id, user_id=user_id, items=items)
        return self.repo.save(order)
