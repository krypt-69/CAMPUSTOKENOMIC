# backend/test_auth.py
import requests
import json

BASE_URL = "http://localhost:8000"

def test_complete_auth():
    print("🎯 Testing Complete CampusCoin Authentication System...")
    
    # Test user data
    test_user = {
        "email": "creator@students.ku.ac.ke",
        "password": "securepass123",
        "display_name": "Content Creator Pro",
        "school_id": 1
    }
    
    # 1. Test API status
    print("\n1. Testing API status...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ API Health: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"❌ API health check failed: {e}")
        return
    
    # 2. Get available schools
    print("\n2. Getting available schools...")
    try:
        response = requests.get(f"{BASE_URL}/api/auth/schools")
        if response.status_code == 200:
            schools = response.json()
            print(f"✅ Schools available: {len(schools)} schools")
            for school in schools:
                print(f"   - {schools[school]['name']} ({schools[school]['token']})")
        else:
            print(f"❌ Schools endpoint: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Schools error: {e}")
    
    # 3. Register user
    print("\n3. Registering content creator...")
    try:
        response = requests.post(f"{BASE_URL}/api/auth/register", json=test_user)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            user_data = response.json()
            print(f"✅ User registered successfully!")
            print(f"   User ID: {user_data.get('user_id')}")
            print(f"   Email: {user_data.get('email')}")
        else:
            print(f"❌ Registration failed: {response.text}")
            return
    except Exception as e:
        print(f"❌ Registration error: {e}")
        return
    
    # 4. Login user
    print("\n4. Logging in...")
    try:
        login_data = {
            "email": test_user["email"],
            "password": test_user["password"]
        }
        response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            token_data = response.json()
            token = token_data['access_token']
            print(f"✅ Login successful!")
            print(f"   Token type: {token_data['token_type']}")
            print(f"   Token: {token[:50]}...")
            headers = {"Authorization": f"Bearer {token}"}
        else:
            print(f"❌ Login failed: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Login error: {e}")
        return None
    
    # 5. Test protected route - Get current user
    print("\n5. Testing protected route (get current user)...")
    try:
        response = requests.get(f"{BASE_URL}/api/auth/me", headers=headers)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            user_profile = response.json()
            print(f"✅ Protected route accessed successfully!")
            print(f"   User ID: {user_profile.get('id')}")
            print(f"   Email: {user_profile.get('email')}")
            print(f"   Display Name: {user_profile.get('display_name')}")
            print(f"   School ID: {user_profile.get('school_id')}")
            print(f"   Is Verified: {user_profile.get('is_verified')}")
        else:
            print(f"❌ Protected route failed: {response.text}")
    except Exception as e:
        print(f"❌ Protected route error: {e}")
    
    # 6. Test wallet balance
    print("\n6. Testing wallet balance...")
    try:
        response = requests.get(f"{BASE_URL}/api/wallet/balance", headers=headers)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            balance = response.json()
            print(f"✅ Wallet balance retrieved!")
            print(f"   Available: {balance.get('available_balance')}")
            print(f"   Earned: {balance.get('tokens_earned')}")
            print(f"   Locked: {balance.get('tokens_locked')}")
            print(f"   School Token: {balance.get('school_token')}")
        else:
            print(f"❌ Wallet balance failed: {response.text}")
    except Exception as e:
        print(f"❌ Wallet error: {e}")
    
    # 7. Test bursts endpoint
    print("\n7. Testing bursts endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/burst/", headers=headers)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            bursts = response.json()
            print(f"✅ Bursts endpoint working! Found {len(bursts)} bursts")
        else:
            print(f"❌ Bursts endpoint: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Bursts error: {e}")
    
    print("\n🎉 AUTHENTICATION SYSTEM TEST COMPLETED!")
    print("🔑 Next: Test creating bursts and marketplace features")
    
    return token, headers

if __name__ == "__main__":
    test_complete_auth()