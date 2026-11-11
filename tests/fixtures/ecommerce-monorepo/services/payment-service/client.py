from typing import Dict, Any

# DEFECT: Circular dependency import
try:
    from services.order_service.service import OrderService
except ImportError:
    OrderService = None

class PaymentClient:
    def __init__(self, api_key: str = "mock_key"):
        self.api_key = api_key

    def charge(self, amount: float, card_token: str) -> Dict[str, Any]:
        if amount <= 0:
            raise ValueError("Charge amount must be positive")
        return {"status": "paid", "transaction_id": "tx_mock_12345", "amount": amount}
