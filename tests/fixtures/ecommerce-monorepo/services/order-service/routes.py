import sys
from pathlib import Path
from typing import Dict, Any

# Cross-package import from packages/common
COMMON_PATH = Path(__file__).resolve().parent.parent.parent / "packages" / "common"
if str(COMMON_PATH) not in sys.path:
    sys.path.insert(0, str(COMMON_PATH))

from auth import authenticate_user, require_permission
from controller import OrderController

controller = OrderController()

def post_order_route(request_headers: Dict[str, str], request_body: Dict[str, Any]) -> Dict[str, Any]:
    """
    Route: POST /api/v1/orders
    AUTHORIZATION GAP DEFECT:
    Verifies authentication token, but fails to check required permission 'orders:create'!
    Allows any user regardless of permissions to trigger order creation.
    """
    auth_header = request_headers.get("Authorization")
    user = authenticate_user(auth_header)

    # DEFECT: Missing `require_permission(user, "orders:create")` check!
    # In a secure implementation, an unprivileged user would be rejected here.

    return controller.handle_create_order(request_body, user_context=user)
