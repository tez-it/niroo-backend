import requests
import random
import string
import json
import sys

# تنظیمات اولیه
BASE_URL = "https://niroo.tez-it.com/api/v1"
HEADERS = {}

# رنگ‌ها برای خروجی زیبا
GREEN = "\033[92m"
RED = "\033[91m"
RESET = "\033[0m"
YELLOW = "\033[93m"

def print_success(msg):
    print(f"{GREEN}✅ {msg}{RESET}")

def print_error(msg):
    print(f"{RED}❌ {msg}{RESET}")

def print_info(msg):
    print(f"{YELLOW}ℹ️  {msg}{RESET}")

# --- توابع کمکی ---
def generate_random_string(length=8):
    return ''.join(random.choices(string.ascii_lowercase, k=length))

# --- مراحل تست ---

# def register_user():
#     username = f"user_{generate_random_string()}"
#     password = "password123"
#     email = f"{username}@example.com"
    
#     payload = {
#         "username": username,
#         "password": password,
#         "email": email,
#         "full_name": "Test User"
#     }
    
#     print_info(f"Registering user: {username}...")
#     try:
#         response = requests.post(f"{BASE_URL}/auth/register", json=payload)
#         if response.status_code == 200:
#             print_success("User registered successfully.")
#             return username, password
#         else:
#             print_error(f"Registration failed: {response.text}")
#             sys.exit(1)
#     except Exception as e:
#         print_error(f"Connection failed: {e}")
#         sys.exit(1)

def login_user(username, password):
    print_info("Logging in...")
    payload = {
        "username": "user_arzpnovt",
        "password": "password123"
    }
    response = requests.post(f"{BASE_URL}/auth/login", data=payload)
    if response.status_code == 200:
        token = response.json()["access_token"]
        print_success("Login successful. Token received.")
        return {"Authorization": f"Bearer {token}"}
    else:
        print_error(f"Login failed: {response.text}")
        sys.exit(1)

def create_product(headers):
    # برای ساخت محصول نیاز به دسترسی ادمین است
    # این تابع تلاش می‌کند محصول بسازد، اگر نشد (403) یعنی کاربر ادمین نیست
    print_info("Attempting to create a product (Requires Admin)...")
    
    # 1. اول تلاش برای ساخت/یافتن دسته‌بندی
    # فرض می‌کنیم Category ID = 1 وجود دارد، اگر نه باید بسازیم
    
    product_payload = {
        "name": f"Test Phone {generate_random_string(3)}",
        "slug": f"phone-{generate_random_string(5)}",
        "price": 50000000,
        "category_id": 1, # فرض می‌کنیم دسته‌بندی ۱ وجود دارد
        "sku": f"SKU-{generate_random_string(4)}",
        "short_description": "Auto generated product",
        "is_active": True
    }
    
    response = requests.post(f"{BASE_URL}/products/", json=product_payload, headers=headers)
    
    if response.status_code == 201:
        data = response.json()
        print_success(f"Product created: {data['name']} (ID: {data['id']})")
        return data['id']
    elif response.status_code == 403:
        print_info("User is NOT admin. Skipping product creation.")
        # تلاش برای گرفتن لیست محصولات موجود
        return get_existing_product(headers)
    else:
        print_error(f"Product creation failed: {response.text}")
        return get_existing_product(headers)

def get_existing_product(headers):
    print_info("Fetching existing products...")
    response = requests.get(f"{BASE_URL}/products/", headers=headers)
    if response.status_code == 200:
        products = response.json()
        if len(products) > 0:
            print_success(f"Found existing product ID: {products[0]['id']}")
            return products[0]['id']
    
    print_error("No products found in DB! Cannot create order.")
    return None

def create_order(headers, product_id):
    if not product_id:
        return
        
    print_info(f"Creating order for Product ID: {product_id}...")
    payload = {
        "shipping_address": "Tehran, Test Street",
        "payment_method": "cod",
        "items": [
            {
                "product_id": product_id,
                "quantity": 1
            }
        ]
    }
    
    response = requests.post(f"{BASE_URL}/orders/", json=payload, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print_success(f"Order created successfully! Order ID: {data['id']}, Total: {data['total_amount']}")
    else:
        print_error(f"Order creation failed: {response.text}")

def get_my_orders(headers):
    print_info("Fetching my orders...")
    response = requests.get(f"{BASE_URL}/orders/my-orders", headers=headers)
    
    if response.status_code == 200:
        orders = response.json()
        print_success(f"Found {len(orders)} orders in history.")
    else:
        print_error(f"Failed to fetch orders: {response.text}")

# --- اجرای اصلی ---
if __name__ == "__main__":
    print("🚀 Starting Automatic Test...\n")
    
    # 1. ثبت نام و ورود
    # user, pwd = register_user()
    headers = login_user("", "")
    
    # 2. مدیریت محصول
    # نکته: چون یوزر جدید ادمین نیست، این بخش احتمالا محصول نمیسازد
    # مگر اینکه یوزر را دستی ادمین کنید. اسکریپت سعی میکند محصول موجود را پیدا کند.
    product_id = create_product(headers)
    
    if product_id:
        # 3. ثبت سفارش
        create_order(headers, product_id)
        
        # 4. چک کردن تاریخچه
        get_my_orders(headers)
    else:
        print_error("Test stopped because no product could be found/created.")
        print_info("TIP: Login to DB and create a category (ID 1) and a product manually first, OR make this user admin.")
    
    print("\n🏁 Test Finished.")