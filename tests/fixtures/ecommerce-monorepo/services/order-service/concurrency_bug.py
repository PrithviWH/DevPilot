import asyncio
from typing import Dict

class InventoryManager:
    """Manages product inventory stock levels."""
    def __init__(self, initial_stock: int = 10):
        self.stock = initial_stock

    async def reserve_stock(self, quantity: int) -> bool:
        """
        CONCURRENCY RACE CONDITION DEFECT:
        Time-of-Check to Time-of-Use (TOCTOU) without mutex lock.
        Reads stock, yields control via async await, and decrements after context switch.
        """
        if self.stock >= quantity:
            # Context switch occurs here under concurrency!
            await asyncio.sleep(0.001)
            self.stock -= quantity
            return True
        return False

async def simulate_concurrent_checkout():
    """Simulates 5 concurrent checkout requests for 5 items each from an initial pool of 10 items."""
    manager = InventoryManager(initial_stock=10)
    # 5 tasks trying to buy 5 items each (total requested = 25, only 10 available)
    tasks = [manager.reserve_stock(5) for _ in range(5)]
    results = await asyncio.gather(*tasks)
    successful_reservations = sum(1 for r in results if r is True)
    # With a race condition, more than 2 reservations succeed and final stock becomes negative!
    return {
        "initial_stock": 10,
        "successful_reservations": successful_reservations,
        "final_stock": manager.stock,
        "is_oversold": manager.stock < 0
    }

if __name__ == "__main__":
    outcome = asyncio.run(simulate_concurrent_checkout())
    print("Outcome:", outcome)
