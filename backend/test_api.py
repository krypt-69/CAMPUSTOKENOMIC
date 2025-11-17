# backend/test_api.py
import requests
import json

BASE_URL = "http://localhost:8000"

def test_endpoints():
    print("🧪 Testing CampusCoin API endpoints...")
    
    endpoints = [
        "/",
        "/health",
        "/api/status",
        "/api/auth/test",
        "/api/wallet/test", 
        "/api/mpesa/test",
        "/docs"
    ]
    
    for endpoint in endpoints:
        try:
            if endpoint == "/docs":
                # Just check if docs page exists
                response = requests.get(f"{BASE_URL}{endpoint}")
                print(f"✅ {endpoint} - Status: {response.status_code}")
            else:
                response = requests.get(f"{BASE_URL}{endpoint}")
                print(f"✅ {endpoint} - Status: {response.status_code} - Response: {response.json()}")
        except Exception as e:
            print(f"❌ {endpoint} - Error: {e}")

if __name__ == "__main__":
    test_endpoints()