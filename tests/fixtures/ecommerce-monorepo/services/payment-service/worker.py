from typing import Dict, Any
import sys
from pathlib import Path

COMMON_PATH = Path(__file__).resolve().parent.parent.parent / "packages" / "common"
if str(COMMON_PATH) not in sys.path:
    sys.path.insert(0, str(COMMON_PATH))

from events import EventBus
from client import PaymentClient

class PaymentWorker:
    def __init__(self):
        self.client = PaymentClient()

    def process_payment_event(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Consumes payment event from queue and executes charge."""
        order_id = event_data["order_id"]
        amount = event_data["total"]
        card_token = event_data.get("card_token", "tok_default")
        
        charge_result = self.client.charge(amount, card_token)
        EventBus.publish("payment.completed", {
            "order_id": order_id,
            "transaction_id": charge_result["transaction_id"]
        })
        return charge_result
