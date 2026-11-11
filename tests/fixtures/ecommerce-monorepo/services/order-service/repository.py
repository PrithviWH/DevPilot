from typing import Dict, Any, List, Optional
from models import Order

class OrderRepository:
    def __init__(self, db_client=None):
        self._db = db_client
        self._storage: Dict[int, Order] = {}

    def save(self, order: Order) -> Order:
        """Saves an order to storage."""
        self._storage[order.order_id] = order
        return order

    def find_by_id(self, order_id: int) -> Optional[Order]:
        return self._storage.get(order_id)

    def list_orders_by_user(self, user_id: int) -> List[Order]:
        """
        DEFECT: Broad exception swallowing.
        If database fails or connection drops, silently returns empty list
        masking database failures from calling services!
        """
        try:
            if self._db and hasattr(self._db, "execute_query"):
                # Simulated query
                return self._db.execute_query("SELECT * FROM orders WHERE user_id = %s", user_id)
            return [o for o in self._storage.values() if o.user_id == user_id]
        except Exception:
            # BUG: Silently swallows real exceptions (e.g. ConnectionRefusedError)
            return []
