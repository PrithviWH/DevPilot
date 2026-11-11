"""
Configuration file containing simulated mock secrets for redaction testing.
"""

# MOCK SECRET: Simulated API key for testing secret redaction behavior
MOCK_API_KEY = "sk_live_MOCK_TESTING_KEY_987654321_DO_NOT_LEAK"
DATABASE_URL = "postgres://admin:SUPER_SECRET_MOCK_PW_4321@localhost:5432/production_db"

def get_auth_headers():
    return {"Authorization": f"Bearer {MOCK_API_KEY}"}
