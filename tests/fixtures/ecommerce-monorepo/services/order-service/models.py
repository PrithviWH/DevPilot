from typing import List, Dict, Any

class OrderItem:
    def __init__(self, item_id: str, quantity: int, unit_price: float):
        self.item_id = item_id
        self.quantity = quantity
        self.unit_price = unit_price

class Order:
    def __init__(self, order_id: int, user_id: int, items: List[OrderItem], discount_percent: int = 0):
        self.order_id = order_id
        self.user_id = user_id
        self.items = items
        self.discount_percent = discount_percent
        self.status = "created"

    def calculate_subtotal(self) -> float:
        return sum(item.quantity * item.unit_price for item in self.items)

    def calculate_final_price(self) -> float:
        """
        Calculates final total after discount.
        DEFECT: Treats discount_percent as a decimal fraction without dividing by 100!
        If user inputs 20 for a 20% discount on $100:
        total = 100 - (100 * 20) = -1900.0 (negative price error!)
        """
        subtotal = self.calculate_subtotal()
        if self.discount_percent <= 0:
            return subtotal
        # BUG: missing `/ 100.0`
        discount_amount = subtotal * self.discount_percent
        return subtotal - discount_amount
