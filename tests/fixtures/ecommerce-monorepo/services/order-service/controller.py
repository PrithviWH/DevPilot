from typing import Dict, Any
from service import OrderService

class OrderController:
    def __init__(self, service: OrderService = None):
        self.service = service or OrderService()

    def handle_create_order(self, request_body: Dict[str, Any], user_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Receives request payload and invokes order service.
        CONTRACT DEFECT: Passes order_id as a string instead of integer!
        """
        raw_order_id = str(request_body.get("order_id", "1001"))  # BUG: converts to string!
        user_id = user_context["user_id"]
        items = request_body.get("items", [])

        # Invokes domain service with string order_id
        order = self.service.process_order(order_id=raw_order_id, user_id=user_id, items_data=items)
        return {
            "status": "success",
            "order_id": order.order_id,
            "total": order.calculate_final_price()
        }
