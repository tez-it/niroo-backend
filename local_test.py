import requests
import sys

BASE_URL = "http://127.0.0.1:8000/api/v1"

def print_result(msg, success=True):
    icon = "✅" if success else "❌"
    print(f"{icon} {msg}")

def login():
    print("Logging in...")
    # Using credentials found in test_app.py or defaults
    # Adjust if necessary
    payload = {
        "username": "user_arzpnovt", # Must exist in local DB
        "password": "password123"
    }
    try:
        response = requests.post(f"{BASE_URL}/auth/login", data=payload)
        if response.status_code == 200:
            token = response.json()["access_token"]
            print_result("Login successful")
            return {"Authorization": f"Bearer {token}"}
        else:
            print_result(f"Login failed: {response.text}", False)
            return None
    except Exception as e:
        print_result(f"Connection failed: {e}", False)
        return None

def create_order(headers):
    print("Creating Order via Service Layer...")
    # Need a valid product ID. assuming 1 exists or similar.
    # If no product, this might fail with 400 defined in Service.
    payload = {
        "shipping_address": "Local Test Address",
        "payment_method": "credit_card",
        "items": [
            {"product_id": 1, "quantity": 2}
        ]
    }
    
    response = requests.post(f"{BASE_URL}/orders/", json=payload, headers=headers)
    if response.status_code == 200:
        data = response.json()
        print_result(f"Order created! ID: {data['id']}, Total: {data['total_amount']}")
        return True
    else:
        print_result(f"Create Order Failed: {response.text}", False)
        return False

def get_orders(headers):
    print("Fetching My Orders...")
    response = requests.get(f"{BASE_URL}/orders/my-orders", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print_result(f"Fetched {len(data)} orders.")
        return True
    else:
        print_result(f"Fetch Orders Failed: {response.text}", False)
        return False

if __name__ == "__main__":
    print("🚀 Starting Refactoring Verification...")
    headers = login()
    if headers:
        if create_order(headers):
            get_orders(headers)
